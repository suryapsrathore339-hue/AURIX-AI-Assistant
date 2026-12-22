"""Run against the full AURIX checkout."""
import unittest
from dataclasses import replace
from unittest.mock import Mock, patch
from aurix.core.assistant import Aurix
from aurix.config import config
from aurix.handlers.response_types import LocalSpeechResponse

class ExecutiveIntegrationTests(unittest.TestCase):
    def test_enabled_diagnostics(self):
        ctrl = Mock()
        ctrl.handle.return_value = LocalSpeechResponse("fixture")
        bot = Aurix(executive=ctrl)
        with patch("aurix.core.assistant.config", replace(config, executive_enabled=True, executive_model_planning_enabled=False)):
            answer = bot.process_command("/diagnose performance", typed=True)
            self.assertEqual(answer,"fixture")
            ctrl.handle.assert_called_once_with("/diagnose performance", typed=True, spoken=False, use_model=False)
        self.assertIsInstance(answer, LocalSpeechResponse)

    def test_disabled_explicit(self):
        ctrl = Mock()
        bot = Aurix(executive=ctrl)
        with patch("aurix.core.assistant.config", replace(config, executive_enabled=False)):
            self.assertIn("disabled",bot.process_command("/diagnose cpu",typed=True))
        ctrl.handle.assert_not_called()

    def test_voice_blocked(self):
        ctrl = Mock()
        bot = Aurix(executive=ctrl)
        with patch("aurix.core.assistant.config", replace(config, executive_enabled=True)):
            self.assertIn("type",bot.process_command("/diagnose cpu",spoken=True))
        ctrl.handle.assert_not_called()

    def test_native_route_preserved(self):
        ctrl = Mock()
        bot = Aurix(executive=ctrl)
        with patch("aurix.core.assistant.config", replace(config, executive_enabled=True)):
            answer=bot.process_command("version",typed=True)
            self.assertIn(config.version,answer)
        ctrl.handle.assert_not_called()

    def test_model_flag_requires_generative_opt_in(self):
        ctrl = Mock()
        ctrl.handle.return_value = "fixture"
        bot = Aurix(executive=ctrl)
        with patch("aurix.core.assistant.config", replace(config, executive_enabled=True, executive_model_planning_enabled=True, generative_enabled=False)):
            bot.process_command("Why is my laptop slow?",typed=True)
        ctrl.handle.assert_called_once_with("Why is my laptop slow?",typed=True,spoken=False,use_model=False)
