# ARCHITECTURE — v1 (Tkinter)

## Layers
```
              ┌─────────────────────────────┐
   app.py ──▶ │  gui_tk.ChatApp (Tkinter)   │   presentation
              └──────────────┬──────────────┘
                             │ uses
              ┌──────────────▼──────────────┐
              │ chat_session.ChatSession    │   conversation state
              │ safety.detect_injection     │   + injection guard
              └──────────────┬──────────────┘
                             │ sends messages via
              ┌──────────────▼──────────────┐
   backend.build_client ──▶  │  client       │   transport (swappable)
              │  OllamaClient  |  MockClient  │
              └──────────────┬──────────────┘
                             │ HTTP (urllib) Bearer key
              ┌──────────────▼──────────────┐
              │  Ollama /v1/chat/completions │   local model server
              └─────────────────────────────┘
```

## Key choices
- **Swappable transport.** `OllamaClient` and `MockClient` share an identical
  interface (`chat`, `chat_stream`, `ping`). `build_client()` picks one; nothing
  above the transport layer knows or cares which is live. (Liskov substitution.)
- **Stdlib only at runtime.** `tkinter` for UI, `urllib` for HTTP — so the app
  installs and runs on a bare venv even on bleeding-edge Python (3.14).
- **Threaded calls.** The blocking HTTP call runs on a worker thread; the reply
  is marshalled back to the Tk main loop via `root.after()`. The pure compute
  step (`_generate_reply`) is separated so it is unit-testable without Tk.
- **System-prompt isolation.** The system prompt is stored apart from user
  history and re-emitted first on every request, so user text cannot replace it.
- **Config precedence.** real env vars > `.env` file > dataclass defaults.

## Data shape
Messages are OpenAI-format `{"role": "...", "content": "..."}` dicts throughout,
so the same list flows from `ChatSession.to_messages()` straight into the client
and onto the wire with no translation.
