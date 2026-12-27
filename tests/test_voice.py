import wave

import pytest

from tiza import cli
from tiza.project import UserError, load_settings
from tiza.script import parse_script
from tiza.voice import Silent, get_source, voice_block, voice_video

SCRIPT = """# Escena 01 — Prueba
El error sube mucho.
- «sube» → `sube`: x
- pausa 1 → `espera`: x
Después baja.
Fuentes: calculado
"""


class Counting(Silent):
    def __init__(self):
        self.texts = []

    def synthesize(self, text, out_wav):
        self.texts.append(text)
        return super().synthesize(text, out_wav)


@pytest.fixture
def run(tmp_path):
    def go(text=SCRIPT):
        (tmp_path / "script.md").write_text(text)
        source = Counting()
        voice_video(tmp_path, parse_script(tmp_path / "script.md"), source)
        return source.texts

    return go


def test_second_run_generates_nothing(run):
    assert len(run()) == 2
    assert run() == []


def test_editing_a_moment_generates_nothing(run):
    run()
    assert run(SCRIPT.replace("«sube» → `sube`", "«mucho» → `otro`")) == []


def test_editing_one_sentence_regenerates_one_block(run):
    run()
    assert run(SCRIPT.replace("Después baja.", "Después baja rápido.")) == ["Después baja rápido."]


def test_changing_the_voice_regenerates(run, monkeypatch):
    run()
    monkeypatch.setattr(Silent, "settings", lambda self: {"voice": "another"})
    assert len(run()) == 2


def test_silent_source_times_every_word(tmp_path):
    (tmp_path / "script.md").write_text(SCRIPT)
    block = parse_script(tmp_path / "script.md")[0].blocks[0]
    clip = voice_block(tmp_path, block, Silent(), "es")
    assert clip.words == pytest.approx((0, 1 / 3, 2 / 3, 1))
    assert clip.duration == pytest.approx(4 / 3, abs=0.03)


def test_failed_word_timing_does_not_ask_for_the_voice_again(tmp_path, monkeypatch):
    class NoTimes(Counting):
        def synthesize(self, text, out_wav):
            super().synthesize(text, out_wav)

    (tmp_path / "script.md").write_text(SCRIPT)
    block = parse_script(tmp_path / "script.md")[0].blocks[0]
    source = NoTimes()

    def broken(audio, words, language):
        raise RuntimeError("speech recognition crashed")

    monkeypatch.setattr("tiza.voice.locate", broken)
    with pytest.raises(RuntimeError):
        voice_block(tmp_path, block, source, "es")
    monkeypatch.setattr("tiza.voice.locate", lambda audio, words, language: [0.0] * len(words))
    assert len(voice_block(tmp_path, block, source, "es").words) == 4
    assert len(source.texts) == 1


def test_unknown_source_is_a_clear_error():
    with pytest.raises(UserError, match="robot"):
        get_source(load_settings(), "es", "robot")


def test_each_language_has_its_voice(config):
    def voice(language, name=None):
        return get_source(load_settings(), language, name).settings()["voice"]

    assert (voice("es"), voice("es", "edge")) == ("es-419-advisor-10", "es-AR-TomasNeural")
    assert voice("en", "edge") == "en-US-AndrewNeural" and voice("en") not in ("", voice("es"))
    (config / "tiza.toml").write_text('[en]\nedge = "en-GB-OliverNeural"\n')
    assert (voice("en", "edge"), voice("es", "edge")) == ("en-GB-OliverNeural", "es-AR-TomasNeural")


def test_words_are_located_in_the_scripts_language(tmp_path, monkeypatch):
    class NoTimes(Silent):
        def synthesize(self, text, out_wav):
            super().synthesize(text, out_wav)

    asked = []
    monkeypatch.setattr("tiza.voice.locate", lambda audio, words, language: asked.append(language) or [0.0] * len(words))
    (tmp_path / "script.md").write_text("Language: en\n\n# Scene 01 — Losses\nMore heat is lost.\nSources: calculated\n")
    voice_video(tmp_path, parse_script(tmp_path / "script.md"), NoTimes())
    assert asked == ["en"]


def test_voice_command_prints_moment_times(tmp_path, capsys):
    (tmp_path / "script.md").write_text(SCRIPT)
    assert cli.main(["voice", str(tmp_path), "--silent"]) == 0
    out = capsys.readouterr().out
    assert "scene 01" in out and out.index("sube") < out.index("espera")
    with wave.open(str(tmp_path / "build/s01.wav")) as w:
        assert w.getnframes() > 0
