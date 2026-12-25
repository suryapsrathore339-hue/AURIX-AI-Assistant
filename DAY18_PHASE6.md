# Day 18 Phase 6 – persistent WinRT synthesis experiment and hardening
Overlay on Phase 5. Includes the previously verified Python 3.12 winsound fix.
- One-shot WinRT remains the default. Explicit WinRTTTS(persistent=True) uses
  the new fixed PowerShell worker, so performance/voice equivalence can be
  validated before changing production.
- The worker reuses WinRT synthesizer initialization. Requests serialized using
  a lock, JSON lines on stdin/stdout, bounded response and timeouts. Startup,
  writes and response waits are measured as part of synthesis (OS process
  creation itself cannot be interrupted by the Python I/O timeout).
- Invalid/crashed/timed-out workers are stopped; subsequent calls can start a
  fresh worker. Only pre-playback failures use the SAPI fallback.
- Closing an idle worker sends EOF; unresponsive workers are killed and reaped.
  No conversation history, disk audio, user text in arguments, or network.
- Worker script is separate, preserving the verified one-shot helper.
- Local tests include real Python child-process protocol, fake speech and
  Python 3.12 playback flag regression. Actual WinRT Windows process and
  playback still need user verification.

Run:
  python -m pytest tests/test_tts_winrt_worker.py tests/test_tts_winrt.py tests/test_tts_language_intelligence.py tests/test_tts_manager.py tests/test_tts_offline.py tests/test_personalization_voice.py tests/test_social_conversation.py -q
  python -m scripts.benchmark_winrt_comparison

Adopt worker only after native performance/voice match/cleanup verification.
