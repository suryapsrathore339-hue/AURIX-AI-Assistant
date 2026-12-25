# Day 16 Phase 4 — explicit local memory controller

Install over Phase 2 and Phase 3. No changes to main.py, configuration,
command routing or automation. No additional dependency.

MemoryController(path, enabled=False, confirm=None) is disabled by default
and opens no database before its first valid enabled typed operation.
The application must supply trusted path/configuration and actual input
provenance. A callback returning literal True within 60 seconds confirms
one write; false/truthy non-bool, unavailable confirmation, exceptions,
or expiry do not authorize a mutation. Confirmation is synchronous and
does not impose a 60-second timeout on an input callback itself. It rejects
late replies when the callback returns.

Operations via execute(operation, typed=True):
- status
- remember(key=..., value=..., kind="fact" or "preference")
- recall(key=...)
- update(key=..., value=..., kind=optional)
- forget(key=...)
- search(query=..., kind=optional, limit=1..20)
- prefix(query=..., kind=optional, limit=1..20)
- list(kind=optional, limit=1..20)

All memory commands reject spoken or non-explicit typed provenance.
Remember/update/forget require confirmation. Updates and deletes pass
both expected revision and generation into a transaction. A UUID-like
generation distinguishes a new record at the same key even if revision
and contents match. Direct legacy MemoryStore calls still accept revision
only for compatibility; they are not authorization APIs.
The public controller result is a frozen MemoryResult containing status,
a tuple of MemoryRecord objects, and a sanitized reason. Deletion returns
no previous contents.

Schema v3 upgrades v1/v2 databases in a transaction, preserving old
records and rebuilding the FTS5 index. Back up a real database while
closed before upgrading. Earlier versions cannot open schema v3.

No encryption, authentication boundary against software running as the
same user, or guaranteed forensic deletion. Sensitive-data checking is
heuristic. Do not store passwords, financial identifiers, credentials,
or other sensitive data. User-controlled values are never evaluated or
authorized as commands. Future integration must not send memory results
through intent routing or unapproved TTS/logging.

## Verification
    python -m pytest tests/test_memory_controller.py tests/test_memory_store.py tests/test_memory_validation.py tests/test_memory_search.py -q
    python -m scripts.test_memory_demo
