# AURIX Day 16 Phase 2 — SQLite memory engine

Standalone additive package for the v0.13.0 baseline. No existing modules,
configuration, dependencies or command routing are modified. Requires Python
3.12 and the standard-library SQLite module.

## API
Construct MemoryStore with a trusted local database filename in an existing
directory. Construction initializes a database if it does not yet exist.
No database is opened merely by importing the package.

    from aurix.memory import MemoryStore
    store = MemoryStore(path)
    row = store.create("language", "Python", "preference")
    assert store.get("language") == row
    row = store.update("language", "C++", expected_revision=row.revision)
    assert store.list_records(kind="preference") == (row,)
    store.delete("language", expected_revision=row.revision)

Keys are case-insensitive ASCII identifiers (80 characters maximum).
Values preserve case and Unicode (1000 characters maximum); controls and
obvious sensitive patterns are rejected. Record types: fact, preference.
Duplicate creation and revision conflicts are rejected, and update/delete
require a revision. Revision numbers detect edits to an existing record;
deletion followed by recreation resets the revision, so future confirmation
flows must account for record replacement. Deletion removes an active
record, not necessarily all copies on disk or in backups.

SQLite data are not encrypted. Secure-delete is enabled on store connections,
but cannot guarantee forensic erasure. Secret detection is heuristic and
cannot be used as a credential vault. Store only data explicitly approved by
the user; later integration must manage consent, trusted database paths,
confirmation, and command authorization. No memory contents are executed.
This phase does not enable conversation recording or FTS5 search.

## Test and benchmark

    python -m pytest tests/test_memory_validation.py tests/test_memory_store.py -q
    python -m scripts.benchmark_memory_store

The benchmark creates and removes a temporary synthetic database in the
current user's home directory. The tests also work with standard unittest:

    python -m unittest discover -s tests -p "test_memory_*.py" -v
