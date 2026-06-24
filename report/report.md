# Report — Local-LLM Desktop Chat (v1, Tkinter)

**Group:** noamayar (Yaara Lipshitz · Noa) · **Exercise:** ex07 · **Version 1 of 3**

## 1. What we built
A standard-library Tkinter desktop chat app that holds a multi-turn conversation
with a local Ollama model over the **OpenAI-compatible, key-authenticated** HTTP
API. It ships with an offline mock backend so it runs and is fully tested without
Ollama installed.

## 2. How it works
`app.py` loads `Config` (env/`.env`), `build_client()` returns a live
`OllamaClient` or the `MockClient` (auto-fallback if the server is down), and the
Tkinter `ChatApp` drives the conversation through a `ChatSession`. The blocking
model call runs on a worker thread; the reply is marshalled back to the UI.

## 3. The API-key requirement
We POST to `http://localhost:11434/v1/chat/completions` with
`Authorization: Bearer <OLLAMA_API_KEY>`. Ollama ignores the key value locally,
but the request is genuinely key-based and the same code authenticates against
Ollama Turbo / a remote gateway. See `docs/PRD.md §7`.

## 4. Evidence
- **Tests:** 44 passing, **88%** line coverage (`pytest --cov`). Network faked via
  monkeypatch; GUI exercised on a real withdrawn window.
- **Experiments:** injection P/R/F1 = **1.0**; bounded context trimming; ~11 ms
  mock latency. Charts in `experiments/`.
- **Screenshot:** `screenshots/app_tkinter.png` (captured with Win32 PrintWindow).

## 5. Honest limitations
- Ollama was **not installed** on the build machine, so the live path is verified
  by unit tests against the faked HTTP layer, and the app was exercised end-to-end
  in mock mode. Running against a real model needs only `ollama serve` + a pulled
  model and `OLLAMA_MOCK=0`.
- The injection detector is pattern-based (awareness/defence demo, not a complete
  guardrail).

## 6. Result
All functional and non-functional requirements met; the app is reproducible on a
clean venv and proven to run via the screenshot and the green test suite.
