# Day 18 Phase 5 – WinRT Indian speech
Overlay on Day 18 Phase 4. No additional dependencies/privileges or registry changes.
- Default TTSManager offline provider becomes WinRTTTS, with existing SAPI fallback.
- The helper is a fixed .ps1 file, using JSON data via stdin, plain text synthesis,
  no dynamic commands, no execution-policy bypass. A local process synthesizes
  WAV in memory; Python validates and plays it synchronously with winsound.
- Respect current configured offline voice, female preference, bounded rate and volume.
  Without explicit override, choose Indian locale among compatible voices.
- Synthesis failure can fall back locally with original text. Playback errors
  cannot trigger replay. Existing online toggle and privacy markers unchanged.
- Voice/locale metadata are returned; synthesis timing includes process startup.
- No persistent helper process yet. Benchmark actual one-shot latency first.
- Mock-tested on non-Windows. Actual native helper and playback on Windows
  are required verification; the earlier interactive WinRT diagnostic is not
  proof that this production path works.
- Windows script execution policy may prevent .ps1 loading; no bypass. If blocked,
  preserve SAPI fallback and inspect the actual policy/error with the user.
- Heera/Kalpana remain conventional TTS voices, not expressive neural synthesis.

Commands:
  python -m pytest tests/test_tts_winrt.py tests/test_tts_language_intelligence.py tests/test_tts_manager.py tests/test_tts_offline.py tests/test_personalization_voice.py tests/test_social_conversation.py -q
  python -m scripts.benchmark_winrt_speech

For real playback, call WinRTTTS.speak() or main.py. Result.backend must be
"winrt"; SAPI fallback alone is not success for this phase.
