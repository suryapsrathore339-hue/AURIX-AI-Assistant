# Phase 4 — Humanized communication and bounded numerical grounding

Requires v0.18.0 with Day 21 Phase 2 and 3. Replaces only generative/prompt.py
and generative/conversation.py; adds refinement.py, tests and a synthetic demo.
Review any local edits to replaced files first. No dependencies or new model
calls. No change to tool authorization or configuration.

Prompt refinements target conversational phrasing, optional respectful address,
situational humor, truthful emotion boundaries, fewer unnecessary questions and
arithmetic checks. This is not a fully profile-driven style engine: the existing
language preference is read; other preferences are not passed to generation.
Humor is optional only when clearly appropriate and welcomed, not guaranteed.

The response boundary corrects only a leading direct "Sir Rathore," form
(including equivalent Hindi forms and punctuation). It does not edit quoted
text, arbitrary model errors or arbitrary names. The corrected response is the
one returned and saved in optional temporary working memory.

A constrained parser recognizes exact user-reported task counts in English and
a narrow Hinglish form, computes remaining tasks and decimal completion
percentage, and supplies a fixed arithmetic hint. Recent selected user text may
supply the same fact for a narrowly recognized reference. Invalid, hypothetical,
quoted, contradictory and unsupported forms abstain. User-reported activity is
not independently verified. The hint does not guarantee model arithmetic or
general reasoning; generated outputs still require human evaluation.

Run targeted:
python -m pytest tests/test_generative_refinement.py tests/test_affect_advisory.py tests/test_generative_hardening.py tests/test_generative_context_integration.py tests/test_generative_provider.py -q

Run synthetic:
python -m scripts.demo_conversational_refinement
python -m scripts.demo_conversational_refinement --live

Compare to Phase 3 using the exact same inputs; cold and warm latency separated.
Review every answer manually with particular attention to the 2/5 calculation,
incorrect address, language fluency, repetitive questions, invented facts and
emotion claims. Record ratings; do not claim improvements if not observed.
