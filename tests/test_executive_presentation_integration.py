"""Full checkout tests for CLI dispatch and context isolation."""
import unittest
from dataclasses import replace
from unittest.mock import Mock, patch
from aurix.config import config
from aurix.core.assistant import Aurix
from aurix.executive.controller import ExecutiveController
from aurix.handlers.response_types import LocalSpeechResponse

class PresentationIntegrationTests(unittest.TestCase):
    def test_detailed_dispatch_and_context_clear(self):
        conversation = Mock()
        executive = Mock()
        executive.handle.return_value = LocalSpeechResponse("fixture detail")
        bot = Aurix(executive=executive, generative=conversation)
        with patch("aurix.core.assistant.config",replace(config,executive_enabled=True,
                                        executive_model_planning_enabled=False)):
            result = bot.process_command("/diagnose performance detailed",typed=True)
        self.assertEqual(result,"fixture detail")
        self.assertIsInstance(result,LocalSpeechResponse)
        executive.handle.assert_called_once_with("/diagnose performance detailed",typed=True,
                                               spoken=False,use_model=False)
        conversation.clear.assert_called()
        conversation.answer.assert_not_called()

    def test_malformed_detail_never_executes(self):
        executor=Mock()
        planner=Mock()
        bot=Aurix(executive=ExecutiveController(executor=executor,planner=planner))
        with patch("aurix.core.assistant.config",replace(config,executive_enabled=True)):
            answer=bot.process_command("/diagnose performance detailed; shutdown computer",typed=True)
        self.assertIn("type a supported",answer)
        executor.execute.assert_not_called()
        planner.plan.assert_not_called()
