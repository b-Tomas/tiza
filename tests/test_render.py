import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from tiza import cli, render
from tiza.project import UserError
from tiza.timing import Timeline

SAMPLE = Path(__file__).parent / "fixtures/sample"


@pytest.fixture
def video(tmp_path, monkeypatch):
    """The sample video with instant drawing. video.render() returns the names of the scenes drawn."""
    folder = tmp_path / "calor" / "01"
    shutil.copytree(SAMPLE, folder)
    monkeypatch.setattr(render, "DRAW", [sys.executable, str(Path(__file__).parent / "fake_draw.py")])

    class Video:
        path = folder
        scene = folder / "scenes/s01_perdidas.py"

        def render(self, final=False):
            log = folder / "drawn.txt"
            log.write_text("")
            self.result = render.render(folder, final=final, voice="silent")
            return sorted(log.read_text().split())

        def replace(self, file, old, new):
            text = (folder / file).read_text()
            assert old in text
            (folder / file).write_text(text.replace(old, new))

    return Video()


def streams(path):
    command = ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,duration,nb_frames", "-of", "json", path]
    found = json.loads(subprocess.run(command, capture_output=True, check=True).stdout)["streams"]
    return {s["codec_type"]: s for s in found}


BOTH = ["s01_perdidas", "s02_lazo_abierto"]


def test_unchanged_video_draws_nothing(video):
    assert video.render() == BOTH
    assert video.result.path.name == "calor-01-borrador-mudo.mp4" and video.result.path.exists()
    assert video.render() == []


def test_changing_a_moment_redraws_one_scene_and_voices_nothing(video):
    video.render()
    voices = sorted((video.path / "voice").iterdir())
    video.replace("script.md", "«más calor»", "«calor»")
    assert video.render() == ["s01_perdidas"]
    assert sorted((video.path / "voice").iterdir()) == voices


@pytest.mark.parametrize("change", ["scene file", "calculations", "drawings", "quality"])
def test_what_else_redraws(video, change):
    video.render()
    if change == "scene file":
        video.scene.write_text(video.scene.read_text() + "\n# changed\n")
    if change in ("calculations", "drawings"):
        (video.path / f"{change}.py").write_text("K = 2\n")
    expected = ["s01_perdidas"] if change == "scene file" else BOTH
    assert video.render(final=change == "quality") == expected


def test_failed_scene_is_named_and_others_finish(video):
    video.scene.write_text("FAIL")
    with pytest.raises(UserError, match="(?s)s01_perdidas.*circulo"):
        video.render()
    video.scene.write_text("fixed")
    assert video.render() == ["s01_perdidas"]


def test_hung_scene_is_stopped_and_named(video, monkeypatch):
    monkeypatch.setattr(render, "SCENE_LIMIT_S", 1)
    video.scene.write_text("HANG")
    with pytest.raises(UserError, match="s01_perdidas.*stopped"):
        video.render()


def test_half_written_clip_is_never_reused(video):
    video.scene.write_text("HALF")
    for _ in range(2):
        with pytest.raises(UserError, match="s01_perdidas"):
            video.render()
    assert (video.path / "drawn.txt").read_text().split() == ["s01_perdidas"]


def test_final_refuses_while_a_scene_has_problems(video):
    video.scene.write_text("LATE")
    video.render()
    assert video.result.problems == ["scene 01: `a` is 0.5 s late"]
    with pytest.raises(UserError, match="scene 01: `a` is 0.5 s late"):
        video.render(final=True)
    assert not list((video.path / "output").glob("calor-01-mudo.mp4"))


def test_missing_scene_files_are_all_named_before_any_work(video):
    video.scene.unlink()
    (video.path / "scenes/s02_lazo_abierto.py").unlink()
    with pytest.raises(UserError, match="(?s)s01_.*s02_"):
        video.render()
    assert not (video.path / "voice").exists()


def test_draft_saves_one_image_per_moment(video):
    video.render()
    names = [p.name for p in sorted((video.path / "build/frames").iterdir())]
    assert names == [
        "s01-1-diferencia.png",
        "s01-2-calor.png",
        "s01-3-pensar-mid.png",
        "s01-3-pensar.png",
        "s01-4-apagarse.png",
        "s02-1-constante.png",
    ]


def test_image_is_taken_once_the_moments_motion_is_over():
    timeline = Timeline("01", 9.0, {"a": 1.0, "b": 5.0, "c": 5.1}, Path())
    # Long moments also get one halfway, for what appears and leaves before the end.
    assert render.image_times(timeline) == {"1-a-mid": 2.83, "1-a": 4.65, "2-b": 5.0, "3-c-mid": 6.95, "3-c": 8.8}


def test_scene_that_dies_without_a_message_shows_its_exit_code(video):
    video.scene.write_text("CRASH")
    with pytest.raises(UserError, match="s01_perdidas.*139"):
        video.render()


@pytest.mark.slow
def test_sample_end_to_end_silent(tmp_path, capsys):
    folder = tmp_path / "calor" / "01"
    shutil.copytree(SAMPLE, folder)
    assert cli.main(["render", str(folder), "--silent"]) == 0
    assert "calor-01-borrador-mudo.mp4" in capsys.readouterr().out
    s = streams(folder / "output/calor-01-borrador-mudo.mp4")
    assert abs(float(s["video"]["duration"]) - float(s["audio"]["duration"])) <= 1 / 15
    expected = sum(json.loads((folder / f"build/s0{n}.json").read_text())["duration"] for n in (1, 2))
    assert int(s["video"]["nb_frames"]) / 15 == pytest.approx(expected, abs=2 / 15)
