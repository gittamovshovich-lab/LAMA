# PLAN — build order & milestones (v1 Tkinter)

The plan mirrors the PRD and was followed top-to-bottom. Each milestone left the
test suite green before the next began.

## M1 — Core engine (no UI)
- `config.py` — env/`.env` loader → `Config` dataclass.
- `ollama_client.py` — OpenAI-compatible client (stdlib `urllib`), Bearer auth,
  `chat()`, `chat_stream()`, `ping()`.
- `mock_backend.py` — deterministic offline client with the same interface.
- `backend.py` — factory: mock / live / auto-fallback when server is down.
- Tests for all of the above with the network monkeypatched.

## M2 — Conversation & safety
- `chat_session.py` — message history, system-prompt isolation, turn trimming.
- `safety.py` — prompt-injection detector (regex patterns).
- Tests incl. injection flagging and trimming edge cases.

## M3 — GUI
- `gui_tk.py` — Tkinter window, threaded send, themed transcript, status bar.
- `app.py` — entry point with `--smoke` and `--screenshot` modes.
- GUI tests that build a real (withdrawn) window and skip if no display.

## M4 — Evidence & docs
- `experiments/run_experiments.py` — injection quality, context trimming, latency.
- `tools/screenshot.py` — Win32 PrintWindow capture → real proof-of-run PNG.
- PRD / PLAN / TODO / ARCHITECTURE, report, README (rubric-mapped), prompt log.

## Risks & mitigations
| Risk | Mitigation |
|---|---|
| Ollama not installed on the grader's machine | Mock mode + auto-fallback; app always launches. |
| Python 3.14 wheels missing for GUI libs | v1 uses **stdlib tkinter** — zero GUI deps. |
| GUI untestable headlessly | Tests skip on `TclError`; logic split out of Tk for pure unit tests. |
| Secret leakage | `.env` git-ignored; only `.env.example` committed. |
