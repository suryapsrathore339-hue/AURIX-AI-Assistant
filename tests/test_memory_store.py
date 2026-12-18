import concurrent.futures
from dataclasses import FrozenInstanceError
from datetime import datetime
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from aurix.memory import (
    MemoryStore, MemoryRecord, MemoryValidationError, MemoryConflict,
    MemoryNotFound, MemoryStorageError,
)

class TestMemoryStore(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "memory.sqlite3"
        self.store = MemoryStore(self.path)

    def test_file_created(self):
        self.assertTrue(self.path.is_file())

    def test_empty(self):
        self.assertEqual(self.store.list_records(), ())

    def test_missing(self):
        self.assertIsNone(self.store.get("missing"))

    def test_create(self):
        row = self.store.create("language", "Python", "preference")
        self.assertIsInstance(row, MemoryRecord)
        self.assertEqual((row.key, row.value, row.kind, row.revision),
                         ("language", "Python", "preference", 1))

    def test_create_default_kind(self):
        self.assertEqual(self.store.create("project", "AURIX").kind, "fact")

    def test_normalized_identity(self):
        row = self.store.create("  Language ", "Python")
        self.assertEqual(row, self.store.get("LANGUAGE"))

    def test_frozen_record(self):
        row = self.store.create("project", "AURIX")
        with self.assertRaises(FrozenInstanceError):
            row.value = "Changed"

    def test_utc_timestamps(self):
        row = self.store.create("project", "AURIX")
        self.assertEqual(row.created_at, row.updated_at)
        self.assertEqual(datetime.fromisoformat(row.created_at).utcoffset().total_seconds(), 0)

    def test_persistence(self):
        row = self.store.create("language", "Python")
        self.assertEqual(MemoryStore(self.path).get("language"), row)

    def test_duplicate(self):
        row = self.store.create("language", "Python")
        with self.assertRaises(MemoryConflict):
            self.store.create("LANGUAGE", "C++")
        self.assertEqual(self.store.get("language"), row)

    def test_update(self):
        old = self.store.create("language", "Python")
        new = self.store.update("language", "C++", expected_revision=old.revision)
        self.assertEqual(new.revision, 2)
        self.assertEqual(new.created_at, old.created_at)
        self.assertEqual(new.kind, old.kind)
        self.assertEqual(new.value, "C++")
        self.assertEqual(MemoryStore(self.path).get("language"), new)

    def test_update_kind(self):
        self.store.create("language", "Python")
        self.assertEqual(self.store.update("language", "Python", expected_revision=1,
                                           kind="preference").kind, "preference")

    def test_stale_update(self):
        self.store.create("language", "Python")
        self.store.update("language", "C++", expected_revision=1)
        with self.assertRaises(MemoryConflict):
            self.store.update("language", "Rust", expected_revision=1)
        self.assertEqual(self.store.get("language").value, "C++")

    def test_missing_update(self):
        with self.assertRaises(MemoryNotFound):
            self.store.update("missing", "Python", expected_revision=1)

    def test_delete(self):
        row = self.store.create("language", "Python")
        self.assertEqual(self.store.delete("language", expected_revision=row.revision), row)
        self.assertIsNone(MemoryStore(self.path).get("language"))

    def test_missing_delete(self):
        with self.assertRaises(MemoryNotFound):
            self.store.delete("missing", expected_revision=1)

    def test_stale_delete(self):
        self.store.create("language", "Python")
        self.store.update("language", "Rust", expected_revision=1)
        with self.assertRaises(MemoryConflict):
            self.store.delete("language", expected_revision=1)
        self.assertEqual(self.store.get("language").value, "Rust")

    def test_sorted_bounded_list(self):
        for key in ("z", "a", "m"):
            self.store.create(key, "demo")
        self.assertEqual([r.key for r in self.store.list_records(limit=2)], ["a", "m"])

    def test_filter_kind(self):
        self.store.create("language", "Python", "preference")
        fact = self.store.create("project", "AURIX", "fact")
        self.assertEqual(self.store.list_records(kind="fact"), (fact,))

    def test_injection_as_value(self):
        value = "O'Reilly'); DROP TABLE memory_records; --"
        self.store.create("publisher", value)
        self.store.create("language", "Python")
        self.assertEqual(self.store.get("publisher").value, value)
        self.assertEqual(len(self.store.list_records()), 2)

    def test_injection_as_key(self):
        self.store.create("language", "Python")
        with self.assertRaises(MemoryValidationError):
            self.store.get("x' OR 1=1 --")
        self.assertEqual(len(self.store.list_records()), 1)

    def test_rejected_create_does_not_mutate(self):
        with self.assertRaises(MemoryValidationError):
            self.store.create("password", "example")
        self.assertEqual(self.store.list_records(), ())

    def test_rejected_update_does_not_mutate(self):
        row = self.store.create("language", "Python")
        with self.assertRaises(MemoryValidationError):
            self.store.update("language", "password: example", expected_revision=1)
        self.assertEqual(self.store.get("language"), row)

    def test_invalid_kind(self):
        with self.assertRaises(MemoryValidationError):
            self.store.create("language", "Python", "unknown")

    def test_invalid_list_limit(self):
        with self.assertRaises(MemoryValidationError):
            self.store.list_records(limit=True)

    def test_invalid_revision(self):
        with self.assertRaises(MemoryValidationError):
            self.store.delete("language", expected_revision=True)

    def test_directory_path(self):
        with self.assertRaises(MemoryValidationError):
            MemoryStore(Path(self.temp.name))

    def test_missing_parent(self):
        with self.assertRaises(MemoryValidationError):
            MemoryStore(Path(self.temp.name) / "missing" / "file.db")

    def test_explicit_path(self):
        for path in (None, 0, "", ":memory:"):
            with self.subTest(path=path), self.assertRaises(MemoryValidationError):
                MemoryStore(path)

    def test_unrelated_database(self):
        path = Path(self.temp.name) / "other.db"
        conn = sqlite3.connect(path)
        try:
            conn.execute("CREATE TABLE unrelated (id INTEGER)")
            conn.commit()
            with self.assertRaises(MemoryStorageError):
                MemoryStore(path)
            self.assertEqual(conn.execute("PRAGMA application_id").fetchone()[0], 0)
            self.assertEqual(conn.execute("SELECT name FROM sqlite_master").fetchall(),
                             [("unrelated",)])
        finally:
            conn.close()

    def test_future_schema(self):
        with sqlite3.connect(self.path) as conn:
            conn.execute("PRAGMA user_version=99")
        conn.close()
        with self.assertRaises(MemoryStorageError):
            MemoryStore(self.path)

    def test_corrupt_database(self):
        path = Path(self.temp.name) / "bad.db"
        path.write_bytes(b"not a database")
        with self.assertRaises(MemoryStorageError):
            MemoryStore(path)
        self.assertEqual(path.read_bytes(), b"not a database")

    def test_deleted_database_not_recreated(self):
        self.path.unlink()
        with self.assertRaises(MemoryStorageError):
            self.store.get("language")
        self.assertFalse(self.path.exists())

    def test_concurrent_creates(self):
        def create(index):
            return self.store.create(f"item-{index}", "demo")
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
            rows = list(executor.map(create, range(16)))
        self.assertEqual(len(rows), 16)
        self.assertEqual(len(self.store.list_records()), 16)

    def test_concurrent_compare_and_update(self):
        self.store.create("language", "Python")
        def update(value):
            try:
                self.store.update("language", value, expected_revision=1)
                return True
            except MemoryConflict:
                return False
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
            results = list(executor.map(update, ("Rust", "C++")))
        self.assertEqual(sum(results), 1)
        self.assertEqual(self.store.get("language").revision, 2)

    def test_database_path_special_characters(self):
        path = Path(self.temp.name) / "memory # 1.db"
        other = MemoryStore(path)
        self.assertEqual(other.create("language", "Python"), other.get("language"))

    def test_transaction_rolls_back(self):
        from unittest.mock import patch
        with patch.object(self.store, "_fetch", side_effect=[None, RuntimeError("synthetic failure")]):
            with self.assertRaises(RuntimeError):
                self.store.create("project", "AURIX")
        self.assertIsNone(self.store.get("project"))

    def test_secure_delete_enabled(self):
        with self.store._connection() as conn:
            self.assertEqual(conn.execute("PRAGMA secure_delete").fetchone()[0], 1)
