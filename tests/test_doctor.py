import sys
from pathlib import Path

import pytest

from tiza import cli, doctor

KEY = "secret-key-123"


@pytest.fixture
def ready(config, monkeypatch):
    """A machine with everything, without drawing a real formula."""
    (config / ".env").write_text(f"GEMINI_API_KEY={KEY}\n")
    monkeypatch.setattr(doctor, "TOOLS", {})
    monkeypatch.setattr(doctor, "FORMULA", [sys.executable, "-c", "pass"])
    monkeypatch.setattr(doctor, "FONT", next(iter(doctor.manimpango.list_fonts())))


def test_ready_machine_gets_the_path_of_the_instructions(ready, capsys):
    assert cli.main(["doctor"]) == 0
    out = capsys.readouterr().out
    path = next(line.split(": ", 1)[1] for line in out.splitlines() if line.startswith("instructions: "))
    assert Path(path).name == "SKILL.md" and Path(path).exists()
    assert KEY not in out


def test_only_the_optional_files_that_exist_are_named(ready, config, capsys):
    (config / "roles.md").write_text("x")
    (config / "es.md").write_text("x")
    cli.main(["doctor"])
    line = next(x for x in capsys.readouterr().out.splitlines() if x.startswith("your settings: "))
    assert line == f"your settings: {config} (has roles.md, es.md)"


def test_every_missing_thing_is_named_at_once(ready, config, monkeypatch, capsys):
    (config / ".env").unlink()
    monkeypatch.setattr(doctor, "TOOLS", {"no-such-tool": "--version", "nor-this-one": "--version"})
    monkeypatch.setattr(doctor, "FONT", "No Such Font")
    assert cli.main(["doctor"]) == 1
    out = capsys.readouterr().out
    assert all(x in out for x in ("no-such-tool", "nor-this-one", "No Such Font", "GEMINI_API_KEY", str(config / ".env")))


def test_tool_that_does_not_start_is_reported_with_its_own_error(ready, tmp_path, monkeypatch):
    tool = tmp_path / "dvisvgm"
    tool.write_text("#!/bin/sh\necho 'cannot open libwoff2enc.so' >&2\nexit 127\n")
    tool.chmod(0o755)
    monkeypatch.setattr(doctor, "TOOLS", {str(tool): "--version"})
    monkeypatch.setattr(doctor, "FORMULA", [sys.executable, "-c", "raise SystemExit('misleading')"])
    problems = doctor.find_problems()
    assert len(problems) == 1 and "libwoff2enc" in problems[0]


def test_tools_that_start_but_cannot_draw_a_formula_are_a_problem(ready, monkeypatch):
    monkeypatch.setattr(doctor, "FORMULA", [sys.executable, "-c", "raise SystemExit('no amsmath.sty')"])
    assert ["amsmath" in p for p in doctor.find_problems()] == [True]


@pytest.mark.slow
def test_real_formula_draws_here(ready, monkeypatch):
    monkeypatch.undo()
    assert not [p for p in doctor.find_problems() if "formula" in p]
