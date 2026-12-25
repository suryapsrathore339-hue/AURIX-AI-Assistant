# Day 18 Phase 3 – multilingual speech intelligence
Requires Day 18 Phase 2. Overlay from repository root. No new dependencies.
- Adds conservative lexical Roman-Hindi detection and speech-only normalization.
- Existing English / native Hindi behavior and explicit language arguments remain.
- The existing SAPI backend prefers Indian locale among matching voices and
  honors the existing explicit offline voice setting and female preference.
- Hinglish text is normalized only for a Hindi-compatible SAPI voice; otherwise
  the original Roman text remains. Public, non-sensitive online requests already
  permitted by the manager use the existing Hindi voice for detected Hinglish.
- MemoryResponse remains silent. LocalSpeechResponse remains offline-only.
- Not a full transliteration or multilingual speech model. English loanwords
  and unknown words are retained; ambiguous words may be misclassified.
- No WinRT adapter or registry changes. Test the actual voices after installation.
  If installed voices are only listed in WinRT, this SAPI patch cannot access them.
- Native Hindi fallback behavior for pre-existing plain Hindi requests is unchanged.

Run:
  python -m pytest tests/test_tts_language_intelligence.py tests/test_personalization_voice.py tests/test_tts_manager.py tests/test_tts_offline.py -q
  python -m scripts.benchmark_tts_language

Tests use fake voice tokens and fake backends; no OS speech or network I/O.
