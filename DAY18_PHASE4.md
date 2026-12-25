# Day 18 Phase 4 – Natural conversational intelligence
Overlay on Phase 2/3. No new dependencies and no change to assistant/router,
persistent storage, authorization or TTS backends.
- 62 exact allowlisted social phrases, optional single terminal punctuation,
  five social intents and 45 controlled response templates.
- Existing typed-only, opt-in social branch remains before the legacy router.
  It recognizes only complete allowlisted phrases; unrelated/compound inputs
  follow the existing routing and authorization policies.
- Session-local rotation retains only bounded counters keyed by language and
  intent (15 possible keys); no user text, task history or persistent changes.
- Existing personality engine handles contextual address, tone/humor and
  correction style. Correction requests ask for reasoning before evaluation.
- All social outputs remain LocalSpeechResponse (offline-only), while profile
  and context management responses remain MemoryResponse (text-only).
- Spoken social paths are intentionally unchanged; no generic LLM reasoning,
  open-ended conversation, proactive monitoring or task follow-up added yet.

Run:
  python -m pytest tests/test_social_conversation.py tests/test_personalization_handler.py tests/test_personalization_hardening.py tests/test_personalization_voice.py tests/test_personalization_integration.py -q
  python -m scripts.benchmark_social_conversation
