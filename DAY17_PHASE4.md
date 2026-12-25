# Day 17 Phase 4 — Adaptive personality and contextual banter
Overlay after Phase 3. No changes to the existing command router, original
personality class, memory schema, requirements, or configuration version.

The standalone engine selects mode, language, detail, honorific, humor
eligibility, suggestion style and correction style from a validated profile
and trusted Situation metadata. It does not infer severity from arbitrary
user strings. The future integration must supply accurate event metadata
and preserve sensitive responses, critical alerts and authorization prompts.
Policy values never confer permissions or trigger actions.

Permission prompts, private responses, warnings and critical responses pass
through byte-for-byte. Technical/professional responses also pass through.
Other eligible events receive a multilingual template prefix and optional
original banter. Banter uses a bounded per-language/event rotating pool and
global session cooldown (subtle 60 s, adaptive 30 s, medium 15 s); repetition
is possible after the pool cycles. The engine stores no input text. It
does not translate the base response, generate new factual claims, perform
automatic corrections, monitor the system or call an LLM. Adaptive detail
and proactive suggestions are policy hints only. Integration is next.

Run:
    python -m pytest tests/test_personalization_personality.py -q
    python -m scripts.benchmark_personalization_personality

Benchmarks use synthetic verified response text and situation metadata only.
