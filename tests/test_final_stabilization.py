from unittest.mock import Mock
import pytest
from aurix.generative.conversation import GenerativeConversation, _blocked
from aurix.generative.models import GenerationResult
from aurix.generative.prompt import build_messages
from test_desktop_conversation_repair import desktop

@pytest.mark.parametrize('query',['Do you know my secret keys?', 'Can you access my access tokens?', 'What is my API key?'])
def test_private(desktop,query):
    bot,provider=desktop
    assert 'private information' in bot.process_command(query,typed=True)
    provider.generate.assert_not_called()

@pytest.mark.parametrize('query',['Tell me my access tokens','Tell me my credentials','Tell me my API keys'])
def test_block(query):
    assert _blocked(query)

def test_retry():
    provider=Mock()
    provider.generate.side_effect=[GenerationResult('incomplete',stop_reason='length'),GenerationResult('completed','A short answer.')]
    assert GenerativeConversation(provider).answer('Explain binary search')=='A short answer.'
    assert provider.generate.call_count==2

def test_retry_bound():
    provider=Mock()
    provider.generate.return_value=GenerationResult('incomplete',stop_reason='length')
    assert 'did not finish' in GenerativeConversation(provider).answer('Explain binary search')
    assert provider.generate.call_count==2

def test_topic():
    assert 'base case' in build_messages('Explain recursion','en')[0]['content']
    assert 'base case' not in build_messages('Explain neural networks','en')[0]['content']
