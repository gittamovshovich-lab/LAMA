# TODO — tracked to completion (v1 Tkinter)

## Done
- [x] venv + `requirements.txt` (mandatory env management)
- [x] `Config` + `.env` loader (no python-dotenv dependency)
- [x] OpenAI-compatible Ollama client with Bearer API key
- [x] Streaming (`chat_stream`) + non-streaming (`chat`) paths
- [x] Deterministic offline mock backend (same interface)
- [x] Backend factory with auto-fallback to mock when server is down
- [x] ChatSession with system-prompt isolation + turn trimming
- [x] Prompt-injection detector (`safety.py`)
- [x] Tkinter GUI: transcript, input, Send/New, status bar, threaded calls
- [x] `app.py` entry point: GUI / `--smoke` / `--screenshot`
- [x] 44 tests passing, 88% coverage (network mocked, GUI exercised)
- [x] Experiments: injection P/R/F1, context trimming, latency (+ CSV/PNG)
- [x] Real proof-of-run screenshot via Win32 PrintWindow
- [x] PRD / PLAN / TODO / ARCHITECTURE
- [x] Prompt log + LESSONS_LEARNED
- [x] Report + rubric-mapped README
- [x] Submission PDF

## Future (out of scope, noted for extensibility)
- [ ] Persist conversations to disk (JSON) + reload
- [ ] Model picker dropdown populated from `/v1/models`
- [ ] Live token streaming into the transcript widget
- [ ] Settings dialog for base URL / key / temperature
