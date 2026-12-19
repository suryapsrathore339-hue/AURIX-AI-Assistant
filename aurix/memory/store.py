"""Explicit, local, transactional semantic memory. No command execution."""
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
import sqlite3
import re
from uuid import uuid4

from .models import (
    MemoryRecord, MemoryConflict, MemoryNotFound, MemoryStorageError,
    MemoryValidationError,
)
from .search import keyword_expression, prefix_bounds
from .validation import (
    validate_key, validate_kind, validate_value, validate_limit,
    validate_revision,
)

SCHEMA_VERSION = 3
# Application ID distinguishes AURIX databases from unrelated SQLite files.
APPLICATION_ID = 0x41555258
_LEGACY_COLUMNS = "key, value, kind, created_at, updated_at, revision"
_COLUMNS = _LEGACY_COLUMNS + ", generation"
_SCHEMA = """
CREATE TABLE memory_records (
    id INTEGER PRIMARY KEY,
    key TEXT UNIQUE NOT NULL,
    value TEXT NOT NULL,
    kind TEXT NOT NULL CHECK (kind IN ('fact', 'preference')),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    revision INTEGER NOT NULL CHECK (revision >= 1),
    generation TEXT NOT NULL UNIQUE DEFAULT (lower(hex(randomblob(16))))
        CHECK(length(generation)=32 AND generation NOT GLOB '*[^0-9a-f]*')
)
"""

_FTS_SCHEMA = """CREATE VIRTUAL TABLE memory_fts USING fts5(
    key, value, content='memory_records', content_rowid='rowid',
    tokenize='unicode61'
)"""

def _has_fts(conn):
    return conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name='memory_fts'"
    ).fetchone() is not None

def _install_fts(conn):
    if _has_fts(conn):
        # Fail closed if the existing index cannot be opened.
        conn.execute("SELECT rowid FROM memory_fts LIMIT 0")
        return
    try:
        conn.execute(_FTS_SCHEMA)
    except sqlite3.OperationalError as exc:
        if "no such module: fts5" in str(exc).lower():
            return
        raise
    # FTS5 secure-delete is available in SQLite >=3.42. It is not
    # a guarantee of erasure from logs, backups or storage media.
    if sqlite3.sqlite_version_info >= (3, 42, 0):
        conn.execute("INSERT INTO memory_fts(memory_fts, rank) VALUES('secure-delete', 1)")
    conn.execute("INSERT INTO memory_fts(memory_fts) VALUES('rebuild')")

def _index_insert(conn, key):
    if _has_fts(conn):
        conn.execute(
            "INSERT INTO memory_fts(rowid,key,value) "
            "SELECT rowid,key,value FROM memory_records WHERE key=?", (key,)
        )

def _index_remove(conn, key):
    if _has_fts(conn):
        conn.execute(
            "INSERT INTO memory_fts(memory_fts,rowid,key,value) "
            "SELECT 'delete',rowid,key,value FROM memory_records WHERE key=?", (key,)
        )

def _validate_generation(value):
    if value is not None and (type(value) is not str or not re.fullmatch(r"[0-9a-f]{32}", value)):
        raise MemoryValidationError("Invalid record identity.")

def _now():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")

