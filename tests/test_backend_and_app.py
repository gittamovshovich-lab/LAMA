"""Integration tests for the backend factory and the headless smoke path."""
from src.backend import build_client
from src.config import Config
from src.mock_backend import MockClient
from src.ollama_client import OllamaClient


def test_mock_flag_forces_mock():
    cfg = Config.from_env({"OLLAMA_MOCK": "1"})
    assert isinstance(build_client(cfg), MockClient)


def test_unreachable_server_falls_back_to_mock(monkeypatch):
    # Force ping() to fail so the factory should fall back to the mock.
    monkeypatch.setattr(OllamaClient, "ping", lambda self: False)
    cfg = Config.from_env({"OLLAMA_MOCK": "0"})
    assert isinstance(build_client(cfg, auto_fallback=True), MockClient)


def test_live_client_when_reachable(monkeypatch):
    monkeypatch.setattr(OllamaClient, "ping", lambda self: True)
    cfg = Config.from_env({"OLLAMA_MOCK": "0"})
    assert isinstance(build_client(cfg, auto_fallback=True), OllamaClient)


def test_smoke_runs_offline(monkeypatch, capsys):
    monkeypatch.setenv("OLLAMA_MOCK", "1")
    import app

    rc = app.smoke()
    out = capsys.readouterr().out
    assert rc == 0
    assert "Assistant:" in out


def test_main_smoke_entrypoint(monkeypatch):
    monkeypatch.setenv("OLLAMA_MOCK", "1")
    import app

    assert app.main(["--smoke"]) == 0


def test_main_gui_path_unpacks_run_gui(monkeypatch):
    """Guard: main() must unpack run_gui()'s (root, app) tuple before mainloop."""
    monkeypatch.setenv("OLLAMA_MOCK", "1")
    import app
    from src import gui_tk

    looped = {}

    class FakeRoot:
        def mainloop(self):
            looped["yes"] = True

    monkeypatch.setattr(gui_tk, "run_gui", lambda *a, **k: (FakeRoot(), object()))
    assert app.main([]) == 0
    assert looped.get("yes") is True
