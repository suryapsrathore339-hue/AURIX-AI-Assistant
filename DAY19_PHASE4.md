# Day 19 Phase 4 — Local generative provider

This additive patch does not replace existing AURIX files. Python 3.12 standard
library only; no production routing, automatic tool execution, memory access,
or GUI integration yet. The model is selected from two local tags and the
transport addresses only loopback, directly, without proxies or redirects.
Ensure Ollama cloud features are disabled independently.

Run:
    python -m pytest tests/test_generative_provider.py -q
    python -m scripts.demo_generative

Ollama chat streams are consumed internally; no partial output is exposed in
this phase. A normal complete response is required; truncated or malformed
output is withheld. Time to first non-whitespace content is measured at the
client, distinct from complete-response latency. HTTP timeout applies to
blocking operations; an elapsed guard is checked between reads (not a hard
wall-clock cancellation guarantee).

Prompt rules are not security enforcement or proof of language/factual accuracy.
No generated text is executed. Actual system/tool authorization belongs in the
existing deterministic layer. The explicit language parameter is provisional
until integration. Automated tests use a mocked transport; Windows/live GPU
behavior requires the demo on the target machine. No model weights included.

API documentation: https://docs.ollama.com/api/chat
https://docs.ollama.com/capabilities/streaming
