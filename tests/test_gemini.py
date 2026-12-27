import base64
import io
import json
import threading
import wave
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from tiza import voice
from tiza.project import UserError, load_settings
from tiza.script import parse_script
from tiza.voice import Gemini, get_source, voice_video

KEY = "secret-key-123"
SCRIPT = """# Escena 01 — Prueba
El error sube.
- pausa 1 → `a`: x
Después baja.
- pausa 1 → `b`: x
Al final se queda quieto.
Fuentes: calculado
"""


def audio_reply():
    data = io.BytesIO()
    with wave.open(data, "wb") as w:
        w.setparams((1, 2, 24000, 0, "NONE", ""))
        w.writeframes(bytes(48000))
    audio = {"type": "audio", "data": base64.b64encode(data.getvalue()).decode()}
    return 200, {"steps": [{"type": "thought"}, {"type": "model_output", "content": [audio]}]}


def error(code, message):
    return code, {"error": {"message": message}}


@pytest.fixture
def server(monkeypatch):
    """A local stand-in for Gemini that answers with a queue of replies."""

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            server.requests.append((self.headers["x-goog-api-key"], body))
            code, reply = server.replies.pop(0) if server.replies else audio_reply()
            if reply == "cut":
                self.send_response(code)
                self.send_header("Content-Length", "1000")
                self.end_headers()
                self.wfile.write(b"{")
                return
            self.send_response(code)
            self.end_headers()
            self.wfile.write(json.dumps(reply).encode())

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    server.replies, server.requests, server.waits = [], [], []
    server.source = Gemini("model-x", "voice-x", KEY, f"http://127.0.0.1:{server.server_port}")
    monkeypatch.setattr(voice.time, "sleep", server.waits.append)
    monkeypatch.setattr(voice, "locate", lambda audio, words, language: [0.0] * len(words))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield server
    server.shutdown()


@pytest.fixture
def scenes(tmp_path):
    (tmp_path / "script.md").write_text(SCRIPT)
    return parse_script(tmp_path / "script.md")


def test_sends_the_text_and_the_voice(server, scenes, tmp_path):
    voice_video(tmp_path, scenes, server.source)
    key, body = server.requests[0]
    assert key == KEY and body["model"] == "model-x"
    assert body["input"][0]["content"][0]["text"] == "El error sube."
    assert body["generation_config"]["speech_config"] == [{"voice": "voice-x"}]


def test_per_minute_limit_waits_and_continues(server, scenes, tmp_path):
    server.replies = [error(429, "limit: 3 requests per minute. Please retry in 58.2s")]
    voice_video(tmp_path, scenes, server.source)
    assert server.waits == [pytest.approx(59.2)] and len(server.requests) == 4


def test_daily_limit_stops_keeps_finished_blocks_and_resumes(server, scenes, tmp_path):
    server.replies = [audio_reply(), error(429, "limit: 10 requests per day. Please retry in 5s")]
    with pytest.raises(UserError, match="(?s)today.*--voice edge.*2 of 3"):
        voice_video(tmp_path, scenes, server.source)
    assert server.waits == [] and len(server.requests) == 2
    voice_video(tmp_path, scenes, server.source)
    assert len(server.requests) == 4


def test_daily_limit_is_recognized_at_the_end_of_a_long_message(server, scenes, tmp_path):
    server.replies = [error(429, "x" * 900 + " limit: 10 requests per day. Please retry in 5s")]
    with pytest.raises(UserError, match="today"):
        voice_video(tmp_path, scenes, server.source)


def test_waiting_is_announced_and_ends(server, scenes, tmp_path, capsys):
    server.replies = [error(429, "Quota used up. Please retry in 5s")] * 20
    with pytest.raises(UserError, match="Quota used up"):
        voice_video(tmp_path, scenes, server.source)
    assert len(server.waits) == 5
    assert "waiting 6 s" in capsys.readouterr().out


def test_reply_cut_halfway_stops_without_spending_more_requests(server, scenes, tmp_path):
    server.replies = [audio_reply(), (200, "cut")]
    with pytest.raises(UserError, match="(?s)cut.*2 of 3"):
        voice_video(tmp_path, scenes, server.source)
    assert len(server.requests) == 2


def test_503_retries_three_times(server, scenes, tmp_path):
    server.replies = [error(503, "busy")] * 4
    with pytest.raises(UserError, match="503"):
        voice_video(tmp_path, scenes, server.source)
    assert len(server.requests) == 4 and len(server.waits) == 3


def test_no_network_is_a_clear_error(server, scenes, tmp_path):
    source = Gemini("m", "v", KEY, "http://127.0.0.1:9")
    with pytest.raises(UserError, match="(?s)reach Gemini.*3 of 3"):
        voice_video(tmp_path, scenes, source)


def test_reply_without_audio_is_a_clear_error(server, scenes, tmp_path):
    server.replies = [(200, {"steps": [{"type": "model_output", "content": []}]})]
    with pytest.raises(UserError, match="no audio"):
        voice_video(tmp_path, scenes, server.source)


@pytest.mark.parametrize("code", [400, 401, 403, 500])
def test_error_messages_never_contain_the_key(server, scenes, tmp_path, code):
    server.replies = [error(code, f"API key {KEY} not valid")] * 4
    with pytest.raises(UserError) as e:
        voice_video(tmp_path, scenes, server.source)
    assert KEY not in str(e.value) and "not valid" in str(e.value)


def test_key_with_a_stray_line_ending_is_cleaned(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", KEY + "\r\n")
    assert get_source(load_settings(), "es").key == KEY


def test_key_is_only_needed_for_voice_that_is_missing(server, scenes, tmp_path):
    settings = load_settings()
    settings["voice"]["model"], settings["es"]["gemini"] = "model-x", "voice-x"
    keyless = get_source(settings, "es")
    with pytest.raises(UserError, match="GEMINI_API_KEY.*\\.env"):
        voice_video(tmp_path, scenes, keyless)
    voice_video(tmp_path, scenes, server.source)
    assert voice_video(tmp_path, scenes, keyless)
