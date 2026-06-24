# 02 — Ollama client + mock

**Intent:** the transport layer, key-based, testable offline.

> Implement `OllamaClient` using only stdlib `urllib` (no `requests`/`openai`).
> POST to `{base_url}/chat/completions` with headers
> `Authorization: Bearer {api_key}` and `Content-Type: application/json`.
> Parse the OpenAI response shape; expose `chat()` returning content + token
> usage, a streaming `chat_stream()` that parses SSE `data:` lines, and a
> `ping()` health check. Raise a clear `OllamaError` on connection refusal that
> tells the user to start `ollama serve` or set `OLLAMA_MOCK=1`.
>
> Add a `MockClient` with the **same interface** returning deterministic,
> rule-based replies and fake token counts, plus a `build_client()` factory that
> returns the mock when `OLLAMA_MOCK=1` or when the live server fails `ping()`.

**Result:** transport is fully swappable; every test runs offline by
monkeypatching `urllib.request.urlopen`.
