# PRD — Local-LLM Desktop Chat (noamayar-ex07, version 1: Tkinter)

## 1. Problem & goal
Build a clean desktop chat application with a graphical interface (in the
spirit of the ChatGPT / Gemini / Claude web UIs) that talks to a **locally
running LLM via Ollama**, using **direct, API-key-based HTTP calls** — not any
built-in web UI. The exercise teaches: running local models, connecting to them
independently through an API, building a GUI, and professional engineering
documentation.

## 2. Users & use case
A single desktop user who wants a private, offline-capable chat assistant whose
data never leaves their machine. They launch the app, type, and converse.

## 3. Functional requirements
| # | Requirement |
|---|---|
| FR-1 | A GUI window with a scrollable transcript, an input field, Send and New buttons, and a status bar. |
| FR-2 | Send the conversation to the local model and display the reply. |
| FR-3 | Talk to Ollama's **OpenAI-compatible** endpoint `/v1/chat/completions` with an `Authorization: Bearer <API_KEY>` header. |
| FR-4 | Configuration (base URL, key, model, temperature) via env vars / `.env`. |
| FR-5 | Free model choice; default to a tiny model (`qwen2:0.5b`) for fast iteration. |
| FR-6 | Offline **mock mode** so the app runs and is testable without Ollama. |
| FR-7 | The UI must stay responsive during a model call (no freeze). |
| FR-8 | Detect and flag basic prompt-injection attempts; keep the system prompt isolated. |

## 4. Non-functional requirements
- **Env management (mandatory):** develop inside a Python `venv`; pin deps in `requirements.txt`.
- **Zero hard runtime deps:** the app uses only the standard library (`tkinter`, `urllib`); listed packages support tests/screenshots/experiments.
- **Privacy/cost:** everything runs locally → **zero marginal API cost**, no data egress.
- **Testability:** ≥85% line coverage; network is faked in tests.
- **Portability:** runs on a clean Windows venv with Python 3.10+.

## 5. Out of scope (v1)
Multi-conversation history persistence, file uploads, RAG, model management UI,
authentication. (Noted as future extensions in the README.)

## 6. Success criteria
App launches, holds a coherent multi-turn chat against a local model (or mock),
sends genuine key-based API calls, the test suite is green, and a screenshot
proves the running UI.

## 7. Key design decision — why the OpenAI-compatible endpoint
The assignment mandates "API-Key based calls". Ollama's **native** API
(`/api/chat`) is keyless. Its **OpenAI-compatible** API (`/v1/chat/completions`)
takes an `Authorization: Bearer` header. We target the latter so every request
is genuinely key-based; locally the key value is ignored, but the identical code
authenticates against Ollama Turbo / a remote gateway. This satisfies the
requirement *and* keeps the door open to production deployment.
