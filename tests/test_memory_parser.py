import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock
from aurix.handlers.memory import MemoryHandler, MemoryResponse, parse, is_memory_command
from aurix.memory import MemoryController

class TestMemoryParser(unittest.TestCase):
    def test_remember(self):
        r=parse("remember preferred language as Python")
        self.assertEqual((r.operation,r.key,r.value,r.kind),("remember","preferred language","Python","fact"))
    def test_explicit_preference(self):
        self.assertEqual(parse("remember preference language as Python").kind,"preference")
    def test_case_preserved(self):
        r=parse(" ReMeMbEr FACT Language AS PyThOn ")
        self.assertEqual((r.key,r.value,r.kind),("Language","PyThOn","fact"))
    def test_delimiter_in_value(self):
        self.assertEqual(parse("remember language as Python as a language").value,"Python as a language")
    def test_update(self):
        r=parse("update preferred language to C++ to learn")
        self.assertEqual((r.operation,r.key,r.value),("update","preferred language","C++ to learn"))
    def test_recall(self):
        self.assertEqual(parse("recall language").key,"language")
    def test_forget(self):
        self.assertEqual(parse("forget language").operation,"forget")
    def test_search(self):
        self.assertEqual(parse("search memories Python  programming").query,"Python  programming")
    def test_prefix(self):
        self.assertEqual(parse("prefix memories language.").query,"language.")
    def test_status(self):
        self.assertEqual(parse(" MEMORY   STATUS ").operation,"status")
    def test_list(self):
        self.assertEqual(parse("show memories").operation,"list")
    def test_malformed_reserved(self):
        for command in ("remember","remember: x", "remember language",
                        "recall", "forget", "update language","memory status more",
                        "show memories now","search memories","search memory python",
                        "prefix memories","remember language as ","remember x as y\n",
                        "remember\tkey as value","remember x as "+ "a"*500):
            with self.subTest(command=command):
                self.assertTrue(is_memory_command(command))
                self.assertEqual(parse(command).operation,"invalid")
    def test_unrelated_commands(self):
        for command in ("search web Python","search youtube Python","memory diagnostics",
                        "open github","version","help","ram","show installed applications",
                        "remembering","recallable",""):
            with self.subTest(command=command):
                self.assertFalse(is_memory_command(command))
                self.assertIsNone(parse(command))

class TestMemoryHandler(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path=Path(tmp.name)/"memory.sqlite3"
        self.confirm=Mock(return_value=True)
        self.handler=MemoryHandler(MemoryController(self.path,enabled=True,confirm=self.confirm))
    def handle(self, command, **kwargs):
        kwargs.setdefault("typed",True)
        return self.handler.handle(command,**kwargs)
    def test_nonmemory_returns_none(self):
        self.assertIsNone(self.handle("memory diagnostics"))
    def test_default_disabled(self):
        self.assertIn("disabled",MemoryHandler().handle("memory status",typed=True))
        self.assertFalse(self.path.exists())
    def test_enabled_status_without_db(self):
        self.assertIn("enabled",self.handle("memory status"))
        self.assertFalse(self.path.exists())
    def test_untyped_rejected(self):
        for typed,spoken in ((False,False),(False,True),(True,True),(1,False),(True,None)):
            with self.subTest(typed=typed,spoken=spoken):
                response=self.handle("remember language as Python",typed=typed,spoken=spoken)
                self.assertIsInstance(response,MemoryResponse)
                self.assertIn("denied",response)
        self.assertFalse(self.path.exists())
        self.confirm.assert_not_called()
    def test_malformed_marked(self):
        self.assertIsInstance(self.handle("remember"),MemoryResponse)
        self.assertIn("Invalid",self.handle("memory status extra"))
        self.assertFalse(self.path.exists())
    def test_create_recall(self):
        self.assertIn("saved",self.handle("remember preference language as PyThOn"))
        response=self.handle("recall language")
        self.assertIn("language [preference]: PyThOn",response)
        self.assertIsInstance(response,MemoryResponse)
    def test_update_forget(self):
        self.handle("remember language as Python")
        self.assertIn("updated",self.handle("update language to C++"))
        self.assertIn("C++",self.handle("recall language"))
        result=self.handle("forget language")
        self.assertIn("forgotten",result)
        self.assertNotIn("C++",result)
        self.assertIn("No matching",self.handle("recall language"))
    def test_search_list_prefix(self):
        self.handle("remember language as Python")
        for command in ("search memories python","show memories","prefix memories lang"):
            self.assertIn("language [fact]: Python",self.handle(command))
    def test_sensitive_not_echoed(self):
        response=self.handle("remember password as synthetic-value")
        self.assertNotIn("synthetic-value",response)
        self.assertIn("sensitive",response)
        self.confirm.assert_not_called()
    def test_cancelled(self):
        self.confirm.return_value=False
        self.assertIn("cancelled",self.handle("remember language as Python"))
        self.assertFalse(self.path.exists())
    def test_command_text_remains_literal(self):
        self.handle("remember note as shutdown computer")
        self.assertIn("shutdown computer",self.handle("recall note"))
    def test_error_redacted(self):
        bad=MemoryHandler(Mock(execute=Mock(side_effect=RuntimeError("private detail"))))
        self.assertNotIn("private detail",bad.handle("recall something",typed=True))
    def test_conflict(self):
        self.handle("remember language as Python")
        self.assertIn("already exists",self.handle("remember language as Rust"))
        self.assertIn("Python",self.handle("recall language"))
