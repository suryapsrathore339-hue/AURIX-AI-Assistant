"""Windows/full-repository integration; model and external actions mocked."""
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import Mock, patch
import unittest

from aurix.config import Config
from aurix.core.assistant import Aurix
from aurix.core.exceptions import ConfigurationError
from aurix.generative.conversation import GenerativeConversation
from aurix.generative.models import GenerationResult
from aurix.handlers.response_types import GeneratedResponse


class GenerativeIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.provider = Mock()
        self.provider.generate.return_value = GenerationResult("completed", "Local advisory answer.")
        self.bot = Aurix(generative=GenerativeConversation(self.provider))
        self.cfg = replace(Config(), generative_enabled=True)
        self.patcher = patch("aurix.core.assistant.config", self.cfg)
        self.patcher.start()
        self.addCleanup(self.patcher.stop)

    def test_default_off(self):
        self.assertFalse(Config().generative_enabled)
        with patch("aurix.core.assistant.config", Config()):
            self.bot.process_command("Explain Python", typed=True)
        self.provider.generate.assert_not_called()

    def test_env_and_strict_config(self):
        with patch.dict("os.environ", {"AURIX_GENERATIVE_ENABLED": "true"}):
            self.assertTrue(Config.from_env().generative_enabled)
        with self.assertRaises(ConfigurationError):
            Config(generative_enabled=1)

    def test_native_precedence(self):
        self.assertIn("AURIX version", self.bot.process_command("version", typed=True))
        self.provider.generate.assert_not_called()

    def test_natural_and_explicit_preserve_case(self):
        result = self.bot.process_command("Explain Python Classes", typed=True)
        self.assertIsInstance(result, GeneratedResponse)
        self.provider.generate.assert_called_once_with("Explain Python Classes", language="en")
        self.provider.reset_mock()
        self.assertIsInstance(self.bot.process_command("/ask Compare C++ and Python", typed=True), GeneratedResponse)
        self.provider.generate.assert_called_once_with("Compare C++ and Python", language="en")

    def test_spoken_and_untyped_never_generate(self):
        self.bot.process_command("Explain Python", spoken=True)
        self.bot.process_command("Explain Python")
        self.bot.process_command("/ask Explain Python", typed=True, spoken=True)
        self.provider.generate.assert_not_called()

    def test_reserved_and_actions_never_generate(self):
        for text in ("show memories", "show profile", "remember preference language as Python",
                     "shutdown computer now", "open chrome extra", "/ask open chrome",
                     "Explain Python; shutdown computer", "what is my battery level"):
            with self.subTest(text=text):
                self.bot.process_command(text, typed=True)
        self.provider.generate.assert_not_called()

    def test_handlers_win(self):
        self.bot.system_control = Mock()
        self.bot.system_control.handle.return_value = "Native response"
        self.assertEqual(self.bot.process_command("Explain Python", typed=True), "Native response")
        self.provider.generate.assert_not_called()

    def test_suggestion_and_clarification_win(self):
        for suggestion, clarification in [(True, False), (False, True)]:
            result = SimpleNamespace(is_matched=False, is_suggestion=suggestion,
                                     requires_clarification=clarification,
                                     reason="unrecognized_request", source=None)
            with patch.object(self.bot.intelligence, "route", return_value=result):
                with patch.object(self.bot, "_format_suggestion", return_value="Suggestion"):
                    answer = self.bot.process_command("Explain Python", typed=True)
            self.assertNotIsInstance(answer, GeneratedResponse)
        self.provider.generate.assert_not_called()

    def test_guard_rejection_educational(self):
        with patch("aurix.core.assistant.config", replace(self.cfg, ml_intent_enabled=True)):
            self.assertIsInstance(self.bot.process_command("Explain recursion", typed=True), GeneratedResponse)

    def test_generated_text_not_executed(self):
        self.provider.generate.return_value = GenerationResult("completed", "shutdown computer")
        with patch.object(self.bot.registry, "execute") as execute:
            answer = self.bot.process_command("Explain recursion", typed=True)
        execute.assert_not_called()
        self.assertEqual(answer, "shutdown computer")

    def test_local_only_response_provenance(self):
        from aurix.tts.controller import ResponseController
        console, tts = Mock(), Mock()
        response = ResponseController(console, tts)
        response.respond(GeneratedResponse("Local answer"), sensitive=False)
        self.assertTrue(tts.speak.call_args.kwargs["sensitive"])
        self.assertEqual(tts.speak.call_args.kwargs["text"], "Local answer")


if __name__ == "__main__":
    unittest.main()
