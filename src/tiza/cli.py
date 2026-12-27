"""The tiza command."""

import argparse
import sys
from pathlib import Path

from tiza.project import SKILL, UserError, config_dir, languages, load_settings
from tiza.script import parse_script
from tiza.voice import get_source, voice_video


def check(args: argparse.Namespace) -> None:
    scenes = parse_script(args.folder / "script.md")
    blocks = [b for s in scenes for b in s.blocks]
    language = scenes[0].language
    speed = load_settings()[language]["words_per_minute"]
    minutes = sum(len(b.words) for b in blocks) / speed
    print(f"script ok, in {language}: {len(scenes)} scenes, {len(blocks)} voice requests, about {minutes:.1f} min")


def voice(args: argparse.Namespace) -> None:
    scenes = parse_script(args.folder / "script.md")
    for timeline in voice_video(args.folder, scenes, get_source(load_settings(), scenes[0].language, args.voice)):
        print(f"scene {timeline.scene}: {timeline.duration:.1f} s")
        for name, seconds in timeline.moments.items():
            print(f"  {seconds:6.2f}  {name}")


def render(args: argparse.Namespace) -> None:
    from tiza.render import render  # loads Manim, which is slow

    result = render(args.folder, final=args.final, voice=args.voice)
    print(result.path)
    for problem in result.problems:
        print(f"problem: {problem}")


def doctor(args: argparse.Namespace) -> int:
    from tiza.doctor import find_problems  # loads Manim's font library

    problems = find_problems()
    for problem in problems:
        print(f"problem: {problem}")
    print(f"instructions: {SKILL / 'SKILL.md'}")
    optional = ["tiza.toml", "roles.md", *(f"{code}.md" for code in languages())]
    own = [name for name in optional if (config_dir() / name).exists()]
    print(f"your settings: {config_dir()} (has {', '.join(own) or 'no optional files'})")
    print("how to fix them: https://github.com/b-Tomas/tiza#requirements" if problems else "ready")
    return 1 if problems else 0


def _add_voice_options(p: argparse.ArgumentParser) -> None:
    p.add_argument("--voice", choices=("gemini", "edge", "silent"), help="use this voice instead of the one in your settings")
    p.add_argument("--silent", action="store_const", dest="voice", const="silent", help="the same as --voice silent")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="tiza", description="Make narrated, animated videos.")
    commands = parser.add_subparsers(dest="command", required=True)
    p = commands.add_parser("check", help="check script.md and report every problem")
    p.add_argument("folder", type=Path)
    p.set_defaults(run=check)
    p = commands.add_parser("voice", help="generate the missing voice and time every moment")
    p.add_argument("folder", type=Path)
    _add_voice_options(p)
    p.set_defaults(run=voice)
    p = commands.add_parser("render", help="draw what changed and make the video; a draft unless --final")
    p.add_argument("folder", type=Path)
    p.add_argument("--final", action="store_true", help="full quality; refuses if a scene has problems")
    _add_voice_options(p)
    p.set_defaults(run=render)
    p = commands.add_parser("doctor", help="say what this machine still needs, and where the instructions are")
    p.set_defaults(run=doctor)
    args = parser.parse_args(argv)
    try:
        return args.run(args) or 0
    except UserError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
