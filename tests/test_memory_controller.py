import sqlite3
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

from aurix.memory import (
    MemoryController, MemoryStore, MemoryValidationError, MemoryConflict,
    MemoryStorageError,
)

class TestController(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name)/"memory.db"
        self.confirm = Mock(return_value=True)
        self.controller = MemoryController(self.path, enabled=True, confirm=self.confirm)

    def run_command(self, operation, **kwargs):
        kwargs.setdefault("typed", True)
        return self.controller.execute(operation, **kwargs)

    def seed(self):
        self.assertEqual(self.run_command("remember",key="language",value="Python",kind="preference").status,"completed")
        self.confirm.reset_mock()

    def test_default_disabled(self):
        off = MemoryController(self.path, confirm=self.confirm)
        self.assertEqual(off.execute("remember",typed=True,key="lang",value="Python").status,"disabled")
        self.assertFalse(self.path.exists())
        self.confirm.assert_not_called()

    def test_disabled_does_not_read(self):
        self.seed()
        off = MemoryController(self.path)
        with patch("aurix.memory.controller.MemoryStore") as constructor:
            self.assertEqual(off.execute("recall",typed=True,key="language").status,"disabled")
            constructor.assert_not_called()

    def test_opt_in_strict(self):
        for val in ("true",1,0,None):
            with self.subTest(val=val),self.assertRaises(MemoryValidationError):
                MemoryController(self.path,enabled=val)

    def test_missing_path(self):
        for val in (None,"",":memory:",0):
            with self.subTest(val=val), self.assertRaises(MemoryValidationError):
                MemoryController(val)

    def test_status(self):
        self.assertEqual(self.run_command("status").status,"enabled")
        self.assertFalse(self.path.exists())

    def test_untyped_rejected(self):
        for op in ("remember","recall","update","forget","search","prefix","list","status"):
            with self.subTest(op=op):
                self.assertEqual(self.controller.execute(op).status,"rejected")
        self.assertFalse(self.path.exists())

    def test_spoken_rejected(self):
        for flags in (dict(typed=False,spoken=True),dict(typed=True,spoken=True),
                      dict(typed=1,spoken=False),dict(typed=True,spoken=0),
                      dict(typed=True,spoken=None)):
            with self.subTest(flags=flags):
                self.assertEqual(self.controller.execute("remember",key="lang",value="Python",**flags).status,"rejected")
        self.confirm.assert_not_called()
        self.assertFalse(self.path.exists())

    def test_unknown_operation(self):
        for op in (None,True,"shutdown","execute","delete all","Remember"):
            with self.subTest(op=op):
                self.assertEqual(self.run_command(op).status,"rejected")
        self.assertFalse(self.path.exists())

    def test_extra_parameter(self):
        self.assertEqual(self.run_command("forget",key="language",value="unexpected").status,"rejected")
        self.assertEqual(self.run_command("recall",key="language",limit=1).status,"rejected")
        self.assertFalse(self.path.exists())

    def test_missing_key(self):
        self.assertEqual(self.run_command("remember",value="Python").status,"rejected")
        self.confirm.assert_not_called()

    def test_missing_value(self):
        self.assertEqual(self.run_command("remember",key="language").status,"rejected")
        self.confirm.assert_not_called()

    def test_sensitive_rejected_before_confirmation(self):
        for key,value in (("password","example"),("language","OTP: 123456")):
            self.assertEqual(self.run_command("remember",key=key,value=value).status,"rejected")
        self.confirm.assert_not_called()
        self.assertFalse(self.path.exists())

    def test_invalid_kind(self):
        self.assertEqual(self.run_command("remember",key="language",value="Python",kind="other").status,"rejected")
        self.confirm.assert_not_called()

    def test_cancel_first_create(self):
        self.confirm.return_value=False
        self.assertEqual(self.run_command("remember",key="lang",value="Python").status,"cancelled")
        self.assertFalse(self.path.exists())

    def test_truthy_is_not_authorization(self):
        for result in (1,"YES",None,[],object()):
            self.confirm.return_value=result
            self.assertEqual(self.run_command("remember",key="lang",value="Python").status,"cancelled")
        self.assertFalse(self.path.exists())

    def test_confirmation_missing(self):
        controller = MemoryController(self.path,enabled=True)
        self.assertEqual(controller.execute("remember",typed=True,key="lang",value="Python").status,"cancelled")
        self.assertFalse(self.path.exists())

    def test_confirmation_exception(self):
        for exc in (EOFError(), KeyboardInterrupt(), RuntimeError("synthetic")):
            self.confirm.side_effect=exc
            self.assertEqual(self.run_command("remember",key="lang",value="Python").status,"cancelled")
        self.assertFalse(self.path.exists())

    def test_expired_confirmation(self):
        controller = MemoryController(self.path, enabled=True, confirm=self.confirm,
                                      clock=Mock(side_effect=[10.0,70.0]))
        self.assertEqual(controller.execute("remember",typed=True,key="lang",value="Python").status,"expired")
        self.assertFalse(self.path.exists())

    def test_create_confirmation_details(self):
        row=self.run_command("remember",key="Language",value="Python",kind="preference").records[0]
        self.assertEqual(row.key,"language")
        prompt=self.confirm.call_args.args[0]
        self.assertIn("language",prompt)
        self.assertIn("Python",prompt)
        self.assertIn("preference",prompt)

    def test_duplicate_no_overwrite(self):
        self.seed()
        self.assertEqual(self.run_command("remember",key="language",value="Rust").status,"conflict")
        self.assertEqual(MemoryStore(self.path).get("language").value,"Python")

    def test_recall_no_confirmation(self):
        self.seed()
        self.assertEqual(self.run_command("recall",key="language").records[0].value,"Python")
        self.confirm.assert_not_called()

    def test_list_filter(self):
        self.seed()
        self.assertEqual(self.run_command("list",kind="fact").records,())
        self.assertEqual(len(self.run_command("list",kind="preference").records),1)
        self.confirm.assert_not_called()

    def test_search_and_prefix(self):
        self.seed()
        self.assertEqual(self.run_command("search",query="python").records[0].key,"language")
        self.assertEqual(self.run_command("prefix",query="lan").records[0].key,"language")
        self.confirm.assert_not_called()

    def test_invalid_query(self):
        for op in ("search","prefix"):
            self.assertEqual(self.run_command(op,query="").status,"rejected")
        self.assertFalse(self.path.exists())

    def test_result_limit(self):
        for limit in (0,True,21,100,10**100):
            self.assertEqual(self.run_command("list",limit=limit).status,"rejected")
        self.assertFalse(self.path.exists())

    def test_update(self):
        self.seed()
        result=self.run_command("update",key="language",value="Rust")
        self.assertEqual((result.status,result.records[0].kind),("completed","preference"))
        self.assertEqual(result.records[0].value,"Rust")
        prompt=self.confirm.call_args.args[0]
        self.assertIn("Python",prompt)
        self.assertIn("Rust",prompt)

    def test_cancel_update(self):
        self.seed()
        self.confirm.return_value=False
        self.assertEqual(self.run_command("update",key="language",value="Rust").status,"cancelled")
        self.assertEqual(MemoryStore(self.path).get("language").value,"Python")

    def test_forget(self):
        self.seed()
        result=self.run_command("forget",key="language")
        self.assertEqual((result.status,result.records),("completed",()))
        self.assertIsNone(MemoryStore(self.path).get("language"))

    def test_cancel_forget(self):
        self.seed()
        self.confirm.return_value=False
        self.assertEqual(self.run_command("forget",key="language").status,"cancelled")
        self.assertIsNotNone(MemoryStore(self.path).get("language"))

    def test_missing(self):
        for op,params in (("recall",{}),("update",{"value":"Rust"}),("forget",{})):
            self.assertEqual(self.run_command(op,key="missing",**params).status,"not_found")
        self.confirm.assert_not_called()

    def test_concurrent_edit_rejected(self):
        self.seed()
        def intervene(_):
            store=MemoryStore(self.path)
            row=store.get("language")
            store.update("language","Julia",expected_revision=row.revision)
            return True
        self.confirm.side_effect=intervene
        self.assertEqual(self.run_command("update",key="language",value="Rust").status,"conflict")
        self.assertEqual(MemoryStore(self.path).get("language").value,"Julia")

    def test_recreated_record_rejected(self):
        self.seed()
        old=MemoryStore(self.path).get("language")
        def intervene(_):
            store=MemoryStore(self.path)
            store.delete("language",expected_revision=1)
            store.create("language","Python","preference")
            return True
        self.confirm.side_effect=intervene
        self.assertEqual(self.run_command("forget",key="language").status,"conflict")
        current=MemoryStore(self.path).get("language")
        self.assertEqual(current.revision,old.revision)
        self.assertNotEqual(current.generation,old.generation)

    def test_deleted_during_confirmation(self):
        self.seed()
        def intervene(_):
            MemoryStore(self.path).delete("language",expected_revision=1)
            return True
        self.confirm.side_effect=intervene
        self.assertEqual(self.run_command("update",key="language",value="Rust").status,"not_found")

    def test_reentrant_confirmation_rejected(self):
        nested=[]
        def callback(_):
            nested.append(self.run_command("remember",key="nested",value="demo").status)
            return True
        self.confirm.side_effect=callback
        self.assertEqual(self.run_command("remember",key="outer",value="demo").status,"completed")
        self.assertEqual(nested,["cancelled"])
        self.assertIsNone(MemoryStore(self.path).get("nested"))

    def test_storage_error_sanitized(self):
        with patch("aurix.memory.controller.MemoryStore",side_effect=MemoryStorageError("private synthetic detail")):
            result=self.run_command("recall",key="language")
        self.assertEqual(result.status,"unavailable")
        self.assertNotIn("private",result.reason)

    def test_command_like_value_is_only_data(self):
        value="shutdown computer"
        result=self.run_command("remember",key="example",value=value)
        self.assertEqual(result.records[0].value,value)
        self.assertEqual(self.run_command("shutdown").status,"rejected")

