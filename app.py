"""Entry point for the Tkinter local-LLM chat app (noamayar-ex07, version 1).

Usage
-----
    python app.py                 # launch the GUI
    python app.py --smoke         # headless: send one message, print reply (CI)
    python app.py --screenshot screenshots/app.png   # render GUI + grab a PNG

Configuration comes from environment variables / a ``.env`` file (see
``.env.example``). With ``OLLAMA_MOCK=1`` — or whenever no Ollama server is
running — the app uses a deterministic offline backend so it always launches.
"""
from __future__ import annotations

import argparse
import sys

from src.backend import build_client
from src.chat_session import ChatSession
from src.config import Config
from src.mock_backend import MockClient


def _make(config: Config | None = None):
    config = config or Config.from_env()
    client = build_client(config)
    session = ChatSession(system_prompt=config.system_prompt)
    kind = "mock" if isinstance(client, MockClient) else "live"
    label = f"{config.model}"
    return config, client, session, kind, label


def smoke() -> int:
    """Send one message through the stack without a display. Returns exit code."""
    _config, client, session, kind, label = _make()
    session.add_user("Hello in one sentence, who are you?")
    result = client.chat(session.to_messages())
    print(f"[backend={kind} model={label}] tokens~{result.total_tokens}")
    print("Assistant:", result.content)
    return 0 if result.content else 1


def screenshot(path: str) -> int:
    """Launch the GUI, inject a sample conversation, and save a PNG of it."""
    from src.gui_tk import run_gui  # imported lazily so --smoke needs no display

    _config, client, session, _kind, label = _make()
    root, app = run_gui(client, session, label)
    app.seed_demo()
    # The window must be mapped & exposed for Tk to paint the Text content, so
    # we show it briefly on-screen and pump the event loop. PrintWindow then
    # captures only this window's own pixels (never the surrounding desktop).
    root.geometry("720x640+160+120")
    root.deiconify()
    root.lift()
    root.attributes("-topmost", True)
    for _ in range(8):
        root.update_idletasks()
        root.update()
    try:
        from tools.screenshot import capture_tk_window

        capture_tk_window(root, path)
        print(f"saved screenshot -> {path}")
        rc = 0
    except Exception as exc:
        print(f"[screenshot] capture failed ({exc}). "
              "Run on a Windows desktop session with Pillow installed.")
        rc = 1
    finally:
        root.destroy()
    return rc


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Local-LLM Tkinter chat (Ollama).")
    parser.add_argument("--smoke", action="store_true", help="headless one-shot test")
    parser.add_argument("--screenshot", metavar="PATH", help="render GUI and save PNG")
    args = parser.parse_args(argv)

    if args.smoke:
        return smoke()
    if args.screenshot:
        return screenshot(args.screenshot)

    # Normal interactive launch.
    config, client, session, kind, label = _make()
    from src.gui_tk import run_gui

    root, _app = run_gui(client, session, label)
    root.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
