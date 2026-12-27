import re
import shutil
import tomllib
from pathlib import Path

import pytest

from tiza import cli, project
from tiza.project import LANGUAGES, SKILL, UserError, languages, load_settings
from tiza.script import parse_script
from tiza.voice import get_source

ROOT = Path(__file__).parents[1]
ROLES = {"researcher", "writer", "fact-checker", "teacher", "language-editor", "animator", "picture-reviewer"}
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


@pytest.mark.parametrize("role", ["fact-checker", "teacher", "language-editor", "picture-reviewer"])
def test_reviewers_share_one_findings_format(role):
    text = (SKILL / f"roles/{role}.md").read_text()
    assert "## 1. serious" in text and "Problem:" in text and "Answer:" in text


def test_the_writers_example_is_a_valid_script(tmp_path):
    example = re.search(r"```\n(Language: .*?)```", (SKILL / "roles/writer.md").read_text(), re.S)
    (tmp_path / "script.md").write_text(example[1])
    assert parse_script(tmp_path / "script.md")


@pytest.mark.parametrize("code", languages())
def test_language_has_all_it_needs(code):
    from faster_whisper.tokenizer import _LANGUAGE_CODES
    from num2words import CONVERTER_CLASSES

    folder = LANGUAGES / code
    assert {p.name for p in folder.iterdir()} == {"guide.md", "banned.txt", "language.toml"}
    assert set(tomllib.loads((folder / "language.toml").read_text())) == {"gemini", "edge", "words_per_minute"}
    assert code in _LANGUAGE_CODES and code in CONVERTER_CLASSES


FRENCH = "Language: fr\n\n# Scene 01 — Pertes\nLa chaleur sort par les murs.\n- «les murs» → `murs`: x\nSources: calculated\n"


def test_a_new_language_is_only_a_folder(tmp_path, config, monkeypatch, capsys):
    folder = shutil.copytree(LANGUAGES, tmp_path / "languages") / "fr"
    folder.mkdir()
    (folder / "guide.md").write_text("x")
    (folder / "banned.txt").write_text("il est important de noter\n")
    (folder / "language.toml").write_text('gemini = "g"\nedge = "fr-FR-HenriNeural"\nwords_per_minute = 6\n')
    monkeypatch.setattr(project, "LANGUAGES", tmp_path / "languages")
    (config / "fr.md").write_text("x")

    script = tmp_path / "script.md"
    script.write_text(FRENCH)
    assert cli.main(["check", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "in fr" in out and "about 1.0 min" in out
    assert get_source(load_settings(), "fr", "edge").settings()["voice"] == "fr-FR-HenriNeural"
    cli.main(["doctor"])
    assert "fr.md" in capsys.readouterr().out
    script.write_text(FRENCH.replace("La chaleur", "Il est important de noter que la chaleur"))
    with pytest.raises(UserError, match="il est important de noter"):
        parse_script(script)
