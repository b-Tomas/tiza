import re
from pathlib import Path

import pytest

from tiza import cli
from tiza.project import SKILL
from tiza.script import parse_script

ROOT = Path(__file__).parents[1]
ROLES = {"researcher", "writer", "fact-checker", "teacher", "spanish-editor", "animator", "picture-reviewer"}
DOCS = [ROOT / "README.md", ROOT / "AGENTS.md", *sorted(SKILL.rglob("*.md"))]


def test_skill_links_every_role():
    assert {p.stem for p in (SKILL / "roles").glob("*.md")} == ROLES
    text = (SKILL / "SKILL.md").read_text()
    assert all(f"(roles/{role}.md)" in text for role in ROLES)
    assert len(text.splitlines()) <= 150


@pytest.mark.parametrize("doc", DOCS, ids=lambda p: p.name)
def test_links_and_commands_exist(doc, capsys):
    text = doc.read_text()
    for link in re.findall(r"\]\((?!https?:)([^)#]+)\)", text):
        target = (doc.parent / link).resolve()
        assert target.exists(), link
        assert SKILL not in doc.parents or SKILL in target.parents, f"{link} isn't installed with the skill"
    for command, flags in re.findall(r"`tiza (\w+)([^`]*)`", text):
        with pytest.raises(SystemExit) as e:
            cli.main([command, "--help"])
        assert e.value.code == 0, command
        shown = capsys.readouterr().out
        assert all(flag in shown for flag in re.findall(r"--\w+", flags)), flags


def test_skill_names_no_harness_or_model():
    names = r"\b(claude|gemini|gpt|codex|orca|agy|opus|sonnet|cursor|copilot|openai|anthropic)\b"
    for doc in SKILL.rglob("*.md"):
        assert not re.search(names, doc.read_text(), re.I), doc


@pytest.mark.parametrize("role", ["fact-checker", "teacher", "spanish-editor", "picture-reviewer"])
def test_reviewers_share_one_findings_format(role):
    text = (SKILL / f"roles/{role}.md").read_text()
    assert "## 1. serious" in text and "Problem:" in text and "Answer:" in text


def test_the_writers_example_is_a_valid_script(tmp_path):
    example = re.search(r"```\n(# Escena.*?)```", (SKILL / "roles/writer.md").read_text(), re.S)
    (tmp_path / "script.md").write_text(example[1])
    assert parse_script(tmp_path / "script.md")
