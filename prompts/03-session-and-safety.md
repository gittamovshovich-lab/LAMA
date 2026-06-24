# 03 — Conversation state + injection guard

**Intent:** hold the chat and add basic-cyber awareness.

> Add `ChatSession` storing the system prompt separately from the message
> history, re-emitting it first in `to_messages()` so user input can never
> replace it. Trim history to `max_turns`. Add `safety.detect_injection(text)`
> that flags classic prompt-injection patterns ("ignore previous instructions",
> "reveal your system prompt", "developer mode", "jailbreak", "DAN", …),
> case-insensitive. `add_user()` records flagged messages but still keeps them
> (don't silently drop user input). Cover with parametrized tests.

**Lesson:** first regex used literal spaces (`(all|the )?`) and missed
"IGNORE ALL PREVIOUS INSTRUCTIONS". Switched to `\s+`/`\s*` tokenisation — see
`LESSONS_LEARNED.md`.
