"""Turn narration into audio. Any voice can be plugged in by adding a VoiceSource."""

import base64
import hashlib
import http.client
import json
import re
import subprocess
import time
import urllib.error
import urllib.request
import wave
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from tiza.project import UserError, config_dir, load_env
from tiza.script import Block, Scene
from tiza.timing import RATE, Timeline, build_timeline, decode, locate, match_words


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


class Edge:
    """Microsoft Edge's read-aloud voices. Free, with no key and no known daily limit, but unofficial."""

    EARLY_S = 0.1  # its word times come this much before the sound; measured on 42 words after a silence

    def __init__(self, voice: str, language: str):
        self.voice, self.language = voice, language

    def settings(self) -> dict:
        return {"source": "edge", "voice": self.voice}

    def synthesize(self, text: str, out_wav: Path) -> list[float | None]:
        import aiohttp
        import edge_tts

        check = "To see the voices there are, run 'uvx edge-tts --list-voices'"
        for wait in (2, 5, 15, None):  # it often cuts the connection for a few seconds, and trying again works
            heard = []
            try:
                speech = edge_tts.Communicate(text, self.voice, boundary="WordBoundary")
            except ValueError:
                raise UserError(f"'{self.voice}' isn't the name of a Microsoft voice. {check}") from None
            try:
                with out_wav.open("wb") as f:  # it's MP3, which ffmpeg recognizes whatever the name
                    for chunk in speech.stream_sync():
                        if chunk["type"] == "audio":
                            f.write(chunk["data"])
                        else:
                            heard.append((chunk["text"], chunk["offset"] / 1e7 + self.EARLY_S))
                return match_words(text.split(), heard, self.language)
            except (edge_tts.exceptions.EdgeTTSException, aiohttp.ClientError, OSError) as e:
                if wait is None:
                    raise UserError(
                        f"Microsoft's voice service failed with the voice '{self.voice}': {e!r}. {check}. "
                        "If yours is there, the service may have stopped working, because it's unofficial"
                    ) from None
                print(f"Microsoft's voice service failed; trying again in {wait} s", flush=True)
                time.sleep(wait)


class Gemini:
    """Google's Gemini text to speech. It doesn't give word times, so they get located."""

    URL = "https://generativelanguage.googleapis.com/v1beta/interactions"

    def __init__(self, model: str, voice: str, key: str, url: str = URL):
        self.model, self.voice, self.key, self.url = model, voice, key, url

    def settings(self) -> dict:
        return {"source": "gemini", "model": self.model, "voice": self.voice}

    def synthesize(self, text: str, out_wav: Path) -> None:
        if not self.key:  # asked for only here, because a video with its voice saved doesn't need it
            raise UserError(f"GEMINI_API_KEY is missing; add it to {config_dir() / '.env'}")
        reply = self._request(
            {
                "model": self.model,
                "input": [{"type": "user_input", "content": [{"type": "text", "text": text}]}],
                "response_format": {"type": "audio"},
                "generation_config": {"speech_config": [{"voice": self.voice}]},
            }
        )
        audio = [
            item["data"]
            for step in reply.get("steps", [])
            if step.get("type") == "model_output"
            for item in step.get("content", [])
            if item.get("type") == "audio"
        ]
        if not audio:
            raise UserError("Gemini's reply had no audio; run this again")
        out_wav.write_bytes(base64.b64decode(audio[-1]))

    def _request(self, body: dict) -> dict:
        headers = {"x-goog-api-key": self.key, "Content-Type": "application/json"}
        request = urllib.request.Request(self.url, json.dumps(body).encode(), headers)
        failures = waits = 0
        while True:
            try:
                with urllib.request.urlopen(request, timeout=300) as reply:
                    return json.load(reply)
            except urllib.error.HTTPError as e:
                message = e.read().decode(errors="replace").replace(self.key, "***")
                if e.code == 429 and "per day" in message:
                    raise UserError("today's Gemini voice limit is used up; run this again tomorrow, or add --voice edge for a draft") from None
                wait = re.search(r"retry in ([\d.]+)\s*s", message)
                if e.code == 429 and wait and waits < 5:
                    seconds = float(wait[1]) + 1
                    print(f"waiting {seconds:.0f} s for Gemini's limit per minute", flush=True)
                    time.sleep(seconds)
                    waits += 1
                    continue
                problem = f"Gemini answered {e.code}: {message[:500]}"
                temporary = e.code in (500, 503)
            except urllib.error.URLError as e:
                problem, temporary = f"couldn't reach Gemini: {e.reason}", True
            except (OSError, http.client.HTTPException) as e:
                # The request got there, so trying again could spend another of the day's requests.
                problem, temporary = f"the connection was cut before the voice arrived: {e!r}", False
            if not temporary or failures == 3:
                raise UserError(problem)
            time.sleep(5 * 2**failures)
            failures += 1


def get_source(settings: dict, language: str, name: str | None = None) -> VoiceSource:
    """The language's voice from the source called `name`, or from the one in the settings."""
    voices = settings[language]
    name = name or settings["voice"]["source"]
    if name == "silent":
        return Silent()
    if name == "edge":
        return Edge(voices["edge"], language)
    if name == "gemini":
        return Gemini(settings["voice"]["model"], voices["gemini"], load_env().get("GEMINI_API_KEY", "").strip())
    raise UserError(f"tiza.toml: unknown voice source '{name}'; use gemini, edge or silent")


def voice_video(folder: Path, scenes: list[Scene], source: VoiceSource) -> list[Timeline]:
    """Generate the voice that's missing, and place every moment in time."""
    blocks = [(b, s.language) for s in scenes for b in s.blocks]
    clips = []
    for block, language in blocks:
        try:
            clips.append(voice_block(folder, block, source, language))
        except UserError as e:
            left = f"{len(blocks) - len(clips)} of {len(blocks)} blocks left; the finished ones are kept"
            raise UserError(f"{e}\n{left}") from None
    remaining = iter(clips)
    return [build_timeline(folder, s, [next(remaining) for _ in s.blocks]) for s in scenes]


def voice_block(folder: Path, block: Block, source: VoiceSource, language: str) -> Clip:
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
        words = words or locate(audio, block.words, language)
        part = base.with_suffix(".tmp.json")
        part.write_text(json.dumps({"duration": len(decode(audio, RATE)) / RATE, "words": words}))
        part.rename(times)
    saved = json.loads(times.read_text())
    return Clip(audio, saved["duration"], tuple(saved["words"]))
