# AURIX Day 16 Phase 3 — indexed memory retrieval
Install over the Day 16 Phase 2 package. The existing MemoryStore public CRUD API
is preserved. The new schema uses a stable INTEGER PRIMARY KEY for FTS5 rowids,
a unique B-tree index on keys, and an external-content FTS5 index synchronized
explicitly inside each write transaction. Version 1 databases migrate in a
single transaction. Back up any actual memory database (while closed) before
first opening it with the new version; Phase 2 cannot open version 2 databases.

## New API
    store.search_prefix("language.", kind="fact", limit=10)
    store.search("python programming", limit=10)
    store.keyword_search_available

Keyword search tokenizes input to bounded literal AND terms, ranks by SQLite
BM25 (key weight 3, value weight 1), and breaks ties by key. It is not fuzzy
or semantic/vector search. Prefix uses a bounded B-tree key range. Limit
must be an integer from 1 to 100; keyword input maximum 200 characters and
eight terms. The query has an SQLite VM-work budget, not a wall-clock guarantee.
If FTS5 is unavailable on a fresh database, exact and prefix lookup still work;
keyword search raises a controlled error. The next initialization with FTS5
available builds the index. If an existing FTS5 database cannot be opened,
operations fail rather than knowingly leave a stale index.

Data remains plaintext. Secret filtering is heuristic and secure-delete
settings do not guarantee forensic erasure. No assistant command or automatic
memory capture is enabled. Revision guards still do not distinguish a deleted
and subsequently recreated record. Do not use memories to authorize operations.

## Verify
    python -m pytest tests/test_memory_search.py tests/test_memory_store.py tests/test_memory_validation.py -q
    python -m scripts.benchmark_memory_search

Benchmark uses a temporary database with 100,000 synthetic rows. It loads
fixtures in one transaction (not representative of individual durable writes).
Selective substring scan and FTS5 are compared only on a fixture where both
return equivalent results; they are not equivalent for arbitrary text. A broad
query may exceed the 50 ms goal because ranking many matches is expensive.
