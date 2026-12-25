# Day 17 Phase 6: Personalization hardening

Requires Day 17 Phases 2 (custom), 3, 4 and 5. No new dependencies.

- The memory controller accepts an optional trusted expected-record snapshot for update and forget only. Profile mutations pass the verified snapshot, preventing a changed or replaced record from being presented for confirmation. Existing post-confirmation revision/generation checks remain active. No new user-facing authority or command syntax.
- Context retrieval suppresses duplicate records regardless of validity or arrival order. Common typographic apostrophes and repeated spaces are recognized in explicit memory opt-outs.
- Adaptive language uses exact supported Hindi and Hinglish social phrases. Explicit language choices take precedence. Nonstandard command whitespace is rejected rather than normalized into a meaningful operation.
- New tests cover concurrent humor cooldown, persistent preferences, security-response preservation, context boundaries and race conditions.

Performance: existing batched exact-key lookup is retained. Benchmark compares sequential and batched reads on the same synthetic records, checks equality, and measures planner and local response latency. No profile/context cache or persistent query logs are added: updates must be visible immediately. This is a verification of the existing optimization, not a newly measured speedup over Phase 5.

Limitations: local storage remains unencrypted; personalized replies remain text-only; exact social templates and lexical context matching are not general reasoning, translation or proactive execution. The typed input flags are provenance indicators, not operating-system authentication.

Validation: run tests/test_personalization_hardening.py, all existing memory/personalization tests, then the full suite. Benchmark using python -m scripts.benchmark_personalization_hardening. No version changes in this package.
