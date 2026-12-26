"""Draw one scene in its own process: python -m tiza.draw job.json"""

import importlib.util
import json
import sys
import tempfile
import traceback
from pathlib import Path

from tiza.project import UserError


def main(job_file: str) -> int:
    job = json.loads(Path(job_file).read_text())
    try:
        problems = draw(job)
    except UserError as e:
        print(e, file=sys.stderr)
        return 1
    except Exception:
        traceback.print_exc()
        return 1
    Path(job["report"]).write_text(json.dumps(problems))
    return 0


def draw(job: dict) -> list[str]:
    from manim import tempconfig

    from tiza.scene import BACKGROUND

    height = job["height"]
    # Next to the clip, so the finished file can be renamed into place.
    with tempfile.TemporaryDirectory(dir=Path(job["clip"]).parent) as media:
        settings = {
            "pixel_height": height,
            "pixel_width": 2 * round(height * 8 / 9),
            "frame_rate": job["fps"],
            "video_codec": job["codec"],
            "video_encoder_options": job["options"],
            "background_color": BACKGROUND,
            "media_dir": media,
            "disable_caching": True,
            "progress_bar": "none",
            "verbosity": "WARNING",
        }
        with tempconfig(settings):
            scene = _load(Path(job["scene"]))()
            scene.timeline = json.loads(Path(job["timeline"]).read_text())
            scene.render()
            Path(scene.renderer.file_writer.movie_file_path).replace(job["clip"])
    return scene.problems


def _load(file: Path) -> type:
    from tiza.scene import VideoScene

    sys.path.insert(0, str(file.parent.parent))  # so scenes can import calculations
    spec = importlib.util.spec_from_file_location(file.stem, file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    found = [
        c
        for c in vars(module).values()
        if isinstance(c, type) and issubclass(c, VideoScene) and c.__module__ == file.stem
    ]
    if len(found) != 1:
        raise UserError(f"{file.name} must have exactly one VideoScene, and it has {len(found)}")
    return found[0]


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
