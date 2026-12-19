import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock

from aurix.memory import MemoryController, MemoryRecord, MemoryResult, MemoryValidationError
from aurix.personalization import ContextRetriever, plan_context


class TestContextPlan(unittest.TestCase):
    def test_coding(self):
        p=plan_context("Suggest my coding language")
        self.assertEqual((p.status,p.topic,p.keys),("completed","coding",("context.coding.language",)))

    def test_hinglish(self):
        self.assertEqual(plan_context("meri coding language kya hai").keys,("context.coding.language",))

    def test_hindi(self):
        self.assertEqual(plan_context("मेरी पढ़ाई").topic,"study")

    def test_study(self):
        self.assertEqual(plan_context("my study subject").keys,("context.study.subject",))

    def test_productivity(self):
        self.assertEqual(plan_context("my pomodoro duration").keys,("context.productivity.session",))

    def test_fitness(self):
        self.assertEqual(plan_context("my gym equipment").keys,("context.fitness.equipment",))

    def test_broad_has_one_default(self):
        self.assertEqual(plan_context("my coding").keys,("context.coding.goal",))

    def test_multiple_fields_deterministic(self):
        expected=("context.coding.goal","context.coding.language","context.coding.editor")
        self.assertEqual(plan_context("my coding editor language project").keys,expected)
        self.assertEqual(plan_context("my coding project language editor").keys,expected)

    def test_bounded(self):
        self.assertEqual(plan_context("my coding editor language project",limit=1).keys,("context.coding.goal",))

    def test_multiple_topics_abstain(self):
        self.assertEqual(plan_context("my coding and study schedule").status,"ambiguous")

    def test_general_query(self):
        for text in ("What is Python?", "explain programming", "myth about coding", "my decode algorithm", "my holiday"):
            with self.subTest(text=text):
                self.assertEqual(plan_context(text).status,"no_match")

    def test_suppression(self):
        for text in ("my coding goal without memory","do not use memory for my exam","meri coding, memory mat use"):
            with self.subTest(text=text):
                self.assertEqual(plan_context(text).status,"suppressed")

    def test_invalid_input(self):
        for text in ("",None,123,"my coding\n","my password for coding","my coding "+"a"*500):
            with self.subTest(text=text):
                self.assertEqual(plan_context(text).status,"rejected")

    def test_invalid_limit(self):
        for limit in (0,4,None,True,"2"):
            with self.subTest(limit=limit):
                self.assertEqual(plan_context("my coding",limit=limit).status,"rejected")


