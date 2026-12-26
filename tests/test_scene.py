import json
import subprocess
import sys

import pytest

pytestmark = pytest.mark.slow

FPS = 15
HEADER = "from manim import *\nfrom tiza.scene import *\n\nclass Prueba(VideoScene):\n    def animate(self):\n"


@pytest.fixture
def draw(tmp_path):
    """Draw one scene in its own process, as render does. Returns the process, problems and frame count."""

    def run(body, moments={"uno": 1.0, "dos": 2.0}, duration=3.0):
        (tmp_path / "scenes").mkdir()
        scene = tmp_path / "scenes/s01_prueba.py"
        scene.write_text(HEADER + "".join(f"        {line}\n" for line in body))
        clip, report, job = (tmp_path / n for n in ("clip.mp4", "report.json", "job.json"))
        job.write_text(
            json.dumps(
                {
                    "scene": str(scene),
                    "timeline": {"duration": duration, "moments": moments},
                    "height": 480,
                    "fps": FPS,
                    "codec": "libx264",
                    "options": {"crf": "30"},
                    "clip": str(clip),
                    "report": str(report),
                }
            )
        )
        done = subprocess.run([sys.executable, "-m", "tiza.draw", str(job)], capture_output=True, text=True)
        if done.returncode:
            return done, None, None
        probe = ["ffprobe", "-v", "error", "-show_entries", "stream=width,height,nb_frames", "-of", "json", str(clip)]
        stream = json.loads(subprocess.run(probe, capture_output=True, check=True).stdout)["streams"][0]
        assert (stream["width"], stream["height"]) == (854, 480)
        return done, json.loads(report.read_text()), int(stream["nb_frames"])

    return run


def test_scene_lasts_as_long_as_its_timeline(draw):
    done, problems, frames = draw(
        ["dot = Dot()", 'self.show("uno", FadeIn(dot))', 'self.show("dos", dot.animate.shift(RIGHT))']
    )
    assert problems == []
    assert abs(frames - 3.0 * FPS) <= 1


def test_show_starts_just_before_the_word_and_ends_before_the_next(draw):
    done, problems, _ = draw(
        [
            'self.show("uno", FadeIn(Dot()), t=5)',
            "print('ended', self.time)",
            'self.at("dos")',
            "print('dos', self.time)",
        ]
    )
    times = dict(line.split() for line in done.stdout.splitlines() if line.startswith(("ended", "dos")))
    assert problems == []
    assert float(times["ended"]) <= 1.7 + 1 / FPS
    assert float(times["dos"]) == pytest.approx(1.7, abs=1 / FPS)


def test_remaining_reaches_the_next_moment(draw):
    done, problems, _ = draw(
        ['self.at("uno")', "self.play(FadeIn(Dot()), run_time=self.remaining())", "print('t', self.time)"]
    )
    assert problems == []
    assert float(done.stdout.split()[-1]) == pytest.approx(1.7, abs=1 / FPS)


def test_show_can_last_until_the_next_moment(draw):
    done, problems, _ = draw(
        ['self.show("uno", FadeIn(Dot()), t=None)', "print('t', self.time)"], {"uno": 1.0, "dos": 2.5}
    )
    assert problems == []
    # The wait and the motion each round up to a whole frame.
    assert float(done.stdout.split()[-1]) == pytest.approx(2.2, abs=2 / FPS)


def test_late_visual_is_reported(draw):
    _, problems, _ = draw(["self.wait(2)", 'self.show("uno", FadeIn(Dot()))'])
    assert len(problems) == 1 and "uno" in problems[0] and "1.0 s late" in problems[0]


def test_visuals_past_the_audio_are_reported(draw):
    _, problems, _ = draw(["self.wait(4)"])
    assert len(problems) == 1 and "1.0 s past the end" in problems[0]


def test_unknown_moment_is_an_error_listing_valid_names(draw):
    done, *_ = draw(['self.at("tres")'])
    assert done.returncode == 1
    assert "tres" in done.stderr and "uno, dos" in done.stderr and "Traceback" not in done.stderr


def test_broken_scene_shows_where_it_failed(draw):
    done, *_ = draw(["self.nope()"])
    assert done.returncode == 1
    assert "s01_prueba.py" in done.stderr and "nope" in done.stderr


def test_scene_can_use_the_videos_calculations(draw, tmp_path):
    (tmp_path / "calculations.py").write_text("GAIN = 4\n")
    done, *_ = draw(["import calculations", "print('gain', calculations.GAIN)"])
    assert "gain 4" in done.stdout