class TestGeneration(unittest.TestCase):
    def setUp(self):
        temp=TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path=Path(temp.name)/"memory.db"

    def test_generation_stable_on_update(self):
        store=MemoryStore(self.path)
        row=store.create("lang","Python")
        changed=store.update("lang","Rust",expected_revision=1,expected_generation=row.generation)
        self.assertEqual(row.generation,changed.generation)

    def test_invalid_generation(self):
        store=MemoryStore(self.path)
        store.create("lang","Python")
        for val in ("abc",1,True,"G"*32):
            with self.subTest(val=val),self.assertRaises(MemoryValidationError):
                store.delete("lang",expected_revision=1,expected_generation=val)

    def test_stale_generation_atomic(self):
        store=MemoryStore(self.path)
        old=store.create("lang","Python")
        store.delete("lang",expected_revision=1)
        new=store.create("lang","Python")
        with self.assertRaises(MemoryConflict):
            store.update("lang","Rust",expected_revision=1,expected_generation=old.generation)
        self.assertEqual(store.get("lang"),new)

    def test_v2_migration(self):
        conn=sqlite3.connect(self.path)
        try:
            conn.executescript("""
                PRAGMA application_id=1096110680;
                PRAGMA user_version=2;
                CREATE TABLE memory_records (
                    id INTEGER PRIMARY KEY,key TEXT UNIQUE NOT NULL,value TEXT NOT NULL,
                    kind TEXT NOT NULL,created_at TEXT NOT NULL,updated_at TEXT NOT NULL,revision INTEGER NOT NULL
                );
                CREATE INDEX memory_kind_key ON memory_records(kind,key);
                INSERT INTO memory_records VALUES(1,'lang','Python','fact','created','updated',3);
                CREATE VIRTUAL TABLE memory_fts USING fts5(key,value,content='memory_records',content_rowid='rowid');
                INSERT INTO memory_fts(memory_fts) VALUES('rebuild');
            """)
        finally:
            conn.close()
        store=MemoryStore(self.path)
        row=store.get("lang")
        self.assertEqual((row.value,row.revision,row.created_at),("Python",3,"created"))
        self.assertEqual(len(row.generation),32)
        self.assertEqual(store.search("python"),(row,))
        self.assertEqual(MemoryStore(self.path).get("lang"),row)
