"""Draw the scenes that changed, several at once, and join them with the voice."""

import hashlib
import json
import os
import subprocess
import sys
import wave
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from tiza import draw, scene
from tiza.project import UserError, load_settings
from tiza.script import Scene, parse_script
from tiza.timing import RATE, Timeline, decode
from tiza.voice import Silent, get_source, voice_video

DRAW = [sys.executable, "-m", "tiza.draw"]
SCENE_LIMIT_S = 20 * 60
DRAFT, FINAL = (480, 15), (1080, 30)  # height and frames per second


@dataclass(frozen=True)
class Result:
    path: Path
    problems: list[str]


def render(folder: Path, final: bool = False, silent: bool = False) -> Result:
    folder = folder.resolve()
    settings = load_settings()
    scenes = parse_script(folder / "script.md")
    files = _scene_files(folder, scenes)
    timelines = voice_video(folder, scenes, Silent() if silent else get_source(settings))
    height, fps = FINAL if final else DRAFT
    quality = {
        "height": height,
        "fps": fps,
        "codec": settings["render"]["codec"],
        "options": settings["render"]["options"],
    }
    clips = folder / "build/clips"
    clips.mkdir(parents=True, exist_ok=True)

    def run(item: tuple[Scene, Path, Timeline]) -> tuple[Path, list[str]] | UserError:
        try:
            return _clip(clips, *item, quality, settings["root"])
        except UserError as e:
            return e

    with ThreadPoolExecutor(settings["render"]["parallel"]) as pool:
        results = list(pool.map(run, zip(scenes, files, timelines)))
    if failed := [str(r) for r in results if isinstance(r, UserError)]:
        raise UserError("\n".join(failed))
    problems = [f"scene {s.number}: {p}" for s, (_, found) in zip(scenes, results) for p in found]
    if final and problems:
        raise UserError("fix these before the final video:\n" + "\n".join(f"  {p}" for p in problems))
    drawn = [clip for clip, _ in results]
    if not final:
        _save_frames(folder / "build/frames", drawn, timelines)
    name = f"{folder.parent.name}-{folder.name}{'' if final else '-borrador'}{'-mudo' if silent else ''}.mp4"
    (folder / "output").mkdir(exist_ok=True)
    return Result(_join(folder, drawn, timelines, fps, folder / "output" / name, silent), problems)


def _scene_files(folder: Path, scenes: list[Scene]) -> list[Path]:
    files, missing = [], []
    for s in scenes:
        found = list((folder / "scenes").glob(f"s{s.number}_*.py"))
        files += found[:1]
        if len(found) != 1:
            missing.append(f"scene {s.number}: expected one file scenes/s{s.number}_*.py, found {len(found)}")
    if missing:
        raise UserError("\n".join(missing))
    return files


def _clip(clips: Path, s: Scene, file: Path, t: Timeline, quality: dict, root: Path) -> tuple[Path, list[str]]:
    """Return the scene's clip and its problems, drawing it only if something it depends on changed."""
    shared = sorted(file.parent.parent.glob("*.py"))  # calculations.py and drawings.py
    parts = [
        file.read_text(),
        s.source_text,
        json.dumps([t.duration, t.moments, quality], sort_keys=True),
        *(f.name + f.read_text() for f in shared),
        Path(scene.__file__).read_text(),
        Path(draw.__file__).read_text(),
    ]
    base = clips / hashlib.sha256("\0".join(parts).encode()).hexdigest()[:16]
    clip, report = base.with_suffix(".mp4"), base.with_suffix(".json")
    if not (clip.exists() and report.exists()):
        new_clip, new_report, job = (base.with_suffix(f".tmp.{x}") for x in ("mp4", "json", "job"))
        timeline = {"duration": t.duration, "moments": t.moments}
        paths = {"scene": str(file), "clip": str(new_clip), "report": str(new_report)}
        job.write_text(json.dumps({**quality, **paths, "timeline": timeline}))
        try:
            done = subprocess.run(
                [*DRAW, str(job)], capture_output=True, text=True, timeout=SCENE_LIMIT_S, env=_environment(root)
            )
        except subprocess.TimeoutExpired:
            raise UserError(f"{file.stem}: stopped after {SCENE_LIMIT_S} s without finishing") from None
        if done.returncode:
            raise UserError(f"{file.stem} failed (exit code {done.returncode}):\n{done.stderr.strip()[-3000:]}")
        new_clip.rename(clip)
        new_report.rename(report)
    return clip, json.loads(report.read_text())


def _environment(root: Path) -> dict[str, str]:
    """Libraries in .local-lib, if any, come first. See AGENTS.md."""
    local = root / ".local-lib"
    if not local.exists():
        return dict(os.environ)
    rest = os.environ.get("LD_LIBRARY_PATH")
    return {**os.environ, "LD_LIBRARY_PATH": f"{local}:{rest}" if rest else str(local)}


def image_times(t: Timeline) -> dict[str, float]:
    """When to take each moment's images: at the end of its motion and, if it's long, also halfway."""
    ends = [s - scene.LEAD_S - 0.05 for s in list(t.moments.values())[1:]] + [t.duration - 0.2]
    times = {}
    for i, ((name, start), end) in enumerate(zip(t.moments.items(), ends), 1):
        if end - start > 3:
            times[f"{i}-{name}-mid"] = round((start + end) / 2, 2)
        times[f"{i}-{name}"] = round(max(start, end), 2)
    return times


def _save_frames(folder: Path, clips: list[Path], timelines: list[Timeline]) -> None:
    folder.mkdir(exist_ok=True)
    for old in folder.glob("s*.png"):
        old.unlink()
    for clip, t in zip(clips, timelines):
        for name, at in image_times(t).items():
            _ffmpeg("-ss", f"{at:.2f}", "-i", clip, "-frames:v", "1", folder / f"s{t.scene}-{name}.png")


def _join(folder: Path, clips: list[Path], timelines: list[Timeline], fps: int, out: Path, silent: bool) -> Path:
    # Each scene's audio is cut or padded to its picture, so small differences can't add up.
    audio = []
    for clip, t in zip(clips, timelines):
        samples = np.zeros(round(_frame_count(clip) * RATE / fps), np.float32)
        voice = decode(t.audio, RATE)[: len(samples)]
        samples[: len(voice)] = voice
        audio.append(samples)
    build = folder / "build"
    with wave.open(str(build / "audio.wav"), "wb") as w:
        w.setparams((1, 2, RATE, 0, "NONE", ""))
        w.writeframes((np.concatenate(audio) * 32767).astype("<i2").tobytes())
    (build / "clips.txt").write_text("".join(f"file 'clips/{c.name}'\n" for c in clips))
    part = out.with_suffix(".tmp.mp4")
    loudness = [] if silent else ["-af", "loudnorm=I=-16:TP=-1.5"]
    _ffmpeg(
        *("-f", "concat", "-i", build / "clips.txt", "-i", build / "audio.wav", "-map", "0:v", "-map", "1:a"),
        *("-c:v", "copy", *loudness, "-ar", str(RATE), "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart"),
        part,
    )
    part.rename(out)
    return out


def _frame_count(clip: Path) -> int:
    command = ["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=nb_frames", "-of", "csv=p=0"]
    return int(subprocess.run([*command, clip], capture_output=True, text=True, check=True).stdout)


def _ffmpeg(*args) -> None:
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)
