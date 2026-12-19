"""Run in the full AURIX repository; requires its existing dependencies."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch
from contextlib import redirect_stdout
from io import StringIO
from types import SimpleNamespace

from aurix.config import Config
from aurix.core.assistant import Aurix
from aurix.core.exceptions import ConfigurationError
from aurix.handlers.memory import MemoryResponse
from aurix.handlers.personalization import PersonalizationHandler
from aurix.memory import MemoryController
from aurix.personalization import ProfileController, ContextRetriever


class TestPersonalizationIntegration(unittest.TestCase):
    def setUp(self):
        temp=TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path=Path(temp.name)/"memory.db"
        self.memory=MemoryController(self.path,enabled=True,confirm=lambda _:True)
        self.handler=PersonalizationHandler(ProfileController(self.memory,enabled=True),
                                           ContextRetriever(self.memory,enabled=True))
        self.aurix=Aurix(personalization=self.handler)

    def test_typed_profile_bypasses_router(self):
        with patch.object(self.aurix.intelligence,"route",side_effect=AssertionError("routing not permitted")):
            result=self.aurix.process_command("set profile language to hinglish",typed=True)
            self.assertIsInstance(result,MemoryResponse)
            self.assertIn("saved",result)
            self.assertIn("Namaste",self.aurix.process_command("hello",typed=True))

    def test_reserved_disabled_no_fallback(self):
        assistant=Aurix()
        with patch.object(assistant.intelligence,"route",side_effect=AssertionError("unexpected route")):
            self.assertIn("disabled",assistant.process_command("show profile",typed=True))

    def test_denied_voice_no_fallback(self):
        with patch.object(self.aurix.intelligence,"route",side_effect=AssertionError("unexpected route")):
            self.assertIn("denied",self.aurix.process_command("personal context my coding",spoken=True))
        self.assertFalse(self.path.exists())

    def test_clears_context(self):
        with patch.object(self.aurix,"clear_context") as clear:
            self.aurix.process_command("profile status",typed=True)
        clear.assert_called_once()

    def test_version_legacy(self):
        self.assertTrue(self.aurix.process_command("version",typed=True).startswith("AURIX version"))

    def test_help(self):
        self.assertIn("set profile FIELD",self.aurix.get_help())

    def test_raw_controls(self):
        self.assertIn("Invalid",self.aurix.process_command("set profile tone to witty\t",typed=True))
        self.assertFalse(self.path.exists())

    def test_default_config_off(self):
        self.assertIs(Config().personalization_enabled,False)
        self.assertIs(Config().personal_context_enabled,False)

    def test_env(self):
        with patch.dict("os.environ",{"AURIX_PERSONALIZATION_ENABLED":"true","AURIX_PERSONAL_CONTEXT_ENABLED":"true"}):
            config=Config.from_env()
            self.assertIs(config.personalization_enabled,True)
            self.assertIs(config.personal_context_enabled,True)

    def test_strict_bools(self):
        for kwargs in ({"personalization_enabled":1},{"personal_context_enabled":"true"}):
            with self.subTest(kwargs=kwargs),self.assertRaises(ConfigurationError):
                Config(**kwargs)

    def test_text_only_render(self):
        from main import present_answer
        response=Mock()
        console=Mock()
        answer=self.aurix.process_command("show profile",typed=True)
        present_answer(answer,response,console)
        response.respond.assert_not_called()
        self.assertIn("Communication profile",console.print.call_args.args[0].plain)

    def test_wake_reserved_not_echoed(self):
        from aurix.conversation.controller import ConversationController
        from aurix.conversation.states import ConversationState
        assistant=Mock()
        voice=Mock()
        voice.listen.return_value=SimpleNamespace(text="personal context my coding language",has_text=True,is_silent=False)
        voice.normalize_text.return_value="personal context my coding language"
        response=Mock()
        conversation=ConversationController(assistant,voice,response,detector=Mock())
        conversation._active=True
        conversation._transition(ConversationState.STANDBY)
        output=StringIO()
        with redirect_stdout(output):
            conversation.handle_conversation()
        assistant.process_command.assert_not_called()
        self.assertNotIn("my coding language",output.getvalue())
        self.assertIn("Type personalization commands explicitly",output.getvalue())


if __name__=="__main__":
    unittest.main()
