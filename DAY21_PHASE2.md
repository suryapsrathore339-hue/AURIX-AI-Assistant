# Day 21 Phase 2 — Conversational affect signal baseline

Baseline: AURIX v0.18.0, commit ca389b3. This package adds new files only.
No dependency, configuration, CLI, tool permission or existing response pipeline
changes. Integration is the next phase. Python 3.12 and standard library only.

## Contract
`aurix.affect.infer_affect(text)` returns a frozen AffectResult:
- emotion: one of the ten proposed categories. Neutral means no matching signal,
  not an assertion that the user is emotionally neutral.
- evidence: explicit (self-report phrase matched), situational (possible cue),
  ambiguous (abstain/conflicting cues), or none (no match).
- cues: fixed rule IDs; no user text is returned in these IDs.
- possible_sarcasm: tentative signal, not a factual conclusion.
- uncertain: true for situational, ambiguous and absent evidence.

The classifier is deterministic, bounded to 4096 characters and 512 tokens,
stateless, and local. Text normalization preserves Devanagari combining marks.
There is no telemetry, persistent emotion profile, diagnosis, identity inference,
LLM call or action execution. Tool authorization must remain independent.
Quoted, reported and hypothetical statements are conservatively handled in the
covered patterns; general context and sarcasm are not solved. The engine cannot
reliably recognize distress or crisis and must never be used to rule it out.
Do not treat evidence labels as calibrated probabilities or emotion as confirmed
unless the user explicitly confirms it. Phase 3 will use guidance for response
tone only, with a safe fallback if no evidence exists.

## Verification (Windows project root)
- python -m pytest tests/test_affect_signals.py -q
- python -m scripts.benchmark_affect_signals
- python -m unittest discover -s tests -p "test_affect_signals.py" -v
- Full test suite with a fresh basetemp and python -m pip check.

## Dataset provenance and limitations
The 58 records in datasets/aurix_affect/phase2_seed.jsonl are AI-assisted
synthetic regression examples created for this project, not collected user
conversations, human labels, trained examples or an independent test set.
No third-party corpus or model weights are packaged. License decisions belong to
the repository owner; do not claim human-only authorship or research novelty.
Agreement only verifies the chosen rules; it does not estimate real accuracy.

Next: Surya authors or reviews fresh held-out cases in all three languages,
including negatives, paraphrases, sarcasm, code-switching, hypotheticals, mixed
signals and alternate spellings. Keep these separate from the rule-development
cases. Record reviewer, provenance, expected signal, allowed response strategies,
and whether the system should abstain. Use synthetic or explicitly consented,
de-identified data only; exclude personal distress logs from publication by
default. Record per-language precision, recall, coverage, abstention and false
positive counts, and blind-rate naturalness and appropriateness before claims.

## Suggested acceptance criteria
All regression fixtures pass; no regressions to existing security/CLI tests.
Warm median under 1 ms on the target laptop (measure, do not assume); report
P95 and maximum separately. No new model downloads. No actual emotion inference
accuracy claim until independent held-out evaluation.
