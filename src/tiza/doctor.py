"""What this machine still needs to make a video."""

import shutil
import subprocess
import sys
import tempfile

import manimpango

from tiza.project import config_dir, drawing_env, load_env, load_settings

TOOLS = {"ffmpeg": "-version", "ffprobe": "-version", "latex": "--version", "dvisvgm": "--version"}
FONT = "Noto Sans"
# Draws one for real, because every tool can start and a LaTeX package still be missing.
FORMULA = [
    sys.executable,
    "-c",
    "import sys; sys.tracebacklimit = 0; from manim import MathTex, config; "
    "config.media_dir = sys.argv[1]; MathTex(r'\\frac{dT}{dt}')",
]


def find_problems() -> list[str]:
    problems = [p for tool, version in TOOLS.items() if (p := _tool_problem(tool, version))]
    if not problems:
        with tempfile.TemporaryDirectory() as media:
            done = subprocess.run([*FORMULA, media], capture_output=True, text=True, env=drawing_env())
        if done.returncode:
            problems.append(f"a formula can't be drawn:\n{(done.stdout + done.stderr).strip()[-1500:]}")
    if FONT not in manimpango.list_fonts():
        problems.append(f"the font {FONT} isn't installed")
    if load_settings()["voice"]["source"] == "gemini" and not load_env().get("GEMINI_API_KEY", "").strip():
        problems.append(
            "there's no GEMINI_API_KEY. Get a free key at https://aistudio.google.com/apikey "
            f"and put it in {config_dir() / '.env'} as GEMINI_API_KEY=... Without it, use --voice edge or --silent"
        )
    return problems


def _tool_problem(tool: str, version: str) -> str | None:
    if not shutil.which(tool):
        return f"{tool} isn't installed"
    done = subprocess.run([tool, version], capture_output=True, text=True, env=drawing_env())
    return f"{tool} is installed but doesn't start: {done.stderr.strip()[-500:]}" if done.returncode else None
