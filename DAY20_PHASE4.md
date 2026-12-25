# Day 20 Phase 4 — bounded diagnostic planning

Requires Day 20 Phases 2 and 3 applied to v0.17.0. No additional dependencies or configuration changes.

The planner exposes immutable read-only metadata and a strict diagnostic scope policy. It produces proposals only; there are no executable OS tool bindings. Unknown, compound, non-typed, or out-of-scope requests are rejected. For a performance diagnostic, optional local model selection receives only fixed intent and allowed tool metadata. It must return a bounded, validated JSON plan. Malformed/unavailable model output is replaced by a trusted deterministic plan. For explicit single-purpose requests the planner uses fixed selections.

The CLI is unchanged: /diagnose commands are not yet wired to main.py. No real diagnostic execution is available in this phase. Model selection is optional and off by default. Benchmarks measure planning, not diagnosis accuracy.

Run:
- python -m pytest tests/test_executive_planner.py -q
- python -m scripts.benchmark_executive_planner
- python -m scripts.benchmark_executive_planner --live (optional; requires local Ollama model)
