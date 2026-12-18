"""Run these tests with the complete AURIX project and its dependencies."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch
from aurix.config import Config
from aurix.core.assistant import Aurix
from aurix.handlers.memory import MemoryHandler, MemoryResponse
from aurix.memory import MemoryController
from aurix.core.exceptions import ConfigurationError

class TestMemoryIntegration(unittest.TestCase):
    def setUp(self):
        temp=TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path=Path(temp.name)/"memory.db"
        self.confirm=Mock(return_value=True)
        self.handler=MemoryHandler(MemoryController(self.path,enabled=True,confirm=self.confirm))
        self.device=Mock()
        self.device.handle.return_value=None
        self.system=Mock()
        self.system.handle.return_value=None
        self.files=Mock()
        self.files.handle.return_value=None
        self.aurix=Aurix(memory=self.handler,device_intelligence=self.device,
                         system_control=self.system,filesystem=self.files)

    def test_memory_bypasses_router(self):
        with patch.object(self.aurix.intelligence,"route",side_effect=AssertionError("routing not permitted")):
            answer=self.aurix.process_command("remember preference language as Python",typed=True)
            self.assertIsInstance(answer,MemoryResponse)
            self.assertIn("saved",answer)
            self.assertIn("Python",self.aurix.process_command("recall language",typed=True))
        for handler in (self.device,self.system,self.files):
            handler.handle.assert_not_called()

    def test_memory_clears_context(self):
        with patch.object(self.aurix,"clear_context") as clear:
            self.aurix.process_command("memory status",typed=True)
        clear.assert_called_once()

    def test_untyped_not_routed(self):
        with patch.object(self.aurix.intelligence,"route",side_effect=AssertionError("unexpected route")):
            for flags in ({},{"spoken":True},{"typed":True,"spoken":True}):
                self.assertIn("denied",self.aurix.process_command("remember key as Value",**flags))
        self.assertFalse(self.path.exists())
        self.confirm.assert_not_called()

    def test_disabled_no_fallback(self):
        assistant=Aurix()
        with patch.object(assistant.intelligence,"route",side_effect=AssertionError("unexpected route")):
            answer=assistant.process_command("remember key as Value",typed=True)
        self.assertIsInstance(answer,MemoryResponse)
        self.assertIn("disabled",answer)

    def test_malformed_no_fallback(self):
        with patch.object(self.aurix.intelligence,"route",side_effect=AssertionError("unexpected route")):
            self.assertIn("Invalid",self.aurix.process_command("remember",typed=True))
            self.assertIn("Invalid",self.aurix.process_command("remember key as "+"a"*500,typed=True))

    def test_existing_memory_diagnostics(self):
        self.system.handle.return_value="RAM diagnostics"
        result=self.aurix.process_command("memory diagnostics",typed=True)
        self.assertEqual(result,"RAM diagnostics")
        self.assertNotIsInstance(result,MemoryResponse)

    def test_existing_browser_search(self):
        self.device.handle.return_value="Browser response"
        self.assertEqual(self.aurix.process_command("search web Python",typed=True),"Browser response")

    def test_version_command(self):
        self.assertTrue(self.aurix.process_command("version",typed=True).startswith("AURIX version"))

    def test_memory_help(self):
        self.assertIn("memory status",self.aurix.get_help())

    def test_config_default_off(self):
        self.assertIs(Config().memory_enabled,False)

    def test_config_env_opt_in(self):
        with patch.dict("os.environ",{"AURIX_MEMORY_ENABLED":"true"}):
            self.assertIs(Config.from_env().memory_enabled,True)

    def test_config_strict(self):
        with self.assertRaises(ConfigurationError):
            Config(memory_enabled=1)

    def test_memory_presentation_bypasses_tts_and_response(self):
        from main import present_answer
        response=Mock()
        console=Mock()
        answer=MemoryResponse("language [preference]: Python")
        present_answer(answer,response,console)
        response.respond.assert_not_called()
        self.assertEqual(console.print.call_args.args[0].plain,"AURIX > language [preference]: Python")

    def test_normal_presentation_unchanged(self):
        from main import present_answer
        response=Mock()
        console=Mock()
        present_answer("Normal response",response,console)
        response.respond.assert_called_once_with("Normal response",sensitive=True)
        console.print.assert_not_called()

    def test_wake_voice_memory_blocked_before_dispatch(self):
        from contextlib import redirect_stdout
        from io import StringIO
        from types import SimpleNamespace
        from aurix.conversation.controller import ConversationController
        from aurix.conversation.states import ConversationState
        assistant=Mock()
        voice=Mock()
        voice.listen.return_value=SimpleNamespace(text="remember note as private demo",has_text=True,is_silent=False)
        voice.normalize_text.return_value="remember note as private demo"
        response=Mock()
        conversation=ConversationController(assistant,voice,response,detector=Mock())
        conversation._active=True
        conversation._transition(ConversationState.STANDBY)
        output=StringIO()
        with redirect_stdout(output):
            conversation.handle_conversation()
        assistant.process_command.assert_not_called()
        self.assertNotIn("private demo",output.getvalue())
        self.assertIn("Type memory commands explicitly",output.getvalue())
        self.assertEqual(response.respond.call_count,1)
