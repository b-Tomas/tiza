import json
import re
from pathlib import Path
from statistics import median

import pytest

from tiza.project import UserError
from tiza.script import Block, Moment, Scene
from tiza.timing import LEAD_IN_S, TAIL_S, build_timeline, locate, match_words
from tiza.voice import Clip, Silent, voice_block

ALIGN = Path(__file__).parent / "fixtures/align"


@pytest.mark.slow
@pytest.mark.parametrize("voice", ["sarah", "george"])
def test_word_times_match_reference(voice):
    exact = json.loads((ALIGN / f"eleven-{voice}-simple.json").read_text())
    text, starts = "".join(exact["characters"]), exact["character_start_times_seconds"]
    words, truth = [], []
    for m in re.finditer(r"\S+", text):
        words.append(m[0])
        truth.append(starts[next(i for i in range(m.start(), m.end()) if text[i].isalnum())])
    found = locate(ALIGN / f"eleven-{voice}-simple.mp3", words, "es")
    errors = sorted(abs(a - b) for a, b in zip(found, truth) if a is not None)
    assert len(errors) / len(words) >= 0.94
    assert median(errors) <= 0.06
    assert errors[int(0.95 * len(errors))] <= 0.20


@pytest.mark.slow
def test_long_lite_clip():
    words = (ALIGN / "gemini-lite-long.txt").read_text().split()
    starts = [t for t in locate(ALIGN / "gemini-lite-long.opus", words, "es") if t is not None]
    assert len(starts) / len(words) >= 0.96
    assert starts == sorted(starts)


@pytest.mark.slow
def test_word_times_match_reference_in_english():
    exact = json.loads((ALIGN / "edge-andrew.json").read_text())
    words = exact["text"].split()  # as many as the service gave times for
    found = locate(ALIGN / "edge-andrew.mp3", words, "en")
    errors = [abs(a - b) for a, (_, b) in zip(found, exact["words"], strict=True) if a is not None]
    assert found[words.index("twenty-two")] is not None
    assert len(errors) / len(words) >= 0.94
    assert median(errors) <= 0.08


def test_hyphenated_numbers_are_found():
    heard = [("It's", 0.1), ("twenty", 0.5), ("-two", 0.7), ("degrees", 1.0)]
    assert match_words(["It's", "twenty-two", "degrees"], heard, "en") == [0.1, 0.5, 1.0]


def test_digits_are_said_in_the_scripts_language():
    assert match_words(["30", "degrees"], [("thirty", 0.1), ("degrees", 0.5)], "en") == [0.1, 0.5]
    assert match_words(["treinta", "grados"], [("30", 0.1), ("grados", 0.5)], "es") == [0.1, 0.5]


def clips_for(folder, scene, **changes):
    clips = [voice_block(folder, b, Silent(), scene.language) for b in scene.blocks]
    first = clips[0]
    return [Clip(first.audio, first.duration, changes.get("words", first.words)), *clips[1:]]


SCENE = Scene(
    "01",
    "Prueba",
    (
        Block("uno dos tres cuatro", (Moment("dos tres", "a", 1),), (2.0, "espera")),
        Block("cinco seis", (Moment("cinco", "b", 0),), None),
    ),
    "",
    "es",
)


def test_moment_time_is_lead_in_plus_word_start(tmp_path):
    timeline = build_timeline(tmp_path, SCENE, clips_for(tmp_path, SCENE))
    assert timeline.moments["a"] == pytest.approx(LEAD_IN_S + 1 / 3, abs=0.01)


def test_pause_delays_what_follows_by_its_seconds(tmp_path):
    clips = clips_for(tmp_path, SCENE)
    t = build_timeline(tmp_path, SCENE, clips)
    assert t.moments["espera"] == pytest.approx(LEAD_IN_S + clips[0].duration, abs=0.01)
    assert t.moments["b"] == pytest.approx(t.moments["espera"] + 2.0, abs=0.01)
    total = LEAD_IN_S + clips[0].duration + 2.0 + clips[1].duration + TAIL_S
    assert t.duration == pytest.approx(total, abs=0.01)


def test_moment_uses_its_second_word_when_the_first_was_not_located(tmp_path):
    clips = clips_for(tmp_path, SCENE, words=(0.0, None, 0.7, 1.0))
    t = build_timeline(tmp_path, SCENE, clips)
    assert t.moments["a"] == pytest.approx(LEAD_IN_S + 0.7, abs=0.01)


def test_moment_with_neither_word_located_is_an_error(tmp_path):
    clips = clips_for(tmp_path, SCENE, words=(0.0, None, None, 1.0))
    with pytest.raises(UserError, match="scene 01.*dos tres") as e:
        build_timeline(tmp_path, SCENE, clips)
    assert str(clips[0].audio) in str(e.value)
