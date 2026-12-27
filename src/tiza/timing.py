"""When each word is said, and what that means for a scene's moments."""

from __future__ import annotations

import json
import re
import subprocess
import unicodedata
import wave
from dataclasses import asdict, dataclass
from difflib import SequenceMatcher
from functools import lru_cache
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np

from tiza.project import UserError
from tiza.script import Scene

if TYPE_CHECKING:
    from tiza.voice import Clip

RATE = 48000
LEAD_IN_S, TAIL_S = 0.4, 0.6
BIAS_S = 0.09  # the model hears words this early; measured against exact times


@dataclass(frozen=True)
class Timeline:
    scene: str
    duration: float
    moments: dict[str, float]  # moments and pauses, in seconds from the start of the scene
    audio: Path


def build_timeline(folder: Path, scene: Scene, clips: list[Clip]) -> Timeline:
    """Join the scene's clips and pauses into build/s<NN>.wav, and say when each moment falls."""
    parts = [_silence(LEAD_IN_S)]
    moments: dict[str, float] = {}
    for block, clip in zip(scene.blocks, clips):
        start = sum(map(len, parts)) / RATE
        for m in block.moments:
            near = [t for t in clip.words[m.word : m.word + min(2, len(m.phrase.split()))] if t is not None]
            if not near:
                raise UserError(
                    f"scene {scene.number}: couldn't find «{m.phrase}» in the audio; "
                    f"tie that moment to other words, or, if the voice came out wrong, delete {clip.audio} and its .json"
                )
            moments[m.name] = start + near[0]
        parts.append(decode(clip.audio, RATE))
        if block.pause:
            seconds, name = block.pause
            moments[name] = sum(map(len, parts)) / RATE
            parts.append(_silence(seconds))
    samples = np.concatenate([*parts, _silence(TAIL_S)])
    build = folder / "build"
    build.mkdir(exist_ok=True)
    audio = build / f"s{scene.number}.wav"
    with wave.open(str(audio), "wb") as w:
        w.setparams((1, 2, RATE, 0, "NONE", ""))
        w.writeframes((samples * 32767).astype("<i2").tobytes())
    timeline = Timeline(scene.number, len(samples) / RATE, moments, audio)
    (build / f"s{scene.number}.json").write_text(json.dumps(asdict(timeline), default=str, indent=1))
    return timeline


def locate(audio: Path, words: list[str], language: str) -> list[float | None]:
    """Find when each known word starts. None for the ones that can't be matched."""
    model, no_digits = _model()
    segments, _ = model.transcribe(
        decode(audio, 16000), language=language, word_timestamps=True, suppress_tokens=no_digits
    )
    return match_words(words, [(w.word, w.start + BIAS_S) for s in segments for w in s.words], language)


def match_words(words: list[str], heard: list[tuple[str, float]], language: str) -> list[float | None]:
    """Give each script word the time of the same word in what was heard."""
    # Numbers can be digits on one side and not on the other, so both use number words.
    spoken = [(i, s) for i, w in enumerate(words) for s in _spoken(w, language)]
    sounds = [(s, start) for text, start in heard for s in _spoken(text, language)]
    starts: list[float | None] = [None] * len(words)
    match = SequenceMatcher(None, [s for _, s in spoken], [s for s, _ in sounds], autojunk=False)
    for a, b, size in match.get_matching_blocks():
        for k in range(size):
            i = spoken[a + k][0]
            if starts[i] is None:
                starts[i] = float(sounds[b + k][1])
    return starts


def decode(audio: Path, rate: int) -> np.ndarray:
    """Any audio file as mono float samples."""
    command = ["ffmpeg", "-v", "error", "-i", audio, "-ac", "1", "-ar", str(rate), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(command, capture_output=True, check=True).stdout, np.float32)


def _silence(seconds: float) -> np.ndarray:
    return np.zeros(round(seconds * RATE), np.float32)


@lru_cache
def _model():
    from faster_whisper import WhisperModel  # slow to import, and cached voice doesn't need it

    model = WhisperModel("small", device="cpu", compute_type="int8")
    tokenizer = model.hf_tokenizer
    digits = [i for i in range(tokenizer.get_vocab_size()) if re.search(r"\d", tokenizer.decode([i]))]
    return model, [-1, *digits]


def _spoken(word: str, language: str) -> list[str]:
    """The words that get said. "twenty-two" is two of them, and "22" too."""
    from num2words import num2words

    parts = re.findall(r"\d+|[^\d-]+", word)
    text = " ".join(num2words(int(p), lang=language) if p.isdigit() else p for p in parts)
    return [p for w in re.split(r"[\s-]+", text) if (p := _plain(w))]


def _plain(word: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", word.casefold()) if c.isalnum())
