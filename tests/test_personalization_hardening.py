"""Regression tests for explicit authorization, privacy and style boundaries."""
import unittest
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import Mock
from aurix.memory import MemoryController, MemoryRecord, MemoryResult
from aurix.personalization import ContextRetriever, ProfileController, UserProfile, Situation, PersonalityEngine, plan_context
from aurix.handlers.personalization import PersonalizationHandler
from aurix.handlers.memory import MemoryResponse
from aurix.handlers.response_types import LocalSpeechResponse


class TestSnapshotGuard(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name)/"memory.db"
        self.confirm = Mock(return_value=True)
        self.memory = MemoryController(self.path, enabled=True, confirm=self.confirm)
        self.profile = ProfileController(self.memory, enabled=True)
        self.assertEqual(self.profile.set("tone", "friendly", typed=True), "completed")
        self.confirm.reset_mock()

    def other(self):
        return MemoryController(self.path, enabled=True, confirm=lambda _: True)

    def race(self, operation, change):
        real = self.memory
        def execute(op, **kwargs):
            if op == operation:
                change(self.other())
            return real.execute(op, **kwargs)
        mock = Mock()
        mock.execute.side_effect = execute
        return ProfileController(mock, enabled=True)

    def test_update_between_validation_and_prompt(self):
        def change(other):
            other.execute("update", key="profile.tone", value="witty", typed=True)
        p = self.race("update", change)
        self.assertEqual(p.set("tone", "professional", typed=True), "conflict")
        self.confirm.assert_not_called()
        self.assertEqual(self.profile.snapshot(typed=True).profile.tone, "witty")

    def test_kind_change_before_reset(self):
        def change(other):
            other.execute("update", key="profile.tone", value="fact", kind="fact", typed=True)
        p = self.race("forget", change)
        self.assertEqual(p.reset("tone", typed=True), "conflict")
        self.confirm.assert_not_called()
        self.assertEqual(self.memory.execute("recall", key="profile.tone", typed=True).records[0].kind, "fact")

    def test_delete_recreate_same_value(self):
        def change(other):
            other.execute("forget", key="profile.tone", typed=True)
            other.execute("remember", key="profile.tone", value="friendly", kind="preference", typed=True)
        self.assertEqual(self.race("update", change).set("tone", "witty", typed=True), "conflict")
        self.confirm.assert_not_called()

    def test_deleted_before_prompt(self):
        def change(other):
            other.execute("forget", key="profile.tone", typed=True)
        self.assertEqual(self.race("forget", change).reset("tone", typed=True), "conflict")
        self.confirm.assert_not_called()

    def test_change_during_confirmation(self):
        def confirm(_):
            self.other().execute("update", key="profile.tone", value="witty", typed=True)
            return True
        p = ProfileController(MemoryController(self.path, enabled=True, confirm=confirm), enabled=True)
        self.assertEqual(p.set("tone", "professional", typed=True), "conflict")
        self.assertEqual(self.profile.snapshot(typed=True).profile.tone, "witty")

    def test_wrong_snapshot_rejected(self):
        row = self.memory.execute("recall", key="profile.tone", typed=True).records[0]
        result = self.memory.execute("update", key="profile.tone", value="witty", typed=True,
                                     expected_record=replace(row, key="profile.language"))
        self.assertEqual(result.status, "conflict")
        self.confirm.assert_not_called()

    def test_guard_not_permitted_for_reads(self):
        row = self.memory.execute("recall", key="profile.tone", typed=True).records[0]
        self.assertEqual(self.memory.execute("recall", key=row.key, typed=True, expected_record=row).status, "rejected")

    def test_guard_requires_record(self):
        self.assertEqual(self.memory.execute("forget", key="profile.tone", typed=True, expected_record=True).status, "rejected")
        self.confirm.assert_not_called()

    def test_mismatched_provider_key(self):
        row = self.memory.execute("recall", key="profile.tone", typed=True).records[0]
        provider = Mock()
        provider.execute.return_value = MemoryResult("completed", (replace(row, key="profile.language"),))
        p = ProfileController(provider, enabled=True)
        self.assertEqual(p.set("tone", "witty", typed=True), "conflict")
        self.assertEqual(p.reset("tone", typed=True), "conflict")
        self.assertEqual(provider.execute.call_count, 2)


