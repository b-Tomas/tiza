"""Project settings, API keys and the error type shown to the user."""

import os
import tomllib
from pathlib import Path


class UserError(Exception):
    """Something the user or agent can fix. Shown as plain text, without a traceback."""


def load_settings() -> dict:
    """Read tiza.toml from the current folder or the nearest parent that has one."""
    here = Path.cwd()
    for folder in (here, *here.parents):
        file = folder / "tiza.toml"
        if file.exists():
            try:
                return {**tomllib.loads(file.read_text()), "root": folder}
            except tomllib.TOMLDecodeError as e:
                raise UserError(f"{file}: {e}") from None
    raise UserError("no tiza.toml here or in any parent folder; run this from inside the project")


def load_env(root: Path) -> dict[str, str]:
    """Read .env. Variables already set in the environment win."""
    values = {}
    file = root / ".env"
    for line in file.read_text().splitlines() if file.exists() else []:
        name, eq, value = line.strip().removeprefix("export ").partition("=")
        if eq and not name.startswith("#"):
            values[name.strip()] = value.strip().strip("'\"")
    return {**values, **os.environ}
