# Phase 3 — Conversational workspace

Requires v0.19.0 and Phase 2. Replaces desktop app/window/theme/pages only; adds
chat_model.py, chat.py, tests. No backend changes or new dependency. No history
writing, network, microphone or calls to Ollama. Only --preview enables local
echo; messages are labelled PREVIEW ECHO, never generated AURIX replies.
Without --preview, sending is disabled until the next phase connects the backend.

The native composer supports Enter/Ctrl+Enter to send, Shift+Enter for multiline,
Tab for focus navigation. Plain text rendering preserves Unicode and does not
interpret generated or user HTML. Bounded display (80 messages, 100,000 chars,
4096 input, 16000 output plus truncation marker), monotonic request IDs and a
single active request. Reject stale completions; clear transcript only, not
backend memory. Preview cancellation/interruption is not advertised. Themes
re-render displayed messages. The backend integration can use ChatPage's
request_submitted signal, complete/fail methods and set_mode("connected").
Only the GUI thread may manipulate these widgets.

Run:
  python -m pytest tests/test_desktop_chat_model.py tests/test_desktop_chat.py tests/test_desktop_foundation.py -q
  python -m aurix.desktop --preview
  python -m aurix.desktop --smoke
  python -m pytest tests/ -q --basetemp=<fresh temp path>
  python -m pip check

Local model tests run in standard library unittest. Windows Qt widget tests
and actual layout/pacing require target machine validation.
