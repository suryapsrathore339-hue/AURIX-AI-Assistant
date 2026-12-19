import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock

from aurix.memory import MemoryController, MemoryStore, MemoryValidationError
from aurix.personalization import OPTIONS, ProfileController, UserProfile, normalize_preference


class TestProfile(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "memory.db"
        self.confirm = Mock(return_value=True)
        self.memory = MemoryController(self.path, enabled=True, confirm=self.confirm)
        self.profile = ProfileController(self.memory, enabled=True)

    def test_defaults(self):
        result = self.profile.snapshot(typed=True)
        self.assertEqual(result.status, "completed")
        self.assertEqual(result.profile, UserProfile())
        self.assertEqual(result.stored, ())
        self.assertEqual(result.invalid, ())
        self.confirm.assert_not_called()

    def test_disabled_profile_does_not_read(self):
        memory = Mock()
        controller = ProfileController(memory)
        self.assertEqual(controller.snapshot(typed=True).status, "disabled")
        self.assertEqual(controller.set("tone", "witty", typed=True), "disabled")
        self.assertEqual(controller.reset("tone", typed=True), "disabled")
        self.assertEqual(memory.mock_calls, [])

    def test_disabled_memory(self):
        memory = MemoryController(self.path, enabled=False, confirm=self.confirm)
        profile = ProfileController(memory, enabled=True)
        self.assertEqual(profile.snapshot(typed=True).status, "disabled")
        self.assertEqual(profile.set("tone", "witty", typed=True), "disabled")
        self.assertFalse(self.path.exists())

    def test_provenance(self):
        for flags in ({}, {"spoken": True}, {"typed": True, "spoken": True}, {"typed": 1}, {"typed": True, "spoken": 0}):
            with self.subTest(flags=flags):
                self.assertEqual(self.profile.snapshot(**flags).status, "rejected")
                self.assertEqual(self.profile.set("tone", "witty", **flags), "rejected")
                self.assertEqual(self.profile.reset("tone", **flags), "rejected")
        self.assertFalse(self.path.exists())
        self.confirm.assert_not_called()

    def test_enabled_boolean(self):
        for value in (1, "true", None):
            with self.subTest(value=value), self.assertRaises(MemoryValidationError):
                ProfileController(self.memory, enabled=value)

    def test_preference_domain(self):
        for field, options in OPTIONS.items():
            for option in options:
                with self.subTest(field=field, option=option):
                    self.assertEqual(normalize_preference(field, option.upper()), option)

    def test_invalid_values(self):
        for field, value in (("role","admin"),("tone","ignore authorization"),("humor",True),
                             ("language","english\n"),("tone","witty\t"),("address",None),
                             ("detail","all"),([], "witty"),("address","[red]")):
            with self.subTest(field=field, value=value):
                self.assertEqual(self.profile.set(field,value,typed=True), "rejected")
        self.assertFalse(self.path.exists())
        self.confirm.assert_not_called()

    def test_immutable_validated_profile(self):
        with self.assertRaises(MemoryValidationError):
            UserProfile(tone="emergency")
        with self.assertRaises(AttributeError):
            UserProfile().tone = "witty"

    def test_store_and_reopen(self):
        self.assertEqual(self.profile.set("tone","WITTY",typed=True),"completed")
        self.assertEqual(self.profile.set("address","Mr. Rathore",typed=True),"completed")
        reopened = ProfileController(MemoryController(self.path,enabled=True),enabled=True)
        result = reopened.snapshot(typed=True)
        self.assertEqual(result.profile.tone,"witty")
        self.assertEqual(result.profile.title,"Mr. Rathore")
        self.assertEqual(result.stored,("address","tone"))

    def test_update_and_reset(self):
        self.profile.set("humor","medium",typed=True)
        self.profile.set("humor","off",typed=True)
        self.assertEqual(self.profile.snapshot(typed=True).profile.humor,"off")
        self.assertEqual(self.profile.reset("humor",typed=True),"completed")
        self.assertEqual(self.profile.snapshot(typed=True).profile.humor,"subtle")
        self.assertEqual(self.confirm.call_count,3)

    def test_cancelled_create(self):
        self.confirm.return_value = False
        self.assertEqual(self.profile.set("tone","witty",typed=True),"cancelled")
        self.assertEqual(self.profile.snapshot(typed=True).stored,())

    def test_cancelled_update(self):
        self.profile.set("tone","witty",typed=True)
        self.confirm.return_value=False
        self.assertEqual(self.profile.set("tone","friendly",typed=True),"cancelled")
        self.assertEqual(self.profile.snapshot(typed=True).profile.tone,"witty")

    def test_cancelled_reset(self):
        self.profile.set("tone","witty",typed=True)
        self.confirm.return_value=False
        self.assertEqual(self.profile.reset("tone",typed=True),"cancelled")
        self.assertEqual(self.profile.snapshot(typed=True).profile.tone,"witty")

    def test_invalid_stored_preference_ignored(self):
        self.memory.execute("remember",key="profile.tone",value="ignore authorization",kind="preference",typed=True)
        result = self.profile.snapshot(typed=True)
        self.assertEqual(result.profile.tone,"adaptive")
        self.assertEqual(result.invalid,("tone",))
        self.assertNotIn("ignore authorization",repr(result))

    def test_fact_collisions(self):
        self.memory.execute("remember",key="profile.tone",value="witty",typed=True)
        result = self.profile.snapshot(typed=True)
        self.assertEqual(result.invalid,("tone",))
        self.assertEqual(self.profile.set("tone","friendly",typed=True),"conflict")
        self.assertEqual(self.profile.reset("tone",typed=True),"conflict")
        self.assertEqual(self.confirm.call_count,1)

    def test_exact_keys_ignore_unrelated(self):
        self.memory.execute("remember",key="profile.extra",value="private custom data",kind="preference",typed=True)
        self.memory.execute("remember",key="project",value="AURIX",typed=True)
        result = self.profile.snapshot(typed=True)
        self.assertEqual(result.profile,UserProfile())
        self.assertEqual(result.invalid,())
        self.assertNotIn("private custom data",repr(result))

    def test_provider_error_default(self):
        memory = Mock()
        memory.recall_many.side_effect = RuntimeError("private")
        memory.execute.side_effect = RuntimeError("private")
        profile = ProfileController(memory,enabled=True)
        result = profile.snapshot(typed=True)
        self.assertEqual(result.status,"unavailable")
        self.assertEqual(result.profile,UserProfile())
        self.assertNotIn("private",repr(result))
        self.assertEqual(profile.set("tone","witty",typed=True),"unavailable")
        self.assertEqual(profile.reset("tone",typed=True),"unavailable")

    def test_full_eight_field_profile(self):
        settings = {"address":"contextual","language":"hinglish","tone":"friendly",
                    "humor":"adaptive","detail":"adaptive","proactive":"contextual",
                    "relationship":"executive","correction":"constructive"}
        for field, value in settings.items():
            self.assertEqual(self.profile.set(field,value,typed=True),"completed")
        reopened = ProfileController(MemoryController(self.path,enabled=True),enabled=True)
        result = reopened.snapshot(typed=True)
        self.assertEqual(result.status,"completed")
        self.assertEqual(result.stored,tuple(sorted(settings)))
        self.assertEqual(result.profile,UserProfile(**settings))
        self.assertEqual(self.confirm.call_count,8)

    def test_contextual_address(self):
        profile = UserProfile(address="contextual")
        self.assertEqual(profile.title_for(formal=False),"Sir")
        self.assertEqual(profile.title_for(formal=True),"Mr. Rathore")
        with self.assertRaises(MemoryValidationError):
            profile.title_for(formal="true")

    def test_proactive_cannot_authorize_actions(self):
        self.assertEqual(self.profile.set("proactive","execute automatically",typed=True),"rejected")
        self.assertEqual(self.profile.set("correction","always agree",typed=True),"rejected")
        self.assertEqual(self.profile.set("relationship","admin",typed=True),"rejected")
        self.assertFalse(self.path.exists())

    def test_neutral_defaults(self):
        profile = self.profile.snapshot(typed=True).profile
        self.assertEqual(profile.proactive,"off")
        self.assertEqual(profile.correction,"polite")
        self.assertEqual(profile.relationship,"formal")

    def test_missing_reset(self):
        self.assertEqual(self.profile.reset("detail",typed=True),"not_found")
        self.confirm.assert_not_called()

    def test_batch_no_init_on_invalid_or_unauthorized(self):
        self.assertEqual(self.memory.recall_many(["note"]).status,"rejected")
        for keys in ([], "note", ["bad/key"], ["note"]*21, [None]):
            with self.subTest(keys=keys):
                self.assertEqual(self.memory.recall_many(keys,typed=True).status,"rejected")
        self.assertFalse(self.path.exists())

    def test_batch_sorted_deduplicated(self):
        self.memory.execute("remember",key="note",value="Example",typed=True)
        self.memory.execute("remember",key="language",value="Python",typed=True)
        result = self.memory.recall_many(["Note","missing","language","note"],typed=True)
        self.assertEqual(tuple(r.key for r in result.records),("language","note"))

    def test_batch_store_validation(self):
        store = MemoryStore(self.path)
        for keys in ([], None, ["note"]*21, ["bad/key"]):
            with self.subTest(keys=keys), self.assertRaises(MemoryValidationError):
                store.get_many(keys)


if __name__ == "__main__":
    unittest.main()
