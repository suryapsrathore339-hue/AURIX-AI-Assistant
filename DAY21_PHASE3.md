# Day 21 Phase 3 — Affect-aware advisory reasoning

Requires v0.18.0 (ca389b3), Day 21 Phase 2. New affect/advisory module and
two narrowly modified generative files (conversation.py and prompt.py, based
on Day 20 Phase 3); no config, dependency, system-control or provider changes.
If those two files were independently edited, review the diff before extraction.

Advisory routing remains opt-in through AURIX_GENERATIVE_ENABLED and typed-only
through Aurix. Existing blocked actions, private/current data, compound requests
and reason constraints remain in place. Explicit /ask still bypasses regular
ML routing but not advisory bounds. No additional model call is made. Native
commands, /diagnose, protected memory and speech controls have their existing
priority and security policy. No provider tools were added.

A fixed, short hint is added to the existing system prompt only when a signal is
present. Mixed signals lead to abstention. Neutral/no-cue inputs get no affect
hint. General supportive communication policy applies regardless of cue.
Current user text remains the user message; no arbitrary text is interpolated
into system guidance. Relevant prior turns use existing opt-in working memory;
previous emotional labels are never stored or carried forward as facts. If
context is enabled, ordinary user and assistant text may reside temporarily in
existing working memory; /chat clear clears it. No new persistent emotion data.
The LLM is not an emotion detector, therapist or crisis service. Prompt guidance
does not guarantee compliant or linguistically natural model outputs.

Run:
- python -m pytest tests/test_affect_signals.py tests/test_affect_advisory.py tests/test_generative_provider.py tests/test_generative_hardening.py tests/test_generative_context_integration.py tests/test_generative_relevance.py -q
- python -m scripts.benchmark_affect_advisory
- python -m scripts.demo_affect_advisory
- python -m scripts.demo_affect_advisory --live
- Full pytest suite with fresh basetemp and pip check.

The demo reads Unicode from a UTF-8 Python source rather than piping a PowerShell
here-string into python -. Its escaped codepoints are printed for Hindi cases.
If a terminal still displays question marks, verify the escaped codepoints and
capture output to a UTF-8 file. Live demo uses only synthetic data, localhost
Ollama, and an explicitly temporary two-turn conversation which is cleared.
Use /ask in main.py with AURIX_GENERATIVE_ENABLED=true,
AURIX_GENERATIVE_CONTEXT_ENABLED=true (and optional personalization); do not
enable voice/network routing via this change. Exact native router behavior and
actual LLM response quality must be verified on Windows.

Review live answers for factual grounding, respectful address, appropriate
language, tone, useful next step, absence of unsupported assumptions and jokes
around distress. Keep these human ratings separate from automatic test counts.
