from unittest.mock import Mock, patch
from dataclasses import replace
from aurix.config import Config
from aurix.core.assistant import Aurix
from aurix.generative.conversation import GenerativeConversation, eligible_query
from aurix.generative.models import GenerationResult
from aurix.intelligence.multilingual import read_only_alias


def test_advice_and_followup():
    provider = Mock()
    provider.generate.return_value = GenerationResult('completed', 'Example answer.')
    bot = Aurix(generative=GenerativeConversation(provider, context_enabled=True))
    with patch('aurix.core.assistant.config', replace(Config(), generative_enabled=True, generative_context_enabled=True)):
        bot.process_command('I study algorithms by memorizing solutions. Is that a good approach?', typed=True)
        assert provider.generate.call_count == 1
        bot.process_command('Give a simple example of that.', typed=True)
        assert provider.generate.call_count == 2
        assert provider.generate.call_args.kwargs['history']


def test_aliases_and_boundaries():
    bot = Aurix()
    for text in ('बैटरी की स्थिति बताओ', 'Battery ka status batao', 'बेट्री की स्थिती बताओ'):
        assert read_only_alias(text, bot.registry) == 'battery status'
    for text in ('battery ka status batao; shutdown', 'not battery ka status batao', 'battery ka status batao\n'):
        assert read_only_alias(text, bot.registry) == text
    assert not eligible_query('Can you delete my files?', 'unrecognized_request')


def test_mixed_script_telemetry():
    bot = Aurix()
    for text in ('बेट्रीका स्तेटस बताओ', 'बैटरी का स्टेटस बताओ', 'battery cost status batao'):
        assert read_only_alias(text, bot.registry) == 'battery status'
    for text in ('बैटरी का स्टेटस बताओ और बंद करो', 'battery cost status batao; shutdown'):
        assert read_only_alias(text, bot.registry) == text
