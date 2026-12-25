# Day 21 Phase 5 — Voice pronunciation refinement

Requires v0.18.0 plus Phases 2–4. Replaces language.py (Day 18 detection fix)
and winrt.py (Day 18 Phase 6); no config, model, dependency or worker protocol
changes. Review any local edits before extraction.

Expanded Roman-Hindi dictionary and conservative homograph handling. Added
a speech-only phonetic mapping of common technical English tokens for local
Hindi WinRT voice, including Roman Hindi "samjhna" → "समझना" and
"algorithm" → "एल्गोरिदम". Native Hindi with occasional Roman technical
terms is also covered. Numeric text, unknown words, paths, code blocks,
URLs and identifiers stay untouched by the mapped-word replacements.
English-requested speech is unchanged. Display, model response and memory
content are not modified. The common lexical expansion also applies to
existing public online Hinglish normalization; the phonetic technical
layer is exclusively WinRT Hindi. No changes to local-only response markers,
online policy, fallback, volume or user-configured speed.

This is bounded lexical normalization rather than generalized transliteration.
Ambiguous spelling and out-of-vocabulary inputs can still be wrong. Local
Kalpana/Heera voice quality and pacing depend on Windows synthesis; these
changes do not make them neural or guarantee human-like naturalness. The
AURIX phonetic spelling is a proposed pronunciation, not a user-confirmed
choice. User can assess how it sounds. SAPI fallback keeps its existing
behavior; if Hindi voices are unavailable there, speech may be less natural.

Run:
python -m pytest tests/test_tts_pronunciation.py tests/test_tts_language_intelligence.py tests/test_tts_winrt.py tests/test_tts_winrt_worker.py tests/test_tts_manager.py tests/test_tts_offline.py tests/test_personalization_voice.py -q
python -m scripts.benchmark_hinglish_pronunciation
python -m scripts.benchmark_hinglish_pronunciation --listen

The copied legacy language module is a snapshot of Day 18's own
normalizer for A/B comparison only; no third-party data. The A/B script
compares identical fixed samples on the same local voice and configured rate.
Do not use the script with private input. Cold/warm timing differs by order.
Rate the intelligibility and naturalness separately; automated tests cannot
measure listening quality. Full suite and pip check follow.