class TestContextHardening(unittest.TestCase):
    def test_duplicate_order_independent(self):
        row = MemoryRecord("context.coding.language", "Python", "fact", "now", "now", 1, "0"*32)
        for invalid in (replace(row, value="x"*161), replace(row, kind="secret"), replace(row, value="password")):
            for rows in ((invalid,row),(row,invalid),(row,row)):
                with self.subTest(rows=rows):
                    provider = Mock()
                    provider.recall_many.return_value = MemoryResult("completed", rows)
                    self.assertEqual(ContextRetriever(provider,enabled=True).retrieve("my coding language",typed=True).status,"not_found")

    def test_optout_variants_without_io(self):
        provider = Mock()
        r = ContextRetriever(provider,enabled=True)
        for text in ("my coding, don’t use memory", "my coding without   memory", "my coding without using memory",
                     "my coding do not retrieve memory", "my coding don't recall memory"):
            with self.subTest(text=text):
                self.assertEqual(r.retrieve(text,typed=True).status,"suppressed")
        provider.recall_many.assert_not_called()

    def test_no_context_from_nonpersonal_query(self):
        self.assertEqual(plan_context("explain Python").status,"no_match")

    def test_explicit_scope_unchanged(self):
        self.assertEqual(plan_context("my study subject").keys,("context.study.subject",))

    def test_retrieval_does_not_interpret_value(self):
        row = MemoryRecord("context.coding.goal","open chrome","fact","now","now",1,"0"*32)
        provider = Mock()
        provider.recall_many.return_value = MemoryResult("completed",(row,))
        r = ContextRetriever(provider,enabled=True).retrieve("my coding goal",typed=True)
        self.assertEqual(r.items[0].value,"open chrome")
        self.assertEqual(provider.recall_many.call_count,1)


class TestCommunicationHardening(unittest.TestCase):
    def setUp(self):
        temp=TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.memory=MemoryController(Path(temp.name)/"memory.db",enabled=True,confirm=lambda _: True)
        self.profile=ProfileController(self.memory,enabled=True)
        self.handler=PersonalizationHandler(self.profile,ContextRetriever(self.memory,enabled=True))

    def test_adaptive_hindi(self):
        self.profile.set("language","adaptive",typed=True)
        result=self.handler.handle("नमस्ते",typed=True)
        self.assertIsInstance(result,LocalSpeechResponse)
        self.assertIn("बताइए",result)

    def test_adaptive_hinglish(self):
        self.profile.set("language","adaptive",typed=True)
        self.assertIn("Bataiye",self.handler.handle("namaste",typed=True))

    def test_explicit_language_overrides_hint(self):
        self.profile.set("language","english",typed=True)
        self.assertIn("How may I help",self.handler.handle("नमस्ते",typed=True))

    def test_non_ascii_whitespace_rejected(self):
        for text in ("\u00a0hello","show\u00a0profile","hello\u2003","set profile tone to friendly\u00a0"):
            with self.subTest(text=text):
                self.assertIn("Invalid",self.handler.handle(text,typed=True))

    def test_profile_reopen(self):
        self.profile.set("tone","friendly",typed=True)
        reopened=ProfileController(MemoryController(self.memory._path,enabled=True),enabled=True)
        self.assertEqual(reopened.snapshot(typed=True).profile.tone,"friendly")

    def test_concurrent_banter_only_once(self):
        profile=UserProfile(tone="friendly",relationship="executive",humor="adaptive")
        engine=PersonalityEngine(clock=lambda: 100)
        barrier=Barrier(8)
        def compose(_):
            barrier.wait(timeout=5)
            return engine.compose("Base",profile,Situation(kind="casual")).humor_used
        with ThreadPoolExecutor(max_workers=8) as pool:
            self.assertEqual(sum(pool.map(compose,range(8))),1)

    def test_security_content_exact_across_profiles(self):
        base="Confirm operation. Type YES to continue."
        for tone in ("friendly","professional","witty","analytical"):
            for kind in ("permission","warning","critical"):
                p=UserProfile(tone=tone,relationship="executive",humor="medium")
                r=PersonalityEngine().compose(base,p,Situation(kind=kind))
                self.assertEqual(r.text,base)
                self.assertFalse(r.humor_used)

    def test_context_result_marked_local(self):
        self.memory.execute("remember",key="context.coding.goal",value="open chrome",typed=True)
        result=self.handler.handle("personal context my coding goal",typed=True)
        self.assertIsInstance(result,MemoryResponse)
        self.assertIn("open chrome",result)
