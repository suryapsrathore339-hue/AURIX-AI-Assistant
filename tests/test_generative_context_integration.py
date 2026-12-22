import unittest
from dataclasses import replace
from unittest.mock import Mock, patch
from aurix.config import Config
from aurix.core.assistant import Aurix
from aurix.generative import GenerationResult
from aurix.generative.conversation import GenerativeConversation
from aurix.handlers.response_types import GeneratedResponse

class ContextIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.provider=Mock()
        self.provider.generate.return_value=GenerationResult("completed", "Advisory answer.")
        self.bot=Aurix(generative=GenerativeConversation(self.provider,context_enabled=True))
        self.cfg=replace(Config(),generative_enabled=True,generative_context_enabled=True)
        p=patch("aurix.core.assistant.config", self.cfg)
        p.start()
        self.addCleanup(p.stop)

    def test_followup(self):
        self.assertIsInstance(self.bot.process_command("Explain binary search",typed=True), GeneratedResponse)
        self.assertIsInstance(self.bot.process_command("Give an example",typed=True), GeneratedResponse)
        self.assertEqual(len(self.provider.generate.call_args.kwargs["history"]),1)

    def test_clear_status_and_native_boundary(self):
        self.bot.process_command("Explain Python",typed=True)
        self.assertIn("1/6",self.bot.process_command("/chat status",typed=True))
        self.bot.process_command("/chat clear",typed=True)
        self.assertIn("0/6",self.bot.process_command("/chat status",typed=True))
        self.bot.process_command("Explain Python",typed=True)
        self.bot.process_command("version",typed=True)
        self.assertIn("0/6",self.bot.process_command("/chat status",typed=True))

    def test_protected_memory_boundary(self):
        self.bot.process_command("Explain Python",typed=True)
        self.bot.process_command("show memories",typed=True)
        self.assertIn("0/6",self.bot.process_command("/chat status",typed=True))
        self.assertEqual(self.provider.generate.call_count,1)

    def test_voice_never_accesses_history(self):
        self.bot.process_command("Explain Python",typed=True)
        self.bot.process_command("Give an example",spoken=True)
        self.assertEqual(self.provider.generate.call_count,1)
        self.assertIn("0/6",self.bot.process_command("/chat status",typed=True))

    def test_strict_opt_in(self):
        self.assertFalse(Config().generative_context_enabled)
        with patch.dict("os.environ",{"AURIX_GENERATIVE_CONTEXT_ENABLED":"true"}):
            self.assertTrue(Config.from_env().generative_context_enabled)
        with patch("aurix.core.assistant.config",replace(self.cfg,generative_context_enabled=False)):
            self.assertIn("disabled",self.bot.process_command("/chat status",typed=True))
