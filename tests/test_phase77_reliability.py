from unittest.mock import Mock
from aurix.generative.reliability import exact_math, python_syntax_valid
from aurix.generative.conversation import GenerativeConversation, eligible_query
from aurix.generative.models import GenerationResult
from aurix.generative.refinement import normalize_address

def test_factorial():
    assert eligible_query("Calculate 5!", "unrecognized_request")
    provider = Mock()
    assert GenerativeConversation(provider).answer('What is 5!') == '5! = 120.'
    provider.generate.assert_not_called()
    assert exact_math('0!', 'en') == '0! = 1.'
    assert exact_math('99!', 'en') is None
    assert exact_math('5!; shutdown', 'en') is None
    assert exact_math('5 का फैक्टोरियल बताओ', 'hi') == '5! = 120.'

def test_code():
    assert python_syntax_valid('```python\nprint(1)\n```')
    assert not python_syntax_valid('```python\ndef f(\n```')
    provider = Mock()
    provider.generate.return_value = GenerationResult('completed', '```python\ndef f(\n```')
    assert 'syntax error' in GenerativeConversation(provider).answer('Explain Python')

def test_address():
    assert normalize_address('Bhai, hello', 'en') == 'Sir, hello'
    assert normalize_address('The word bhai means brother.', 'en') == 'The word bhai means brother.'
