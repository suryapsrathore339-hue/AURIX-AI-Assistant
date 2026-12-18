import sqlite3
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from aurix.memory import MemoryStore, MemoryStorageError, MemoryValidationError, MemoryConflict
from aurix.memory.search import keyword_expression, prefix_bounds

class TestSearchValidation(unittest.TestCase):
    def test_literal_and(self):
        self.assertEqual(keyword_expression("Python programming"), '"Python" "programming"')
    def test_operator_is_literal(self):
        self.assertEqual(keyword_expression("Python OR Rust"), '"Python" "OR" "Rust"')
    def test_punctuation_is_not_operator(self):
        self.assertEqual(keyword_expression('key: "Python"*'), '"key" "Python"')
    def test_invalid_query(self):
        for query in ("", None, 12, "*", "a "*9, "a"*65, "x"*201, "a\n", "password"):
            with self.subTest(query=query), self.assertRaises(MemoryValidationError):
                keyword_expression(query)
    def test_prefix_bounds(self):
        self.assertEqual(prefix_bounds("  Dev. "), ("dev.", "dev/"))
        self.assertEqual(prefix_bounds("z"), ("z", "{"))
    def test_invalid_prefix(self):
        for prefix in ("", None, 123, "a%" , "a/b", "a\n", "a"*81, "प", "api_key"):
            with self.subTest(prefix=prefix), self.assertRaises(MemoryValidationError):
                prefix_bounds(prefix)

