# Day 20 Phase 2 — Ephemeral generative working memory

Prerequisite: v0.17.0. No dependencies added. The existing assistant's
native intent context remains separate. Enable both AURIX_GENERATIVE_ENABLED
and AURIX_GENERATIVE_CONTEXT_ENABLED for local multi-turn typed conversation.
Both default to false. /chat status and /chat clear are typed controls.

- At most six successful user/assistant pairs; 4096 bytes total including
  per-pair overhead, and up to 2048 bytes of recent whole pairs per prompt
  (lower for a smaller provider context). These are conservative UTF-8 byte
  caps, not exact model-token counts or guarantees against truncation.
- 15-minute inactivity expiry since last retained successful turn, checked
  lazily on state access. Status does not refresh expiry. No background thread.
- Serialized advisory generation, revision checks avoid restoring cleared
  state after an in-flight response. Oversized latest pairs clear stale history.
- Native, protected, denied, ambiguous, or spoken input clears advisory
  history; no system results or persistent memory values are injected.
  Input that never reaches the assistant (e.g. terminal TTS controls) is not
  part of the session. /chat status and /chat clear are explicit controls.
- Follow-up admission remains narrow and never overrides registered native
  matches or suggestions/clarifications. /ask remains available for explicit
  advisory questions.
- History is untrusted dialogue, not verified facts or instructions. No disk
  persistence, tools, automatic retrieval or network endpoint changes.
  This does not erase terminal history, server process memory, or OS caches.
- The model is instructed to ground follow-ups in context, not guaranteed to
  reason accurately. Phase 3 will evaluate selective context assembly.

Run tests/test_generative_working_memory.py and tests/test_generative_context_integration.py.
The 13 isolated new tests and 24 prior isolated tests passed locally. The
five new full-project tests and live model probe require the actual laptop.
