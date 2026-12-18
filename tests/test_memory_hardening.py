"""Regression coverage for the persistent memory maintenance/privacy boundary."""
import sqlite3
from pathlib import Path
from unittest.mock import Mock, patch

import unittest
from tempfile import TemporaryDirectory

from aurix.memory import MemoryStore, MemoryController, MemoryStorageError
from aurix.handlers.memory import MemoryHandler, MemoryResponse
from aurix.memory.models import MemoryResult


class TestMemoryHardening(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "memory.db"

    def store(self):
        return MemoryStore(self.path)

    def test_integrity_empty(self):
        store = self.store()
        assert store.verify_integrity() == ("verified" if store.keyword_search_available else "database_only")


    def test_integrity_lifecycle(self):
        store = self.store()
        row = store.create("language", "Python")
        row = store.update(row.key, "Rust", expected_revision=row.revision,
                           expected_generation=row.generation)
        store.delete(row.key, expected_revision=row.revision, expected_generation=row.generation)
        assert store.verify_integrity() in ("verified", "database_only")
        assert store.get("language") is None


    def test_integrity_preserves_records(self):
        store = self.store()
        row = store.create("note", "Synthetic example")
        assert store.verify_integrity() in ("verified", "database_only")
        assert store.get("note") == row


    def test_integrity_detects_index_mismatch(self):
        store = self.store()
        if not store.keyword_search_available:
            self.skipTest("FTS5 unavailable")
        row = store.create("note", "Synthetic example")
        with store._connection() as conn:
            conn.execute("INSERT INTO memory_fts(memory_fts,rowid,key,value) "
                         "SELECT 'delete',rowid,key,value FROM memory_records WHERE key=?", (row.key,))
        with self.assertRaises(MemoryStorageError):
            store.verify_integrity()
        # A check must not quietly repair or erase the authoritative data.
        assert store.get(row.key) == row


    def test_integrity_without_fts(self):
        tmp_path = self.path.parent
        with patch("aurix.memory.store._install_fts"):
            store = MemoryStore(tmp_path / "memory.db")
        store.create("note", "Synthetic example")
        assert store.verify_integrity() == "database_only"


    def test_integrity_error_is_generic(self):
        store = self.store()
        with patch("aurix.memory.store._has_fts", side_effect=sqlite3.OperationalError("synthetic confidential detail")):
            with self.assertRaises(MemoryStorageError) as exc:
                store.verify_integrity()
        assert "confidential" not in str(exc.exception)


    def test_missing_database_does_not_recreate(self):
        tmp_path = self.path.parent
        path = tmp_path / "memory.db"
        store = MemoryStore(path)
        path.unlink()
        with self.assertRaises(MemoryStorageError):
            store.verify_integrity()
        assert not path.exists()


    def test_raw_controls_rejected(self):
        commands = [
            "\tremember note as Python", "remember note as Python\t",
            "remember note as Python\n", "remember note as Py\x00thon",
            "remember note as Py\u202ethon", "forget note\r",
            "recall note\t", "memory status\n", "show memories\t",
            "search memories Python\t", "prefix memories note\t",
        ]
        for command in commands:
            with self.subTest(command=command):
                confirm = Mock(return_value=True)
                handler = MemoryHandler(MemoryController(self.path, enabled=True, confirm=confirm))
                answer = handler.handle(command, typed=True)
                assert isinstance(answer, MemoryResponse)
                assert "Invalid" in answer
                confirm.assert_not_called()
                assert not self.path.exists()


    def test_malformed_provider_response_is_private(self):
        for result in (None, object(), MemoryResult("completed", (object(),))):
            with self.subTest(result=result):
                controller = Mock()
                controller.execute.return_value = result
                answer = MemoryHandler(controller).handle("recall note", typed=True)
                assert isinstance(answer, MemoryResponse)
                assert answer == "Local memory is unavailable, Sir."


    def test_provider_exception_is_private(self):
        controller = Mock()
        controller.execute.side_effect = RuntimeError("synthetic confidential detail")
        answer = MemoryHandler(controller).handle("recall note", typed=True)
        assert isinstance(answer, MemoryResponse)
        assert "confidential" not in answer


    def test_consent_is_not_reused(self):
        tmp_path = self.path.parent
        confirm = Mock(side_effect=[True, False])
        controller = MemoryController(tmp_path / "memory.db", enabled=True, confirm=confirm)
        assert controller.execute("remember", key="note", value="Python", typed=True).status == "completed"
        assert controller.execute("forget", key="note", typed=True).status == "cancelled"
        assert controller.execute("recall", key="note", typed=True).records[0].value == "Python"
        assert confirm.call_count == 2


    def test_display_excludes_internal_identity(self):
        tmp_path = self.path.parent
        controller = MemoryController(tmp_path / "memory.db", enabled=True, confirm=lambda _: True)
        row = controller.execute("remember", key="note", value="Python", typed=True).records[0]
        answer = MemoryHandler(controller).handle("recall note", typed=True)
        assert "Python" in answer and row.generation not in answer


    def test_literal_markup_not_interpreted_by_handler(self):
        tmp_path = self.path.parent
        handler = MemoryHandler(MemoryController(tmp_path / "memory.db", enabled=True, confirm=lambda _: True))
        handler.handle("remember note as [bold]Python[/bold]", typed=True)
        assert "[bold]Python[/bold]" in handler.handle("recall note", typed=True)
