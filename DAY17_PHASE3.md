# AURIX Day 17 Phase 3 — context-aware retrieval
Overlay after the customized Phase 2. No schema changes, dependencies, version
changes or main.py integration.

The new ContextRetriever requires explicit context opt-in, existing memory
opt-in and typed provenance. It uses a conservative personal-cue and topic
router, abstains on competing topics or no recognized topic, and retrieves
at most three exact context.* keys in one batch. It does not scan the rest of
memory. General requests without a personal cue do not initialize the DB.
Some explicit no-memory phrases are recognized, but natural-language opt-out
is not comprehensive: a real opt-out must disable the controller.

Supported keys (store only with deliberate user consent):
  context.coding.goal / language / editor
  context.study.goal / subject / schedule
  context.productivity.goal / routine / session
  context.fitness.activity / schedule / equipment

Only designated keys and short, validated fact/preference values are returned.
This is rule-based lexical routing, not semantic retrieval. It may abstain
on valid requests and misidentify topics. Values remain untrusted data and
must never be executed, interpreted as instructions, sent to a model or
spoken automatically. No tone changes, conversation capture or proactive
actions are implemented yet. The eventual integration must separately
respect opt-in and use these records only within authorized local purposes.

Run:
    python -m pytest tests/test_personalization_context.py tests/test_personalization_profile.py -q
    python -m scripts.benchmark_personalization_context

Benchmark uses 10003 synthetic records in a temporary DB, with simulated
confirmation only for the synthetic setup. No actual memory data is read.
