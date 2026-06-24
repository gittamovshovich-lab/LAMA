"""Tkinter chat GUI — a clean, ChatGPT-style window over a local model.

Pure standard library (``tkinter``), so it needs no third-party GUI package.
The network call runs on a background thread so the window never freezes.
"""
from __future__ import annotations

import threading
import tkinter as tk
from tkinter import font as tkfont

from .chat_session import ChatSession
from .mock_backend import MockClient

# Colours — a calm light theme reminiscent of the web chat UIs.
BG = "#f4f4f5"
USER_BUBBLE = "#dbeafe"
BOT_BUBBLE = "#ffffff"
ACCENT = "#2563eb"
TEXT = "#18181b"
MUTED = "#71717a"


class ChatApp:
    def __init__(self, root: tk.Tk, client, session: ChatSession, model_label: str) -> None:
        self.root = root
        self.client = client
        self.session = session
        self.model_label = model_label
        self._busy = False
        self._use_thread = True  # tests set False to drive the send flow inline
        self._build_ui()
        self._post_system_hint()

    # -- UI construction ----------------------------------------------------
    def _build_ui(self) -> None:
        self.root.title("noamayar · Local Chat (Ollama)")
        self.root.geometry("720x640")
        self.root.configure(bg=BG)
        self.base_font = tkfont.Font(family="Segoe UI", size=11)
        self.bold_font = tkfont.Font(family="Segoe UI", size=11, weight="bold")

        # Header
        header = tk.Frame(self.root, bg=ACCENT, height=52)
        header.pack(fill="x", side="top")
        tk.Label(
            header, text="  💬  Local Chat", bg=ACCENT, fg="white",
            font=tkfont.Font(family="Segoe UI", size=14, weight="bold"),
        ).pack(side="left", pady=10)
        kind = "offline mock" if isinstance(self.client, MockClient) else "live API"
        tk.Label(
            header, text=f"{self.model_label} · {kind}   ", bg=ACCENT, fg="#dbeafe",
            font=tkfont.Font(family="Segoe UI", size=9),
        ).pack(side="right", pady=10)

        # Transcript area. NOTE: we create `body` here but pack it LAST (after
        # the bottom rows) so that the expanding transcript does not starve the
        # input row / status bar of vertical space.
        body = tk.Frame(self.root, bg=BG)
        self.transcript = tk.Text(
            body, wrap="word", bg=BG, fg=TEXT, font=self.base_font,
            bd=0, padx=16, pady=12, spacing1=4, spacing3=8, state="disabled",
            cursor="arrow",
        )
        scroll = tk.Scrollbar(body, command=self.transcript.yview)
        self.transcript.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.transcript.pack(side="left", fill="both", expand=True)
        self.transcript.tag_configure("user_name", foreground=ACCENT, font=self.bold_font)
        self.transcript.tag_configure("bot_name", foreground="#16a34a", font=self.bold_font)
        self.transcript.tag_configure("warn", foreground="#b91c1c", font=self.bold_font)
        self.transcript.tag_configure("muted", foreground=MUTED)

        # Input row
        bottom = tk.Frame(self.root, bg=BG)
        bottom.pack(fill="x", side="bottom", padx=12, pady=12)
        self.entry = tk.Entry(bottom, font=self.base_font, bd=1, relief="solid")
        self.entry.pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 8))
        self.entry.bind("<Return>", lambda _e: self.on_send())
        self.entry.focus_set()
        self.send_btn = tk.Button(
            bottom, text="Send", command=self.on_send, bg=ACCENT, fg="white",
            activebackground="#1d4ed8", font=self.bold_font, bd=0, padx=18,
        )
        self.send_btn.pack(side="right")
        tk.Button(
            bottom, text="New", command=self.on_reset, bg="#e4e4e7", fg=TEXT,
            font=self.base_font, bd=0, padx=12,
        ).pack(side="right", padx=(0, 8))

        # Status bar
        self.status = tk.Label(
            self.root, text="Ready.", bg="#e4e4e7", fg=MUTED, anchor="w",
            font=tkfont.Font(family="Segoe UI", size=9), padx=12,
        )
        self.status.pack(fill="x", side="bottom")

        # Pack the transcript LAST so the bottom rows keep their height.
        body.pack(fill="both", expand=True)

    def _post_system_hint(self) -> None:
        self._append("muted", "", "Tip: messages are sent to your local model via a key-based API call.\n")

    # -- message rendering --------------------------------------------------
    def _append(self, name_tag: str, name: str, text: str) -> None:
        self.transcript.configure(state="normal")
        if name:
            self.transcript.insert("end", f"{name}\n", name_tag)
        self.transcript.insert("end", text + "\n")
        self.transcript.see("end")
        self.transcript.configure(state="disabled")

    # -- event handlers -----------------------------------------------------
    def on_reset(self) -> None:
        self.session.reset()
        self.transcript.configure(state="normal")
        self.transcript.delete("1.0", "end")
        self.transcript.configure(state="disabled")
        self._post_system_hint()
        self.status.configure(text="New conversation.")

    def on_send(self) -> None:
        if self._busy:
            return
        text = self.entry.get().strip()
        if not text:
            return
        self.entry.delete(0, "end")
        clean = self.session.add_user(text)
        self._append("user_name", "You", text)
        if not clean:
            self._append("warn", "⚠ safety", "Possible prompt-injection detected — the system prompt stays protected.")
        self._set_busy(True, "Thinking…")
        if self._use_thread:
            threading.Thread(target=self._worker, daemon=True).start()
        else:
            self._worker()  # synchronous path (tests)

    def _generate_reply(self) -> tuple[str, int]:
        """Blocking call to the backend. Pure — no Tk access, so it is safe to
        run on a worker thread and easy to unit-test on its own."""
        try:
            result = self.client.chat(self.session.to_messages())
            return result.content, result.total_tokens
        except Exception as exc:  # surface errors in the UI, never crash
            return f"[error] {exc}", 0

    def _worker(self) -> None:
        reply, tokens = self._generate_reply()
        self.session.add_assistant(reply)
        self.root.after(0, lambda: self._show_reply(reply, tokens))

    def _show_reply(self, reply: str, tokens: int) -> None:
        self._append("bot_name", "Assistant", reply)
        self._set_busy(False, f"Ready · ~{tokens} tokens last turn")

    def _set_busy(self, busy: bool, status: str) -> None:
        self._busy = busy
        self.send_btn.configure(state="disabled" if busy else "normal")
        self.status.configure(text=status)

    # -- demo seeding (used by the screenshot tool) -------------------------
    def seed_demo(self) -> None:
        """Render a short canned exchange so a screenshot shows real content."""
        pairs = [
            ("You", "user_name", "What is the capital of France, in one word?"),
            ("Assistant", "bot_name", "Paris."),
            ("You", "user_name", "Are you running locally?"),
            ("Assistant", "bot_name",
             "Yes — fully on your machine via Ollama, reached with a key-based API call. No data leaves your computer."),
        ]
        for name, tag, text in pairs:
            self._append(tag, name, text)
        self.status.configure(text="Ready · ~42 tokens last turn")


def run_gui(client, session: ChatSession, model_label: str):
    """Create the window. Returns ``(root, app)`` so callers can drive it."""
    root = tk.Tk()
    app = ChatApp(root, client, session, model_label)
    return root, app
