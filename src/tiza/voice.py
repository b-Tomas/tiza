"""Turn narration into audio. Any voice can be plugged in by adding a VoiceSource."""

import hashlib
import json
import subprocess
import wave
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from tiza.project import UserError
from tiza.script import Block, Scene
from tiza.timing import RATE, Timeline, build_timeline, decode, locate


class VoiceSource(Protocol):
    def settings(self) -> dict:
        """Everything that changes the sound. Part of the cache key."""

    def synthesize(self, text: str, out_wav: Path) -> list[float | None] | None:
        """Write the audio. Return when each word starts, or None to have them located."""


@dataclass(frozen=True)
class Clip:
    audio: Path
    duration: float
    words: tuple[float | None, ...]  # start of each of the block's words


class Silent:
    """Silence with invented word times, to try a video without spending voice requests."""

    def settings(self) -> dict:
        return {"source": "silent"}

    def synthesize(self, text: str, out_wav: Path) -> list[float | None] | None:
        count = len(text.split())
        with wave.open(str(out_wav), "wb") as w:
            w.setparams((1, 2, RATE, 0, "NONE", ""))
            w.writeframes(bytes(2 * count * RATE // 3))
        return [i / 3 for i in range(count)]


def get_source(settings: dict) -> VoiceSource:
    name = settings["voice"]["source"]
    if name == "silent":
        return Silent()
    raise UserError(f"tiza.toml: unknown voice source '{name}'; use silent")


def voice_video(folder: Path, scenes: list[Scene], source: VoiceSource) -> list[Timeline]:
    """Generate the voice that's missing, and place every moment in time."""
    clips = [[voice_block(folder, b, source) for b in s.blocks] for s in scenes]
    return [build_timeline(folder, s, c) for s, c in zip(scenes, clips)]


def voice_block(folder: Path, block: Block, source: VoiceSource) -> Clip:
    key = json.dumps([block.text, source.settings()], sort_keys=True)
    base = folder / "voice" / hashlib.sha256(key.encode()).hexdigest()[:16]
    audio, times = base.with_suffix(".opus"), base.with_suffix(".json")
    if not times.exists():
        base.parent.mkdir(exist_ok=True)
        words = None
        if not audio.exists():
            wav, part = base.with_suffix(".tmp.wav"), base.with_suffix(".tmp.opus")
            words = source.synthesize(block.text, wav)
            command = ["ffmpeg", "-v", "error", "-y", "-i", wav, "-ar", str(RATE), "-c:a", "libopus", "-b:a", "64k", part]
            subprocess.run(command, check=True)
            wav.unlink()
            part.rename(audio)
        # The audio is already saved here: if this fails, it won't be requested again.
        words = words or locate(audio, block.words)
        part = base.with_suffix(".tmp.json")
        part.write_text(json.dumps({"duration": len(decode(audio, RATE)) / RATE, "words": words}))
        part.rename(times)
    saved = json.loads(times.read_text())
    return Clip(audio, saved["duration"], tuple(saved["words"]))
