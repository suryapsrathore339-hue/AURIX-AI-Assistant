# Day 18 Phase 2 — Privacy-aware voice routing

On v0.15.0, ordinary typed personalized replies were represented as MemoryResponse and bypassed TTS. The live diagnostic confirmed all standard replies and repeated offline TTS tests were audible.

LocalSpeechResponse is a separate string type, assigned only by trusted application code to successful supported social templates. The existing main and conversation routes treat it as a normal response. ResponseController forces sensitive=True; TTSManager checks the marker again before stripping the text, guaranteeing the existing offline branch is selected even when online mode is enabled or the caller passes sensitive=False. MemoryResponse remains text-only and is also blocked by direct TTSManager calls. Callers must preserve marker identity; converting a marked result to an unmarked string before dispatch loses provenance. The rule is not a general content or OS privacy boundary.

No backend changes, new dependencies, version bump, network permission or changes to voice-input authorization. TTS disabled is respected; local failure leaves text and never falls back online. Profile-derived social greetings may be audible to people nearby; users can disable TTS. Detailed profile and memory data are always rendered text-only through existing paths. Speech pronunciation depends on installed offline voices.

Existing tests/benchmark were updated where the intentional social response type changed. The code does not broaden conversational phrase recognition yet.

Run:
- python -m pytest tests/test_personalization_voice.py tests/test_personalization_handler.py tests/test_personalization_hardening.py tests/test_response_controller.py tests/test_tts_manager.py -q
- python -m scripts.benchmark_personalization_voice
- python -m pytest tests/ -q --basetemp=<unique-temp-path>

22 new standalone tests and two updated suites (43 tests) passed locally using actual routing source with fake backends and local dependency stubs. Two new main-entry integration tests require the full repository. Actual audio must be verified on Windows.