class TestContextRetrieval(unittest.TestCase):
    def setUp(self):
        temp=TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path=Path(temp.name)/"memory.db"
        self.confirm=Mock(return_value=True)
        self.memory=MemoryController(self.path,enabled=True,confirm=self.confirm)
        self.retriever=ContextRetriever(self.memory,enabled=True)

    def seed(self,key,value,kind="preference"):
        self.assertEqual(self.memory.execute("remember",key=key,value=value,kind=kind,typed=True).status,"completed")

    def test_disabled_no_provider_access(self):
        memory=Mock()
        self.assertEqual(ContextRetriever(memory).retrieve("my coding",typed=True).status,"disabled")
        self.assertEqual(memory.mock_calls,[])

    def test_invalid_opt_in(self):
        with self.assertRaises(MemoryValidationError):
            ContextRetriever(self.memory,enabled=1)

    def test_disabled_memory_not_created(self):
        r=ContextRetriever(MemoryController(self.path,enabled=False),enabled=True)
        self.assertEqual(r.retrieve("my coding",typed=True).status,"disabled")
        self.assertFalse(self.path.exists())

    def test_provenance(self):
        for flags in ({},{"spoken":True},{"typed":True,"spoken":True},{"typed":1},{"typed":True,"spoken":0}):
            with self.subTest(flags=flags):
                self.assertEqual(self.retriever.retrieve("my coding",**flags).status,"rejected")
        self.assertFalse(self.path.exists())

    def test_no_match_no_query(self):
        for text in ("what is Python","my coding and study","my coding without memory","my password"):
            with self.subTest(text=text):
                self.assertNotEqual(self.retriever.retrieve(text,typed=True).status,"completed")
        self.assertFalse(self.path.exists())

    def test_exact_relevant_only(self):
        self.seed("context.coding.language","Python")
        self.seed("context.coding.goal","Build an original assistant")
        self.seed("context.study.subject","Thermodynamics")
        self.seed("profile.language","hinglish")
        self.seed("language","Rust")
        self.seed("context.coding.private","Unrelated material")
        result=self.retriever.retrieve("my coding language",typed=True)
        self.assertEqual(result.status,"completed")
        self.assertEqual([(x.key,x.value) for x in result.items],[("context.coding.language","Python")])

    def test_kind_and_order(self):
        self.seed("context.coding.editor","VS Code")
        self.seed("context.coding.language","Python")
        self.seed("context.coding.goal","Learn programming","fact")
        result=self.retriever.retrieve("my coding editor language goal",typed=True)
        self.assertEqual(tuple(x.key for x in result.items),plan_context("my coding editor language goal").keys)
        self.assertEqual(result.items[0].kind,"fact")

    def test_missing(self):
        self.assertEqual(self.retriever.retrieve("my coding language",typed=True).status,"not_found")

    def test_long_stored_value_ignored(self):
        self.seed("context.coding.goal","a"*161)
        self.assertEqual(self.retriever.retrieve("my coding",typed=True).items,())

    def test_no_stale_cache(self):
        self.seed("context.coding.language","Python")
        self.assertEqual(self.retriever.retrieve("my coding language",typed=True).items[0].value,"Python")
        self.memory.execute("update",key="context.coding.language",value="Rust",typed=True)
        self.assertEqual(self.retriever.retrieve("my coding language",typed=True).items[0].value,"Rust")
        self.memory.execute("forget",key="context.coding.language",typed=True)
        self.assertEqual(self.retriever.retrieve("my coding language",typed=True).status,"not_found")

    def test_no_writes_or_confirmation(self):
        self.seed("context.coding.goal","Learn programming")
        self.confirm.reset_mock()
        self.retriever.retrieve("my coding",typed=True)
        self.confirm.assert_not_called()

    def test_provider_error_generic(self):
        memory=Mock()
        memory.recall_many.side_effect=RuntimeError("private")
        result=ContextRetriever(memory,enabled=True).retrieve("my coding",typed=True)
        self.assertEqual(result.status,"unavailable")
        self.assertNotIn("private",repr(result))

    def test_provider_scope_and_invalid_value(self):
        def row(key,value):
            return MemoryRecord(key,value,"fact","now","now",1,"0"*32)
        provider=Mock()
        provider.recall_many.return_value=MemoryResult("completed",(
            row("context.coding.goal","safe example"),
            row("context.study.subject","Unrelated private value"),
            row("context.coding.language","password"),
        ))
        result=ContextRetriever(provider,enabled=True).retrieve("my coding goal language",typed=True)
        self.assertEqual([r.value for r in result.items],["safe example"])
        provider.recall_many.assert_called_once_with(("context.coding.goal","context.coding.language"),typed=True)

    def test_repr_does_not_expose_value(self):
        self.seed("context.coding.goal","Synthetic private note")
        result=self.retriever.retrieve("my coding goal",typed=True)
        self.assertNotIn("Synthetic private note",repr(result))
        self.assertEqual(result.items[0].value,"Synthetic private note")

    def test_duplicates_ignored(self):
        row=MemoryRecord("context.coding.goal","example","fact","now","now",1,"0"*32)
        memory=Mock()
        memory.recall_many.return_value=MemoryResult("completed",(row,row))
        self.assertEqual(ContextRetriever(memory,enabled=True).retrieve("my coding",typed=True).status,"not_found")


if __name__=="__main__":
    unittest.main()
