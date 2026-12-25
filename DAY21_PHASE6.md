# Day 21 Phase 6 — Release hardening

Requires v0.18.0 with all Day 21 Phases 2–5. Replaces only generative/conversation.py,
generative/refinement.py, and tests/test_generative_refinement.py (one earlier
mock test now verifies the general advisory path instead of the newly deterministic
count report). Adds tests/test_affect_release.py and scripts/demo_affect_release.py.
Adds two pronunciation aliases (baaki/baki) to the Phase 5 language.py for the
new local response. No additional dependencies, config changes or model calls for grounded reports.

## Numerical consistency
Phase 4 had a live contradiction: "two out of three remaining items" plus
"40% completion" despite user reporting five planned and two completed.
For exact supported progress-report forms, validated counts now render directly,
with no LLM generation. Exact remaining-count follow-up uses only the immediately
preceding user report in opt-in temporary memory. No history or a non-report
previous turn yields a clarification, never a guessed count. Current user report
is not independently verified; unsupported forms use ordinary advisory handling.
English, Hindi and Hinglish rendering supported; no broad calculator or general
LLM correctness claim. Native actions, typed-only opt-in, current-data/private/
compound request exclusions and read-only diagnostic policy remain unchanged.
General advice still uses local Qwen. Direct result is a LocalSpeechResponse,
not a GeneratedResponse, and existing local TTS protection remains.

## Verification
python -m pytest tests/test_affect_release.py tests/test_generative_refinement.py tests/test_affect_signals.py tests/test_affect_advisory.py tests/test_generative_context_integration.py tests/test_generative_hardening.py tests/test_tts_pronunciation.py tests/test_tts_winrt_worker.py -q
python -m scripts.demo_affect_release
python -m scripts.demo_affect_release --live
Full pytest suite and pip check. Check actual listening quality separately.
The test suite count on Windows will be recorded after the user runs it.
Do not claim independent emotion-recognition accuracy or neural voice quality.
