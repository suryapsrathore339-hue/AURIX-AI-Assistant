# Day 22 Phase 2 — Native desktop shell

Baseline v0.19.0 (3009bd6). Adds files only. Optional Windows frontend with
PySide6 Essentials 6.12.1 (verified installed on the user's Windows laptop).
No changes to CLI, backend, system permissions, memory, microphone, TTS, Ollama
or configuration. The conversation page deliberately does not simulate replies
or expose inert send/mic buttons. System page shows actual environment metadata
only; settings theme selector changes the current-session palette. Native window
chrome, keyboard navigation (Ctrl+1/2/3), scrollable pages and close lifecycle.

Start from project root in the activated venv:
  python -m aurix.desktop
  python -m aurix.desktop --smoke
  python -m pytest tests/test_desktop_foundation.py -q

Smoke prints startup + navigation/theme-check time, not inference time.
The optional dependency is recorded in requirements-desktop.txt, keeping
headless installs compatible. Windows UI is not tested in the packaging
environment (PySide6 unavailable there); verify actual layout and scaling on
the target laptop. Qt-dependent tests skip on hosts without the optional
dependency; the target laptop must pass them, not skip them. No screenshots
are simulated. This is not yet an executable or complete assistant.
