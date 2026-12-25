# Day 20 Phase 3 — Selective working-memory relevance

Requires Phase 2. No new dependencies, configuration changes or version
replacement. Uses the existing opt-in AURIX_GENERATIVE_CONTEXT_ENABLED.

- NFKC and casefold lexical features, Unicode combining-mark handling,
  lightweight English/Hindi/Roman-Hindi stop terms.
- Question overlap weight 3; generated answer overlap weight 1; recency
  breaks ties. Independent topics with no overlap get no previous turns.
- Referential continuations prioritize the latest pair; explicit rewriting
  requests receive only the latest answer pair. Select up to three complete
  pairs within existing byte budget, restore chronological order.
- Prior generated content remains unverified; prompt discourages assumptions
  and forced follow-up questions. No automatic persistent memory retrieval,
  external tool access or modification of native routing.
- Fixed synthetic fixture: eight scenarios, expected context selection
  documented in benchmark source. All eight are development cases, not
  independent evaluations. Test accuracy is not model answer accuracy.
- Limitations: lexical selection is heuristic; ambiguous pronouns, synonyms,
  spelling variants, code switching and false overlap can misrank context.
  Byte reduction is not equal to token reduction or actual inference speedup.

Local validation: 11 new relevance tests, 37 earlier isolated tests passed.
Run the targeted and whole-repository suite on the laptop, then
python -m scripts.benchmark_context_selection --live for model evaluation.
