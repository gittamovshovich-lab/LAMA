# Lessons learned — v1 (Tkinter)

1. **Injection regex spacing.** `r"ignore (all|the )?(previous)..."` failed on
   "IGNORE ALL PREVIOUS INSTRUCTIONS" because the literal trailing space in the
   alternation didn't line up. Fixed by tokenising with `\s+`/`\s*`. Caught by a
   case-insensitive test — a good reminder that detectors need adversarial tests.

2. **Tk packing order is layout-critical.** Packing the expanding `Text` before
   the bottom rows gave the input bar zero height (invisible in the real app,
   not just the screenshot). Pack fixed-height bottom rows first, expanding body
   last.

3. **Screenshots: PrintWindow, not ImageGrab.** `ImageGrab.grab(bbox)` captured
   whatever was in front of the window (it grabbed an unrelated presentation).
   Win32 `PrintWindow` renders the window's *own* pixels — reliable and private.
   Off-screen windows don't get expose events, so the window must be briefly
   on-screen to paint its `Text` content before capture.

4. **Threads + Tk.** Calling Tk from a worker thread raises "main thread is not
   in main loop". We split the blocking call (`_generate_reply`, pure) from the
   Tk marshalling (`root.after`) and made threading toggleable so tests drive it
   synchronously without warnings.

5. **Python 3.14 wheels.** Chose stdlib `tkinter` precisely because compiled GUI
   wheels (PyQt/PySide) may not exist yet for 3.14 — the same trap that blocked
   `crewai` in our ex05.
