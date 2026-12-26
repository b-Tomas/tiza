"""The tiza command."""

import argparse
import sys
from pathlib import Path

from tiza.project import UserError
from tiza.script import parse_script

WORDS_PER_MINUTE = 180  # measured on the Gemini voice


def check(args: argparse.Namespace) -> None:
    scenes = parse_script(args.folder / "script.md")
    blocks = [b for s in scenes for b in s.blocks]
    minutes = sum(len(b.words) for b in blocks) / WORDS_PER_MINUTE
    print(f"script ok: {len(scenes)} scenes, {len(blocks)} voice requests, about {minutes:.1f} min")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="tiza", description="Make narrated, animated videos.")
    commands = parser.add_subparsers(dest="command", required=True)
    p = commands.add_parser("check", help="check script.md and report every problem")
    p.add_argument("folder", type=Path)
    p.set_defaults(run=check)
    args = parser.parse_args(argv)
    try:
        args.run(args)
    except UserError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0
