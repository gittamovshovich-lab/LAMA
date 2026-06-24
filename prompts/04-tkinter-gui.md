# 04 — Tkinter GUI

**Intent:** a clean, ChatGPT-style window that never freezes.

> Build `gui_tk.ChatApp`: a header bar (title + model + live/mock badge), a
> scrollable transcript with coloured "You"/"Assistant" name tags, an input
> Entry bound to Return, Send and New buttons, and a status bar showing token
> count. Run the model call on a background thread and marshal the reply back via
> `root.after()` so the UI stays responsive. Surface a visible ⚠ warning when the
> injection guard fires. Expose `run_gui()` returning `(root, app)` and a
> `seed_demo()` helper for screenshots.

**Lesson:** packing the expanding transcript *before* the bottom rows starved the
input bar of height (it rendered invisible). Re-ordered packing so the status bar
and input row reserve space and the transcript expands into the middle.
