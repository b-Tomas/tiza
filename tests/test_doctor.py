import sys
from pathlib import Path

import pytest

from tiza import cli, doctor

KEY = "secret-key-123"


@pytest.fixture
def ready(config, monkeypatch):
    """A machine with everything, without drawing a real formula."""
    (config / ".env").write_text(f"GEMINI_API_KEY={KEY}\n")
    monkeypatch.setattr(doctor, "TOOLS", ())
    monkeypatch.setattr(doctor, "FORMULA", [sys.executable, "-c", "pass"])
    monkeypatch.setattr(doctor, "FONT", next(iter(doctor.manimpango.list_fonts())))


def test_ready_machine_gets_the_path_of_the_instructions(ready, capsys):
    assert cli.main(["doctor"]) == 0
    out = capsys.readouterr().out
    path = next(line.split(": ", 1)[1] for line in out.splitlines() if line.startswith("instructions: "))
    assert Path(path).name == "SKILL.md" and Path(path).exists()
    assert KEY not in out


def test_every_missing_thing_is_named_at_once(ready, config, monkeypatch, capsys):
    (config / ".env").unlink()
    monkeypatch.setattr(doctor, "TOOLS", ("no-such-tool", "nor-this-one"))
    monkeypatch.setattr(doctor, "FONT", "No Such Font")
    assert cli.main(["doctor"]) == 1
    out = capsys.readouterr().out
    assert all(x in out for x in ("no-such-tool", "nor-this-one", "No Such Font", "GEMINI_API_KEY", str(config / ".env")))


def test_installed_tools_that_cannot_draw_a_formula_are_a_problem(ready, monkeypatch):
    fail = "import sys; sys.exit('dvisvgm: cannot open libwoff2enc.so')"
    monkeypatch.setattr(doctor, "FORMULA", [sys.executable, "-c", fail])
    assert ["libwoff2enc" in p for p in doctor.find_problems()] == [True]


@pytest.mark.slow
def test_real_formula_draws_here(ready, monkeypatch):
    monkeypatch.undo()
    assert not [p for p in doctor.find_problems() if "formula" in p]
