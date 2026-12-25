from dataclasses import replace
from unittest.mock import Mock, patch
from aurix.config import Config
from aurix.core.assistant import Aurix
from aurix.desktop.speech_normalization import normalize_spoken_command
from aurix.generative.conversation import GenerativeConversation
from aurix.generative.models import GenerationResult
from aurix.handlers.response_types import GeneratedResponse


def test_registered_read_only_normalization():
    bot = Aurix()
    assert normalize_spoken_command('Battery status.', bot.registry) == 'Battery status'
    assert normalize_spoken_command('CPU usage?', bot.registry) == 'CPU usage'
    assert normalize_spoken_command('Open file.txt.', bot.registry) == 'Open file.txt.'


def test_opt_in_spoken_advice():
    provider = Mock()
    provider.generate.return_value = GenerationResult('completed', 'Local answer.')
    bot = Aurix(generative=GenerativeConversation(provider), spoken_advisory=True)
    with patch('aurix.core.assistant.config', replace(Config(), generative_enabled=True)):
        assert isinstance(bot.process_command('Explain Python', spoken=True), GeneratedResponse)
        provider.generate.assert_called_once()
        provider.reset_mock()
        for text in ('/ask Explain Python', 'Explain Python; shutdown computer', 'what is my battery level'):
            bot.process_command(text, spoken=True)
        provider.generate.assert_not_called()
