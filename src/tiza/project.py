"""Settings, API keys and the error type shown to the user."""

import os
import tomllib
from pathlib import Path

SKILL = Path(__file__).parent / "skill"  # what an agent reads to make a video
LANGUAGES = SKILL / "languages"  # one folder per language, named with its code


class UserError(Exception):
    """Something the user or agent can fix. Shown as plain text, without a traceback."""


def config_dir() -> Path:
    """The user's key and preferences, the same for every video."""
    return Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "tiza"


def languages() -> list[str]:
    """The codes of the languages a video can be in."""
    return sorted(p.name for p in LANGUAGES.iterdir() if p.is_dir())


def load_settings() -> dict:
    """defaults.toml and each language's language.toml, with what the user's own tiza.toml changes."""
    settings = tomllib.loads((Path(__file__).parent / "defaults.toml").read_text())
    for code in languages():
        settings[code] = tomllib.loads((LANGUAGES / code / "language.toml").read_text())
    file = config_dir() / "tiza.toml"
    try:
        changes = tomllib.loads(file.read_text()) if file.exists() else {}
    except tomllib.TOMLDecodeError as e:
        raise UserError(f"{file}: {e}") from None
    for section, values in changes.items():
        unknown = set(values) - set(settings[section]) if section in settings and isinstance(values, dict) else {section}
        if unknown:
            raise UserError(f"{file}: there's no setting called {', '.join(sorted(unknown))}")
        settings[section].update(values)
    return settings


def load_env() -> dict[str, str]:
    """Read the user's .env. Variables already set in the environment win."""
    values = {}
    file = config_dir() / ".env"
    for line in file.read_text().splitlines() if file.exists() else []:
        name, eq, value = line.strip().removeprefix("export ").partition("=")
        if eq and not name.startswith("#"):
            values[name.strip()] = value.strip().strip("'\"")
    return {**values, **os.environ}


def drawing_env() -> dict[str, str]:
    """The environment for programs that draw. Libraries in the user's lib folder, if any, come first."""
    local = config_dir() / "lib"
    if not local.exists():
        return dict(os.environ)
    rest = os.environ.get("LD_LIBRARY_PATH")
    return {**os.environ, "LD_LIBRARY_PATH": f"{local}:{rest}" if rest else str(local)}
