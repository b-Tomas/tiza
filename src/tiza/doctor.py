"""What this machine still needs to make a video."""

import shutil
import subprocess
import sys
import tempfile

import manimpango

from tiza.project import config_dir, drawing_env, load_env, load_settings

TOOLS = ("ffmpeg", "ffprobe", "latex", "dvisvgm")
FONT = "Noto Sans"
# Draws one for real, because latex and dvisvgm can be installed and still not work.
FORMULA = [
    sys.executable,
    "-c",
    "import sys; from manim import MathTex, config; config.media_dir = sys.argv[1]; MathTex(r'\\frac{dT}{dt}')",
]


def find_problems() -> list[str]:
    missing = [t for t in TOOLS if not shutil.which(t)]
    problems = [f"{t} isn't installed" for t in missing]
    if not {"latex", "dvisvgm"} & set(missing):
        with tempfile.TemporaryDirectory() as media:
            done = subprocess.run([*FORMULA, media], capture_output=True, text=True, env=drawing_env())
        if done.returncode:
            problems.append(f"a formula can't be drawn:\n{(done.stdout + done.stderr).strip()[-1500:]}")
    if FONT not in manimpango.list_fonts():
        problems.append(f"the font {FONT} isn't installed")
    if load_settings()["voice"]["source"] == "gemini" and not load_env().get("GEMINI_API_KEY", "").strip():
        problems.append(
            "GEMINI_API_KEY is missing. Get a free key at https://aistudio.google.com/apikey "
            f"and put it in {config_dir() / '.env'} as GEMINI_API_KEY=... Without it, only --silent works"
        )
    return problems
