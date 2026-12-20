"""Speech provenance and privacy regression tests (no audio/network I/O)."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock

from aurix.core.exceptions import SpeechSynthesisError
from aurix.handlers.memory import MemoryHandler, MemoryResponse
from aurix.handlers.personalization import PersonalizationHandler
from aurix.handlers.response_types import LocalSpeechResponse
from aurix.memory import MemoryController
from aurix.personalization import ContextRetriever, ProfileController
from aurix.tts.controller import ResponseController
from aurix.tts.manager import TTSManager


class TestTypedSpeechRouting(unittest.TestCase):
    def setUp(self):
        self.online = Mock()
        self.offline = Mock()
        self.manager = TTSManager(online=self.online, offline=self.offline,
                                  enabled=True, online_enabled=True, fallback_enabled=True)
        self.console = Mock()
        self.response = ResponseController(self.console, self.manager)

    def test_local_response_forces_offline(self):
        result = self.response.respond(LocalSpeechResponse("Namaste, Sir."), sensitive=False)
        self.assertIs(result, self.offline.speak.return_value)
        self.offline.speak.assert_called_once_with("Namaste, Sir.", "en")
        self.online.speak.assert_not_called()
        self.console.print.assert_called_once()

    def test_private_response_never_speaks(self):
        self.assertIsNone(self.response.respond(MemoryResponse("Synthetic context"), sensitive=False))
        self.offline.speak.assert_not_called()
        self.online.speak.assert_not_called()
        self.assertIn("Synthetic context", self.console.print.call_args.args[0].plain)

    def test_controller_forces_sensitive_even_with_mock_manager(self):
        tts=Mock()
        ResponseController(self.console,tts).respond(LocalSpeechResponse("Hello"),sensitive=False)
        tts.speak.assert_called_once_with(text=LocalSpeechResponse("Hello"),language=None,sensitive=True)

    def test_controller_blocks_private_before_mock_manager(self):
        tts=Mock()
        ResponseController(self.console,tts).respond(MemoryResponse("Synthetic private"))
        tts.speak.assert_not_called()

    def test_direct_manager_blocks_private_and_resets_last_result(self):
        self.manager.speak("Safe text")
        self.online.reset_mock()
        self.assertIsNone(self.manager.speak(MemoryResponse("Synthetic private"),sensitive=False))
        self.assertIsNone(self.manager.last_result)
        self.online.speak.assert_not_called()
        self.offline.speak.assert_not_called()

    def test_direct_manager_forces_offline(self):
        self.manager.speak(LocalSpeechResponse("   Hello   "),sensitive=False)
        self.online.speak.assert_not_called()
        self.offline.speak.assert_called_once_with("Hello","en")

    def test_offline_failure_never_falls_back_online(self):
        self.offline.speak.side_effect=SpeechSynthesisError("synthetic failure")
        self.assertIsNone(self.response.respond(LocalSpeechResponse("Hello"),sensitive=False))
        self.online.speak.assert_not_called()
        self.console.print.assert_called_once()

    def test_no_online_even_when_fallback_disabled(self):
        self.manager.fallback_enabled=False
        self.manager.speak(LocalSpeechResponse("Hello"),sensitive=False)
        self.offline.speak.assert_called_once()
        self.online.speak.assert_not_called()

    def test_disabled_tts_preserves_text(self):
        self.manager.disable()
        self.assertIsNone(self.response.respond(LocalSpeechResponse("Hello")))
        self.offline.speak.assert_not_called()
        self.online.speak.assert_not_called()
        self.console.print.assert_called_once()

    def test_speak_false(self):
        self.response.respond(LocalSpeechResponse("Hello"),speak=False)
        self.online.speak.assert_not_called()
        self.offline.speak.assert_not_called()
        self.console.print.assert_called_once()

    def test_legacy_online_unchanged(self):
        self.response.respond("Ordinary public response",sensitive=False)
        self.online.speak.assert_called_once_with("Ordinary public response","en")
        self.offline.speak.assert_not_called()

    def test_legacy_sensitive_unchanged(self):
        self.response.respond("Ordinary system response",sensitive=True)
        self.offline.speak.assert_called_once_with("Ordinary system response","en")
        self.online.speak.assert_not_called()

    def test_hindi_language_detection(self):
        self.manager.speak(LocalSpeechResponse("नमस्ते"),sensitive=False)
        self.offline.speak.assert_called_once_with("नमस्ते","hi")

    def test_repeated_offline_social(self):
        for _ in range(10):
            self.response.respond(LocalSpeechResponse("Hello"),sensitive=False)
        self.assertEqual(self.offline.speak.call_count,10)
        self.online.speak.assert_not_called()

    def test_private_marker_subclass_remains_private(self):
        class DerivedPrivate(MemoryResponse):
            pass
        self.response.respond(DerivedPrivate("Synthetic private"),sensitive=False)
        self.manager.speak(DerivedPrivate("Synthetic private"),sensitive=False)
        self.offline.speak.assert_not_called()
        self.online.speak.assert_not_called()


class TestSocialProvenance(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.memory=MemoryController(Path(tmp.name)/"memory.db",enabled=True,confirm=lambda _: True)
        self.profile=ProfileController(self.memory,enabled=True)
        self.context=ContextRetriever(self.memory,enabled=True)
        self.handler=PersonalizationHandler(self.profile,self.context)
        self.profile.set("language","hinglish",typed=True)

    def test_only_supported_social_templates_marked(self):
        for text in ("hello","good morning","how are you","thank you","challenge my reasoning","namaste"):
            with self.subTest(text=text):
                self.assertIs(type(self.handler.handle(text,typed=True)),LocalSpeechResponse)

    def test_management_responses_remain_private(self):
        for text in ("profile status","show profile","set profile tone to friendly",
                     "reset profile tone","set profile tone to invalid","personal context my coding without memory"):
            with self.subTest(text=text):
                self.assertIs(type(self.handler.handle(text,typed=True)),MemoryResponse)

    def test_context_value_cannot_upgrade_speech_permission(self):
        self.memory.execute("remember",key="context.coding.goal",value="hello",typed=True)
        answer=self.handler.handle("personal context my coding goal",typed=True)
        self.assertIs(type(answer),MemoryResponse)
        self.assertIn("hello",answer)
        online,offline=Mock(),Mock()
        TTSManager(online=online,offline=offline,enabled=True,online_enabled=True).speak(answer)
        offline.speak.assert_not_called()
        online.speak.assert_not_called()

    def test_generic_memory_remains_private(self):
        answer=MemoryHandler(self.memory).handle("recall profile.language",typed=True)
        self.assertIs(type(answer),MemoryResponse)

    def test_failed_profile_snapshot_is_private(self):
        broken=Mock()
        broken.snapshot.side_effect=RuntimeError("private diagnostic")
        answer=PersonalizationHandler(broken).handle("hello",typed=True)
        self.assertIs(type(answer),MemoryResponse)
        self.assertNotIn("private diagnostic",answer)

    def test_disabled_and_spoken_legacy_paths(self):
        self.assertIsNone(PersonalizationHandler().handle("hello",typed=True))
        self.assertIsNone(self.handler.handle("hello",spoken=True))
        self.assertIs(type(self.handler.handle("show profile",spoken=True)),MemoryResponse)

    def test_unknown_request_does_not_gain_speech_marker(self):
        self.assertIsNone(self.handler.handle("hello open chrome",typed=True))


class TestMainSpeechRouting(unittest.TestCase):
    """Full repository integration: production main entry point required."""
    def test_social_marker_passes_through_main(self):
        from main import present_answer
        controller, console = Mock(),Mock()
        answer=LocalSpeechResponse("Namaste, Sir.")
        present_answer(answer,controller,console)
        controller.respond.assert_called_once_with(answer,sensitive=True)
        console.print.assert_not_called()

    def test_private_marker_still_bypasses_main_tts(self):
        from main import present_answer
        controller, console = Mock(),Mock()
        present_answer(MemoryResponse("Synthetic profile"),controller,console)
        controller.respond.assert_not_called()
        console.print.assert_called_once()
