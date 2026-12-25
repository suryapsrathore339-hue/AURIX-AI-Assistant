# Day 16 Phase 6 — memory hardening and ranking evaluation

Extract over the completed Phase 5 tree. No schema migration, new dependencies,
version change, automatic integrity scans, or change to search ranking.
The manual integrity API performs structural and external-content FTS checks
in a stable transaction, reports database_only when FTS is absent, and never
automatically repairs records. It is intended for trusted maintenance code,
not voice or ordinary user requests.

Typed reserved commands retain original whitespace for validation. Rendering
failures are contained by the local text-only memory handler.

Run:
    python -m pytest tests/test_memory_hardening.py tests/test_memory_integration.py -q
    python -m scripts.benchmark_memory_hardening

Run the full suite and pip check before release. All benchmark data are synthetic.
Storage remains unencrypted; secret screening is best-effort. Integrity checking
does not establish confidentiality or secure physical erasure. The benchmark
compares exact ranking alternatives without changing the production query.
