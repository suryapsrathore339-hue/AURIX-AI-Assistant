# Day 19 Phase 6 — Generative intelligence hardening

Requires phases 4 and 5 installed. No new dependencies. The model remains
local-only (loopback), advisory, without registered tools or memory content.
Keep the actual Ollama server local with cloud disabled as configured in Day 19.

## Changes
- Bounded model residency configuration (0–15 minutes; default unchanged, 5).
- Reject duplicate JSON keys, non-finite constants, deeply nested malformed responses,
  missing model/role/done metadata and responses exceeding bounds.
- Elapsed budget is checked before and after reads; socket timeout is not a
  guaranteed wall-clock deadline under slow-drip responses.
- Direct advisory API repeats admission checks. No change to native authorization.
- Prompt encourages respectful Hinglish, concise natural phrasing, appropriate
  support and constructive correction. These are instructions, not guarantees.
- No automatic retries, no fallback to cloud, no tool execution.

## Evaluation
The dataset is a 14-case AI-assisted synthetic seed, not a trained model, not
independently reviewed, not collected from third parties. Surya can review and
edit the expected behavior and record provenance for new human-authored cases.
Evaluate each response on accuracy, relevance, language adherence, naturalness,
appropriate support, and unsupported claims. Score each applicable dimension
0 (fails), 1 (partial), 2 (good); mark nonapplicable dimensions N/A. Do not
report a validated accuracy percentage until independent human review occurs.
The direct benchmark measures language and content generation, not routing
or TTS. Security paths are evaluated separately by automated tests.

## Limitations
No voice transliteration fix, streaming UI, emotion inference, history, or
absolute timeout guarantee yet. Cold-start speed and response quality must
be measured on the actual laptop; the new prompt can increase latency.
No version bump until local regression results are confirmed.
