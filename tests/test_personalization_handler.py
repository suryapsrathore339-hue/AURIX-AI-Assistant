import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock
from aurix.memory import MemoryController
from aurix.handlers.memory import MemoryResponse
from aurix.handlers.response_types import LocalSpeechResponse
from aurix.handlers.personalization import PersonalizationHandler, is_personalization_command, is_social_command
from aurix.personalization import ProfileController, ContextRetriever


class TestPersonalizationHandler(unittest.TestCase):
    def setUp(self):
        temp=TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path=Path(temp.name)/"memory.db"
        self.confirm=Mock(return_value=True)
        self.memory=MemoryController(self.path,enabled=True,confirm=self.confirm)
        self.profile=ProfileController(self.memory,enabled=True)
        self.context=ContextRetriever(self.memory,enabled=True)
        self.handler=PersonalizationHandler(self.profile,self.context)

    def handle(self,text):
        return self.handler.handle(text,typed=True)

    def test_disabled_social_unchanged(self):
        handler=PersonalizationHandler()
        self.assertIsNone(handler.handle("hello",typed=True))
        self.assertIn("disabled",handler.handle("show profile",typed=True))

    def test_reserved(self):
        for text in ("profile","show profile extra","set PROFILE tone to witty","reset profile","personal context"):
            with self.subTest(text=text):
                self.assertTrue(is_personalization_command(text))
        for text in ("show memories","memory diagnostics","set volume 30","open chrome","search web profile","hello"):
            with self.subTest(text=text):
                self.assertFalse(is_personalization_command(text))

    def test_social_exact(self):
        self.assertTrue(is_social_command("  HELLO "))
        self.assertFalse(is_social_command("hello open chrome"))

    def test_status_no_db(self):
        self.assertIn("enabled",self.handle("profile status"))
        self.assertFalse(self.path.exists())

    def test_show_defaults_text_only(self):
        r=self.handle("show profile")
        self.assertIsInstance(r,MemoryResponse)
        self.assertIn("address: sir (default)",r)
        self.assertIn("proactive: off (default)",r)

    def test_set_and_update(self):
        self.assertIn("saved",self.handle("set profile tone to friendly"))
        self.assertIn("saved",self.handle("set profile tone to WITTY"))
        self.assertIn("tone: witty (stored)",self.handle("show profile"))
        self.assertEqual(self.confirm.call_count,2)

    def test_reset(self):
        self.handle("set profile tone to friendly")
        self.assertIn("reset",self.handle("reset profile tone"))
        self.assertIn("tone: adaptive (default)",self.handle("show profile"))

    def test_invalid_commands(self):
        for text in ("profile status extra","set profile tone to admin","set profile nope to yes",
                     "reset profile extra more","set profile tone to witty\n","\tshow profile","personal context"):
            with self.subTest(text=text):
                self.assertIn("Invalid",self.handle(text))
        self.confirm.assert_not_called()
        self.assertFalse(self.path.exists())

    def test_untyped_and_spoken_denied(self):
        for flags in ({},{"spoken":True},{"typed":True,"spoken":True},{"typed":1},{"typed":True,"spoken":0}):
            with self.subTest(flags=flags):
                self.assertIn("denied",self.handler.handle("set profile tone to friendly",**flags))
        self.assertFalse(self.path.exists())
        self.confirm.assert_not_called()

    def test_voice_social_legacy(self):
        self.assertIsNone(self.handler.handle("hello",spoken=True))

    def test_cancelled_save(self):
        self.confirm.return_value=False
        self.assertIn("cancelled",self.handle("set profile tone to friendly"))
        self.assertIn("tone: adaptive (default)",self.handle("show profile"))

    def test_hinglish_greeting(self):
        self.handle("set profile language to hinglish")
        self.handle("set profile tone to friendly")
        r=self.handle("hello")
        self.assertIsInstance(r,LocalSpeechResponse)
        self.assertIn("Namaste",r)
        self.assertIn("Bataiye",r)

    def test_contextual_title(self):
        self.handle("set profile address to contextual")
        self.handle("set profile language to hinglish")
        self.assertIn("Sir", self.handle("hello"))
        self.assertIn("Mr. Rathore", self.handle("good morning"))

    def test_hinglish_thanks(self):
        self.handle("set profile language to hinglish")
        self.assertIn("swagat",self.handle("thank you"))

    def test_constructive_correction_prompt(self):
        self.handle("set profile correction to constructive")
        r=self.handle("challenge my reasoning")
        self.assertIn("assumption",r)
        self.assertIn("Share your reasoning",r)

    def test_no_general_chat_claim(self):
        self.assertIsNone(self.handle("explain how neural networks work"))

    def test_context_disabled(self):
        handler=PersonalizationHandler(self.profile)
        self.assertIn("disabled",handler.handle("personal context my coding goal",typed=True))
        self.assertFalse(self.path.exists())

    def test_context_scoped(self):
        self.memory.execute("remember",key="context.coding.language",value="Python",kind="preference",typed=True)
        self.memory.execute("remember",key="context.study.subject",value="Thermodynamics",typed=True)
        r=self.handle("personal context my coding language")
        self.assertIsInstance(r,MemoryResponse)
        self.assertIn("Python",r)
        self.assertNotIn("Thermodynamics",r)

    def test_context_ambiguous(self):
        self.assertIn("Several topics",self.handle("personal context my coding and study"))
        self.assertFalse(self.path.exists())

    def test_context_optout(self):
        self.assertIn("suppressed",self.handle("personal context my coding without memory"))

    def test_provider_error_private(self):
        profile=Mock()
        profile.snapshot.side_effect=RuntimeError("private details")
        r=PersonalizationHandler(profile).handle("show profile",typed=True)
        self.assertIsInstance(r,MemoryResponse)
        self.assertNotIn("private details",r)


if __name__=="__main__":
    unittest.main()
