import io
import wave

import edge_tts
import pytest

from tiza import cli, render
from tiza.project import UserError
from tiza.voice import Edge, get_source

SETTINGS = {"voice": {"source": "gemini", "model": "m", "voice": "v", "edge_voice": "es-AR-ElenaNeural"}}


@pytest.fixture
def service(monkeypatch):
    """A stand-in for Microsoft's service: a second of sound and the given words."""

    class Service:
        words = [("Son", 0.1), ("30 grados", 0.4), ("y", 1.0), ("después", 1.2), ("baja", 1.6)]
        error = None
        asked = []

    def reply(self):
        if Service.error:
            raise Service.error
        data = io.BytesIO()
        with wave.open(data, "wb") as w:
            w.setparams((1, 2, 24000, 0, "NONE", ""))
            w.writeframes(bytes(96000))
        yield {"type": "audio", "data": data.getvalue()}
        for text, start in Service.words:
            yield {"type": "WordBoundary", "text": text, "offset": start * 1e7, "duration": 1e6}

    def start(self, text, voice, *, boundary):
        assert boundary == "WordBoundary"
        Service.asked.append((text, voice))

    monkeypatch.setattr(edge_tts.Communicate, "__init__", start)
    monkeypatch.setattr(edge_tts.Communicate, "stream_sync", reply)
    Service.asked = []
    return Service


def test_words_get_the_times_that_come_with_the_audio(service, tmp_path):
    starts = Edge("x").synthesize("Son 30 grados,\n\ny «después» baja.", tmp_path / "a.wav")
    # Words said as one, like a number and its unit, share a time.
    assert [round(s - Edge.EARLY_S, 2) for s in starts] == [0.1, 0.4, 0.4, 1.0, 1.2, 1.6]
    assert (tmp_path / "a.wav").stat().st_size > 48000


@pytest.mark.parametrize("error", [edge_tts.exceptions.NoAudioReceived("no audio"), OSError("no network"), TimeoutError()])
def test_service_that_fails_is_a_clear_error(service, tmp_path, error):
    service.error = error
    with pytest.raises(UserError, match="Microsoft"):
        Edge("x").synthesize("Hola.", tmp_path / "a.wav")


def test_a_voice_can_be_chosen_for_one_command():
    assert get_source(SETTINGS).settings()["source"] == "gemini"
    assert get_source(SETTINGS, "edge").settings() == {"source": "edge", "voice": "es-AR-ElenaNeural"}
    with pytest.raises(UserError, match="gemini, edge or silent"):
        get_source({"voice": {**SETTINGS["voice"], "source": "azure"}})


def test_voice_command_uses_edge_without_a_key(service, tmp_path, capsys):
    (tmp_path / "script.md").write_text(
        "# Escena 01 — Prueba\nSon 30 grados y después baja.\n- «baja» → `baja`: x\nFuentes: calculado\n"
    )
    assert cli.main(["voice", str(tmp_path), "--voice", "edge"]) == 0
    assert "baja" in capsys.readouterr().out and len(service.asked) == 1
    assert cli.main(["voice", str(tmp_path), "--voice", "edge"]) == 0
    assert len(service.asked) == 1


def test_render_command_passes_the_voice_on(monkeypatch, tmp_path):
    asked = []
    monkeypatch.setattr(render, "render", lambda folder, **options: asked.append(options) or render.Result(folder, []))
    for flags in ([], ["--voice", "edge"], ["--silent"]):
        assert cli.main(["render", str(tmp_path), *flags]) == 0
    assert [o["voice"] for o in asked] == [None, "edge", "silent"]
