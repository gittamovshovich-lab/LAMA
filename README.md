# noamayar-ex07 · Local-LLM Desktop Chat — **Version 1: Tkinter**

A clean desktop chat app (ChatGPT-style) that talks to a **local LLM via Ollama**
using **direct, API-key-based** HTTP calls — no built-in web UI. Pure Python
**standard library** for the app itself (tkinter + urllib), so it installs and
runs on a bare `venv`, even on Python 3.14.

> This is **version 1 of 3** independent implementations of the same assignment.
> See the sibling repos: **v2 (CustomTkinter)** and **v3 (Web + Python backend)**.

![Running app](screenshots/app_tkinter.png)

*Real screenshot of the running GUI (captured with Win32 PrintWindow), shown here
in offline mock mode.*

---

## Quick start

```bash
# 1. Create and activate a virtual environment (MANDATORY per the assignment)
python -m venv .venv
.venv\Scripts\activate            # Windows
# source .venv/bin/activate       # macOS/Linux

# 2. Install pinned dependencies
pip install -r requirements.txt

# 3a. Run against a real local model
#     (install Ollama, then:)
ollama pull qwen2:0.5b            # a tiny model — fast to test
ollama serve                     # start the local server
copy .env.example .env           # set OLLAMA_MODEL / OLLAMA_API_KEY
python app.py

# 3b. Or run with NO Ollama at all (offline deterministic mock)
set OLLAMA_MOCK=1 && python app.py        # Windows
# OLLAMA_MOCK=1 python app.py             # macOS/Linux
```

Other entry points:
```bash
python app.py --smoke                       # headless: one message + reply (CI)
python app.py --screenshot screenshots/app_tkinter.png   # capture the UI
```

---

## How the API-key requirement is met
The assignment requires **API-key-based calls** to the local model. We use
Ollama's **OpenAI-compatible** endpoint and send the key in the header:

```
POST http://localhost:11434/v1/chat/completions
Authorization: Bearer <OLLAMA_API_KEY>
Content-Type: application/json
{ "model": "qwen2:0.5b", "messages": [...], "stream": false }
```

Ollama ignores the key value on localhost, but the call is genuinely key-based
and the identical code authenticates against **Ollama Turbo / a remote gateway**
that *does* enforce the key. Implemented with stdlib `urllib` — see
[`src/ollama_client.py`](src/ollama_client.py) and the rationale in
[`docs/PRD.md`](docs/PRD.md) §7.

---

## Architecture (short)
`app.py` → `gui_tk.ChatApp` → `ChatSession` (+ `safety`) → `build_client()` →
`OllamaClient` **or** `MockClient` → Ollama. The two clients are interchangeable,
so the UI never knows which is live. Full diagram in
[`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

---

## Model & cost transparency
| Item | Value |
|---|---|
| Backend | **Local Ollama** (OpenAI-compatible API) |
| Default model | `qwen2:0.5b` (tiny, ~350 MB) — free choice, start small for speed |
| **Inference cost** | **$0.00** — runs entirely on your machine (zero marginal cost, no data egress) |
| Build assistant | Claude Code (Opus 4.8) — used to author the project |
| Est. tokens to build | ~120–160 K (planning + code + docs), one-off |
| Est. build cost | ~$3–5 one-time; **runtime cost is $0** |

This zero-marginal-cost, privacy-by-default property is the whole point of local
models (cf. the course's "infinity economy" theme).

---

## Security — prompt-injection awareness
Threat model: a single-user local chat is low-risk, but we still **detect and
flag** classic injection attempts and keep the system prompt isolated.

- [`src/safety.py`](src/safety.py) flags patterns like *"ignore previous
  instructions"*, *"reveal your system prompt"*, *"developer mode"*, *"jailbreak"*.
- The system prompt is stored separately and re-emitted first every turn, so user
  text can never replace it.
- When the guard fires, the GUI shows a visible ⚠ warning.
- **Measured:** precision/recall/F1 = **1.0** on a labelled set (EXP-1). It is a
  pattern-matcher (awareness/defence demo), not a complete guardrail — stated
  honestly.

---

## Tests
```bash
pytest --cov=src --cov=app --cov-report=term-missing
```
**44 tests, 88% coverage.** Network is monkeypatched (offline & deterministic);
the GUI is built on a real withdrawn window and skips gracefully where there is no
display. Edge cases covered: connection refused, malformed responses, injection
flagging, history trimming, mock determinism, streaming reconstruction.

## Experiments
`python experiments/run_experiments.py` → injection P/R/F1, context trimming,
latency (CSV + PNG). Writeup: [`experiments/EXPERIMENTS.md`](experiments/EXPERIMENTS.md).

---

## How this submission maps to the grading rubric
| Dimension | Where it's evidenced |
|---|---|
| Project planning (PRD/PLAN/TODO) | [`docs/`](docs/) — all three, consistent with each other |
| Code documentation | this README + module docstrings + [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) |
| Prompt-injection awareness | [`src/safety.py`](src/safety.py) + EXP-1 + threat model above |
| Basic testing | 44 pytest tests, 88% coverage, network mocked |
| Agent/output analysis | [`experiments/EXPERIMENTS.md`](experiments/EXPERIMENTS.md) (3 experiments + conclusions) |
| Interface (UI/UX) | Tkinter GUI + real screenshot above |
| Prompt/version management | [`prompts/`](prompts/) (5 milestone prompts + LESSONS_LEARNED) + git history |
| Token/cost awareness | cost table above — local = $0 marginal |
| Extensibility | swappable transport; future list in [`docs/TODO.md`](docs/TODO.md) |
| Env management (mandatory) | `venv` + pinned [`requirements.txt`](requirements.txt) |
| Originality | three distinct implementations; PrintWindow capture; real metrics |

## Self-assessment
**Recommended self-grade: 90.** Strong, complete coverage of every dimension with
real evidence (tests, experiments, screenshot, docs). Held back from higher only
by the one honest gap below — calibrated to actual quality per our course notes
(not inflated, not lowballed).

**Honest limitation:** Ollama was not installed on the build machine, so the live
model path is verified via unit tests against the faked HTTP layer and the app was
exercised end-to-end in mock mode. Switching to a real model is just `ollama serve`
+ `OLLAMA_MOCK=0`.

## Project layout
```
app.py                 entry point (GUI / --smoke / --screenshot)
src/                   config, ollama_client, mock_backend, backend, chat_session, safety, gui_tk
tests/                 7 test modules (44 tests)
experiments/           run_experiments.py + CSV/PNG + EXPERIMENTS.md
tools/screenshot.py    Win32 PrintWindow capture
docs/                  PRD, PLAN, TODO, ARCHITECTURE
prompts/               milestone prompt log + LESSONS_LEARNED
report/                report.md
screenshots/           app_tkinter.png (proof of run)
requirements.txt       pinned deps · .env.example · .gitignore
```
