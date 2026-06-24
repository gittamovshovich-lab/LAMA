# 05 — Tests, experiments, screenshot

**Intent:** evidence the rubric rewards.

> Write pytest suites for config, client (network mocked), mock, session,
> safety, backend factory, the `--smoke` entry path, and the GUI (build a real
> withdrawn window; skip on `TclError`). Target ≥85% coverage. Add
> `experiments/run_experiments.py` producing CSV+PNG for: injection
> precision/recall/F1, context-window trimming, and mock latency. Finally,
> capture a **real** screenshot of the running GUI with Win32 `PrintWindow`
> (not a screen-region grab) so it shows only the app window.

**Result:** 44 tests, 88% coverage; injection P/R/F1 = 1.0/1.0/1.0;
`screenshots/app_tkinter.png` proves the running UI.