class TestMemorySearch(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "memory.db"
        self.store = MemoryStore(self.path)
        self.assertTrue(self.store.keyword_search_available)
        self.store.create("language.python", "Python programming", "preference")
        self.store.create("language.rust", "Rust programming", "fact")
        self.store.create("project", "Python automation", "fact")
    def keys(self, rows):
        return [row.key for row in rows]
    def test_keyword(self):
        self.assertEqual(set(self.keys(self.store.search("python"))), {"language.python", "project"})
    def test_and(self):
        self.assertEqual(self.keys(self.store.search("python programming")), ["language.python"])
    def test_key_match(self):
        self.assertEqual(self.keys(self.store.search("language rust")), ["language.rust"])
    def test_bm25(self):
        self.assertEqual(self.store.search("python")[0].key, "language.python")
    def test_no_match(self):
        self.assertEqual(self.store.search("unrelated"), ())
    def test_case_insensitive(self):
        self.assertEqual(self.store.search("PYTHON"), self.store.search("python"))
    def test_kind_filter(self):
        self.assertEqual(self.keys(self.store.search("python", kind="fact")), ["project"])
    def test_limit(self):
        self.assertEqual(len(self.store.search("programming", limit=1)), 1)
    def test_literal_or(self):
        self.assertEqual(self.store.search("Python OR Rust"), ())
    def test_literal_star(self):
        self.assertEqual(self.store.search("pyth*"), ())
    def test_unicode(self):
        self.store.create("greeting", "नमस्ते दुनिया")
        self.assertEqual(self.keys(self.store.search("दुनिया")), ["greeting"])
    def test_prefix(self):
        self.assertEqual(self.keys(self.store.search_prefix("LANGUAGE.")),
                         ["language.python", "language.rust"])
    def test_prefix_filter(self):
        self.assertEqual(self.keys(self.store.search_prefix("lang",kind="fact")), ["language.rust"])
    def test_prefix_limit(self):
        self.assertEqual(self.keys(self.store.search_prefix("lang",limit=1)), ["language.python"])
    def test_prefix_empty_result(self):
        self.assertEqual(self.store.search_prefix("unmatched"), ())
    def test_invalid_limit(self):
        for method in (self.store.search, self.store.search_prefix):
            with self.assertRaises(MemoryValidationError):
                method("lang", limit=True)
    def test_invalid_kind(self):
        for method in (self.store.search, self.store.search_prefix):
            with self.assertRaises(MemoryValidationError):
                method("lang", kind="unknown")
    def test_update_sync(self):
        self.store.update("project", "Kotlin automation", expected_revision=1)
        self.assertNotIn("project",self.keys(self.store.search("python")))
        self.assertEqual(self.keys(self.store.search("kotlin")), ["project"])
    def test_delete_sync(self):
        self.store.delete("project", expected_revision=1)
        self.assertEqual(self.keys(self.store.search("python")), ["language.python"])
    def test_recreate_sync(self):
        self.store.delete("project", expected_revision=1)
        self.store.create("project", "Kotlin automation")
        self.assertNotIn("project", self.keys(self.store.search("python")))
        self.assertEqual(self.keys(self.store.search("kotlin")), ["project"])
    def test_conflict_sync(self):
        with self.assertRaises(MemoryConflict):
            self.store.update("project", "Kotlin", expected_revision=2)
        self.assertIn("project", self.keys(self.store.search("python")))
        self.assertEqual(self.store.search("kotlin"), ())
    def test_rollback_sync(self):
        import aurix.memory.store as module
        original = module._index_insert
        def fail_after(conn, key):
            original(conn, key)
            raise RuntimeError("synthetic failure")
        with patch.object(module, "_index_insert", side_effect=fail_after):
            with self.assertRaises(RuntimeError):
                self.store.update("project", "Kotlin", expected_revision=1)
        self.assertEqual(self.store.get("project").value, "Python automation")
        self.assertEqual(self.store.search("kotlin"), ())
        self.assertIn("project", self.keys(self.store.search("python")))
    def test_reopen(self):
        self.assertEqual(MemoryStore(self.path).search("python"), self.store.search("python"))
    def test_vacuum(self):
        self.store.delete("language.rust", expected_revision=1)
        conn = sqlite3.connect(self.path)
        try:
            conn.execute("VACUUM")
        finally:
            conn.close()
        self.assertEqual(set(self.keys(self.store.search("python"))), {"language.python", "project"})
    def test_btree_query_plan(self):
        with self.store._connection() as conn:
            detail = conn.execute(
                "EXPLAIN QUERY PLAN SELECT key FROM memory_records WHERE key>=? AND key<? ORDER BY key LIMIT ?",
                ("lang", "lanh", 10)
            ).fetchall()
        self.assertTrue(any("SEARCH" in row[3] and "INDEX" in row[3] for row in detail))

class TestMigration(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "memory.db"
    def seed_v1(self):
        conn = sqlite3.connect(self.path)
        try:
            conn.executescript("""
                PRAGMA application_id=1096110680;
                PRAGMA user_version=1;
                CREATE TABLE memory_records (
                    key TEXT PRIMARY KEY NOT NULL, value TEXT NOT NULL,
                    kind TEXT NOT NULL CHECK(kind IN ('fact','preference')),
                    created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
                    revision INTEGER NOT NULL CHECK(revision>=1)
                ) WITHOUT ROWID;
                CREATE INDEX memory_kind_key ON memory_records(kind,key);
                INSERT INTO memory_records VALUES('language','Python','preference','created','updated',3);
            """)
        finally:
            conn.close()
    def test_migration_preserves_fields(self):
        self.seed_v1()
        store = MemoryStore(self.path)
        row = store.get("language")
        self.assertEqual((row.key,row.value,row.kind,row.created_at,row.updated_at,row.revision),
                         ("language","Python","preference","created","updated",3))
        self.assertEqual(store.search("python"), (row,))
        self.assertEqual(MemoryStore(self.path).get("language"), row)
    def test_migration_rollback(self):
        self.seed_v1()
        with patch("aurix.memory.store._install_fts", side_effect=sqlite3.OperationalError("synthetic error")):
            with self.assertRaises(MemoryStorageError):
                MemoryStore(self.path)
        conn = sqlite3.connect(self.path)
        try:
            self.assertEqual(conn.execute("PRAGMA user_version").fetchone()[0],1)
            self.assertEqual(conn.execute("SELECT value FROM memory_records").fetchone()[0],"Python")
        finally:
            conn.close()
        self.assertEqual(MemoryStore(self.path).search("python")[0].value,"Python")
    def test_optional_index(self):
        with patch("aurix.memory.store._install_fts", return_value=None):
            store = MemoryStore(self.path)
            store.create("language","Python")
            self.assertFalse(store.keyword_search_available)
            self.assertEqual(store.search_prefix("lang")[0].value,"Python")
            with self.assertRaises(MemoryStorageError):
                store.search("python")
        recovered = MemoryStore(self.path)
        self.assertEqual(recovered.search("python")[0].value,"Python")
