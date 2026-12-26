from pathlib import Path

import pytest

from tiza import cli
from tiza.project import UserError, load_env, load_settings
from tiza.script import parse_script

SAMPLE = Path(__file__).parent / "fixtures/sample"


@pytest.fixture
def parse(tmp_path):
    def run(body, sources="Fuentes: calculado"):
        path = tmp_path / "script.md"
        path.write_text(f"# Escena 01 — Prueba\n{body}\n{sources}\n")
        return parse_script(path)[0]

    return run


def test_pause_at_the_end_of_a_scene_makes_no_voice_request(parse):
    scene = parse("Sube.\n- pausa 3 → `final`: x")
    assert [b.pause for b in scene.blocks] == [(3.0, "final")]


def test_sample_parses():
    a, b = parse_script(SAMPLE / "script.md")
    assert (a.number, a.name, b.number, b.name) == ("01", "Perdidas", "02", "LazoAbierto")
    assert len(a.blocks) == 2 and a.blocks[0].pause == (2.0, "pensar")
    assert a.blocks[0].words[a.blocks[0].moments[1].word] == "más"
    assert a.blocks[1].text == "Por eso la calefacción nunca puede apagarse del todo."
    assert "`calor`" in a.source_text and "LazoAbierto" not in a.source_text


def test_repeated_phrase_uses_first_after_previous_moment(parse):
    scene = parse("el error sube y el error baja\n- «sube» → `a`: x\n- «el error» → `b`: x")
    assert scene.blocks[0].moments[1].word == 4


def test_phrase_is_looked_up_from_the_paragraph_above_it(parse):
    scene = parse("El error sube.\n\nLuego el error baja.\n- «el error» → `b`: x")
    assert scene.blocks[0].moments[0].word == 4


def test_all_problems_reported_at_once(tmp_path):
    path = tmp_path / "script.md"
    path.write_text(
        "# Escena 01 — Prueba\n"
        "la salida sube y el error baja\n"
        "- «el error» → `a`: x\n"
        "- «la salida» → `b`: out of order\n"
        "- «no está» → `c`: missing\n"
        "- «baja» → `a`: repeated name\n"
    )
    with pytest.raises(UserError) as e:
        parse_script(path)
    message = str(e.value)
    assert message.count("line ") == 4
    assert "line 4" in message and "before" in message
    assert "line 5" in message and "line 6" in message and "Fuentes" in message


@pytest.mark.parametrize("text", ["Es simple: sube.", "Sube; baja.", "Sube — y baja.", "Sube – y baja."])
def test_colon_semicolon_and_dash_in_narration_are_problems(parse, text):
    with pytest.raises(UserError, match="line 2"):
        parse(text)


def test_time_of_day_colon_is_allowed(parse):
    assert parse("Son las 10:30 y hace frío.").blocks[0].words[2] == "10:30"


def test_banned_phrase_ignores_case_and_accents(parse):
    with pytest.raises(UserError, match="en conclusión"):
        parse("En conclusion, sube.")


@pytest.mark.parametrize(
    "body",
    ["- esto no es un momento", "- pausa 2 → `p`: x", "Sube.\n- pausa dos → `p`: x"],
)
def test_malformed_lines_are_problems(parse, body):
    with pytest.raises(UserError, match="line "):
        parse(body)


@pytest.mark.parametrize("extra", ["slides-02 p.3", "=== ANSWERS ===", "- «sube» → `b`: x", "- pausa 1 → `p`: x"])
def test_nothing_may_follow_the_sources(parse, extra):
    with pytest.raises(UserError, match="line 4: .*Fuentes"):
        parse("El error sube.", sources=f"Fuentes: calculado\n{extra}")


def test_check_command_reports_and_fails_without_traceback(tmp_path, capsys):
    assert cli.main(["check", str(SAMPLE)]) == 0
    assert "2 scenes, 3 voice requests" in capsys.readouterr().out
    assert cli.main(["check", str(tmp_path)]) == 1
    assert "script.md" in capsys.readouterr().err


def test_settings_and_env(tmp_path, monkeypatch):
    assert load_settings()["root"] == Path(__file__).parents[1]
    (tmp_path / ".env").write_text("# note\nexport A='one'\nB = \"two\"\nC=file\n")
    monkeypatch.setenv("C", "real")
    env = load_env(tmp_path)
    assert (env["A"], env["B"], env["C"]) == ("one", "two", "real")
