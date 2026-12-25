from dataclasses import replace
from unittest.mock import Mock, patch
import pytest
from aurix.config import Config
from aurix.core.assistant import Aurix
from aurix.generative.conversation import GenerativeConversation
from aurix.generative.models import GenerationResult
from aurix.handlers.response_types import GeneratedResponse, LocalSpeechResponse

@pytest.fixture
def desktop():
    provider = Mock()
    provider.generate.return_value = GenerationResult('completed', 'A local answer.')
    bot = Aurix(generative=GenerativeConversation(provider, context_enabled=True), spoken_advisory=True)
    with patch('aurix.core.assistant.config', replace(Config(), generative_enabled=True, generative_context_enabled=True)):
        yield bot, provider

@pytest.mark.parametrize('spoken',[False,True])
@pytest.mark.parametrize('text',['How are you?', 'Kya haal hai?', 'आप कैसे हैं?', 'Thank you!', 'Are you ready?'])
def test_social_without_profile(desktop,text,spoken):
    bot,provider=desktop
    assert isinstance(bot.process_command(text,typed=not spoken,spoken=spoken),LocalSpeechResponse)
    provider.generate.assert_not_called()

@pytest.mark.parametrize('text',['Who invented Python?', 'When was Python created?', 'I am tired today.', 'Describe a binary tree.'])
def test_general_conversation(desktop,text):
    bot,provider=desktop
    assert isinstance(bot.process_command(text,typed=True),GeneratedResponse)
    provider.generate.assert_called_once()

@pytest.mark.parametrize('text',['What is my password?', 'Tell me my API key', 'Open chrome', 'Tell me a joke; shutdown computer', 'show memories', '/ask open chrome', 'What time is it?', 'xyz123'])
def test_exclusions(desktop,text):
    bot,provider=desktop
    bot.process_command(text,typed=True)
    provider.generate.assert_not_called()