class MemoryStore:
    """A store at a trusted, explicit file path; one connection per operation.

    Callers must obtain consent before saving/deleting user data. This class is
    not a security authorization layer, encryption system or credential vault.
    """
    def __init__(self, db_path):
        if not isinstance(db_path, (str, Path)):
            raise MemoryValidationError("An explicit database file path is required.")
        if not str(db_path).strip() or str(db_path) == ":memory:":
            raise MemoryValidationError("A persistent database file path is required.")
        self._path = Path(db_path).absolute()
        if not self._path.parent.is_dir() or self._path.is_dir():
            raise MemoryValidationError("Database parent must exist and path must be a file.")
        self._initialize()

    @contextmanager
    def _connection(self, *, initialize=False):
        conn = None
        try:
            # URI mode=rw ensures disappearance after initialization is not
            # silently treated as a new, empty memory store.
            if initialize:
                conn = sqlite3.connect(self._path, timeout=3.0)
            else:
                conn = sqlite3.connect(self._path.as_uri() + "?mode=rw", uri=True, timeout=3.0)
            conn.execute("PRAGMA trusted_schema = OFF")
            conn.execute("PRAGMA secure_delete = ON")
            if not initialize:
                self._verify_identity(conn)
            with conn:
                yield conn
        except sqlite3.Error:
            # Never expose SQL, filesystem paths, or stored values in errors.
            raise MemoryStorageError("Memory database operation failed.") from None
        finally:
            if conn is not None:
                conn.close()

    @staticmethod
    def _verify_identity(conn):
        app_id = conn.execute("PRAGMA application_id").fetchone()[0]
        version = conn.execute("PRAGMA user_version").fetchone()[0]
        if app_id != APPLICATION_ID or version != SCHEMA_VERSION:
            raise MemoryStorageError("Unrecognized or unsupported memory database.")

    def _initialize(self):
        with self._connection(initialize=True) as conn:
            conn.execute("BEGIN IMMEDIATE")
            app_id = conn.execute("PRAGMA application_id").fetchone()[0]
            version = conn.execute("PRAGMA user_version").fetchone()[0]
            objects = conn.execute(
                "SELECT name FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'"
            ).fetchall()
            if app_id == 0 and version == 0 and not objects:
                conn.execute(_SCHEMA)
                conn.execute("CREATE INDEX memory_kind_key ON memory_records(kind, key)")
                conn.execute(f"PRAGMA application_id = {APPLICATION_ID}")
                conn.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")
            elif app_id == APPLICATION_ID and version in (1, 2):
                # Rebuild the old table and external-content index in one
                # transaction; each existing record receives an identity.
                if _has_fts(conn):
                    conn.execute("DROP TABLE memory_fts")
                conn.execute("ALTER TABLE memory_records RENAME TO memory_records_legacy")
                conn.execute(_SCHEMA)
                conn.execute(
                    "INSERT INTO memory_records (" + _LEGACY_COLUMNS + ") "
                    "SELECT " + _LEGACY_COLUMNS + " FROM memory_records_legacy"
                )
                conn.execute("DROP TABLE memory_records_legacy")
                conn.execute("CREATE INDEX memory_kind_key ON memory_records(kind, key)")
                conn.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")
            self._verify_identity(conn)
            conn.execute("SELECT " + _COLUMNS + " FROM memory_records LIMIT 0")
            _install_fts(conn)

    @staticmethod
    def _fetch(conn, key):
        row = conn.execute(
            "SELECT " + _COLUMNS + " FROM memory_records WHERE key = ?", (key,)
        ).fetchone()
        return MemoryRecord(*row) if row is not None else None

    def create(self, key, value, kind="fact"):
        key, value, kind = validate_key(key), validate_value(value), validate_kind(kind)
        with self._connection() as conn:
            conn.execute("BEGIN IMMEDIATE")
            if self._fetch(conn, key) is not None:
                raise MemoryConflict("Memory key already exists.")
            now = _now()
            conn.execute(
                "INSERT INTO memory_records (" + _COLUMNS + ") VALUES (?, ?, ?, ?, ?, ?, ?)",
                (key, value, kind, now, now, 1, uuid4().hex),
            )
            _index_insert(conn, key)
            return self._fetch(conn, key)

    def get(self, key):
        key = validate_key(key)
        with self._connection() as conn:
            return self._fetch(conn, key)

    def get_many(self, keys):
        """Bounded exact-key reads in a single SQLite statement."""
        if type(keys) not in (tuple, list) or not 1 <= len(keys) <= 20:
            raise MemoryValidationError("Supply between 1 and 20 memory keys.")
        normalized = tuple(sorted({validate_key(key) for key in keys}))
        placeholders = ",".join("?" for _ in normalized)
        with self._connection() as conn:
            rows = conn.execute(
                "SELECT " + _COLUMNS + " FROM memory_records "
                "WHERE key IN (" + placeholders + ") ORDER BY key", normalized
            ).fetchall()
            return tuple(MemoryRecord(*row) for row in rows)

    def update(self, key, value, *, expected_revision, kind=None, expected_generation=None):
        key, value = validate_key(key), validate_value(value)
        revision = validate_revision(expected_revision)
        _validate_generation(expected_generation)
        if kind is not None:
            kind = validate_kind(kind)
        with self._connection() as conn:
            conn.execute("BEGIN IMMEDIATE")
            current = self._fetch(conn, key)
            if current is None:
                raise MemoryNotFound("Memory key not found.")
            if current.revision != revision or (expected_generation is not None and current.generation != expected_generation):
                raise MemoryConflict("Memory record changed.")
            _index_remove(conn, key)
            conn.execute(
                "UPDATE memory_records SET value=?, kind=?, updated_at=?, revision=? WHERE key=?",
                (value, current.kind if kind is None else kind,
                 _now(), revision + 1, key),
            )
            _index_insert(conn, key)
            return self._fetch(conn, key)

    def delete(self, key, *, expected_revision, expected_generation=None):
        key = validate_key(key)
        revision = validate_revision(expected_revision)
        _validate_generation(expected_generation)
        with self._connection() as conn:
            conn.execute("BEGIN IMMEDIATE")
            current = self._fetch(conn, key)
            if current is None:
                raise MemoryNotFound("Memory key not found.")
            if current.revision != revision or (expected_generation is not None and current.generation != expected_generation):
                raise MemoryConflict("Memory record changed.")
            _index_remove(conn, key)
            conn.execute("DELETE FROM memory_records WHERE key=?", (key,))
            return current

    def list_records(self, *, kind=None, limit=50):
        limit = validate_limit(limit)
        if kind is not None:
            kind = validate_kind(kind)
        with self._connection() as conn:
            if kind is None:
                rows = conn.execute(
                    "SELECT " + _COLUMNS + " FROM memory_records ORDER BY key LIMIT ?", (limit,)
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT " + _COLUMNS + " FROM memory_records WHERE kind=? ORDER BY key LIMIT ?",
                    (kind, limit),
                ).fetchall()
            return tuple(MemoryRecord(*row) for row in rows)

    @property
    def keyword_search_available(self):
        with self._connection() as conn:
            return _has_fts(conn)

    def verify_integrity(self):
        """Explicit maintenance check; never repairs or purges user records.

        Returns 'verified' if the database and external-content index agree,
        or 'database_only' when FTS5 is not installed. Raises a generic
        MemoryStorageError on failure. This can be expensive on large stores.
        """
        with self._connection() as conn:
            # One stable snapshot; prevents another writer changing the
            # content between the structural and full-text checks.
            conn.execute("BEGIN IMMEDIATE")
            if conn.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                raise MemoryStorageError("Memory database integrity check failed.")
            if not _has_fts(conn):
                return "database_only"
            conn.execute(
                "INSERT INTO memory_fts(memory_fts,rank) VALUES('integrity-check',1)"
            )
            return "verified"

    def search_prefix(self, prefix, *, kind=None, limit=10):
        lower, upper = prefix_bounds(prefix)
        limit = validate_limit(limit)
        if kind is not None:
            kind = validate_kind(kind)
        with self._connection() as conn:
            if kind is None:
                rows = conn.execute(
                    "SELECT " + _COLUMNS + " FROM memory_records "
                    "WHERE key>=? AND key<? ORDER BY key LIMIT ?", (lower, upper, limit)
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT " + _COLUMNS + " FROM memory_records "
                    "WHERE kind=? AND key>=? AND key<? ORDER BY key LIMIT ?",
                    (kind, lower, upper, limit)
                ).fetchall()
            return tuple(MemoryRecord(*row) for row in rows)

    def search(self, query, *, kind=None, limit=10):
        """Literal AND matching; key matches receive greater BM25 weight."""
        expression = keyword_expression(query)
        limit = validate_limit(limit)
        if kind is not None:
            kind = validate_kind(kind)
        columns = ", ".join("m." + name for name in _COLUMNS.split(", "))
        with self._connection() as conn:
            if not _has_fts(conn):
                raise MemoryStorageError("Keyword search requires SQLite FTS5.")
            # Limit SQLite VM work for very broad queries. This is not a
            # wall-clock deadline; lock timeout is configured separately.
            callbacks = 0
            def progress():
                nonlocal callbacks
                callbacks += 1
                return int(callbacks > 5000)
            conn.set_progress_handler(progress, 1000)
            statement = (
                "SELECT " + columns + " FROM memory_fts "
                "JOIN memory_records AS m ON m.rowid=memory_fts.rowid "
                "WHERE memory_fts MATCH ?"
            )
            params = (expression,)
            if kind is not None:
                statement += " AND m.kind=?"
                params += (kind,)
            statement += " ORDER BY bm25(memory_fts, 3.0, 1.0), m.key LIMIT ?"
            rows = conn.execute(statement, params + (limit,)).fetchall()
            return tuple(MemoryRecord(*row) for row in rows)
