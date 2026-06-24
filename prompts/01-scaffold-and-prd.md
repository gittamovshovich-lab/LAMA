# 01 — Scaffold & PRD

**Intent:** establish the project before any code.

> Build a desktop chat GUI (Tkinter) that talks to a local Ollama model via
> direct, **API-key-based** calls — no built-in web UI. Mandatory: a Python
> `venv` and a pinned `requirements.txt`. Start by writing a PRD that nails the
> functional + non-functional requirements, then a PLAN and a TODO. Keep runtime
> dependencies to the standard library so it installs on a clean Python 3.14
> venv. Plan for an offline mock so the app runs without Ollama installed.

**Decisions captured:** target Ollama's OpenAI-compatible `/v1/chat/completions`
(it accepts `Authorization: Bearer`) to satisfy the key-based requirement; tiny
default model `qwen2:0.5b`; mock-mode-by-default for testability.
