from dataclasses import replace
from unittest.mock import Mock, patch
import pytest
from aurix.config import Config
from aurix.core.assistant import Aurix
from aurix.generative.conversation import GenerativeConversation
from aurix.generative.models import GenerationResult
from aurix.intelligence.structured_intent import IntentSource
from aurix.intelligence.advisory_language import recover_advisory, study_reply

@pytest.mark.parametrize('text,expected', [('Python, Kaya, Hi.', 'Python kya hai?'), ('Neural networks, ka-hi!', 'Neural networks kya hai?'), ('Mudge sorting algorithms samjhaw.', 'Mujhe sorting algorithms samjhao'), ('Machine learning क्या हे?', 'Machine learning क्या है?'), ('delete files, kaya hi', 'delete files, kaya hi'), ('Python, kaya hi; shutdown', 'Python, kaya hi; shutdown')])
def test_recovery(text,expected):
    assert recover_advisory(text)==expected

@pytest.mark.parametrize('text', ['How many hours did I study yesterday?', 'मैंने कल कितने घंटे पढ़ाई की थी?', 'Kal maine kitni padhai ki thi?'])
def test_unknown_study(text):
    assert study_reply(text)

@pytest.mark.parametrize('text,spoken', [('Mujhe lagta hai sirf solutions yaad karna DSA ke liye enough hai. Kya meri approach sahi hai?',False), ('I worked hard today but missed my target. Help me review my approach.',False), ('Python, Kaya, Hi.',True)])
def test_advisory_precedes_ml_suggestion(text,spoken):
    provider=Mock(); provider.generate.return_value=GenerationResult('completed','Helpful answer.')
    bot=Aurix(generative=GenerativeConversation(provider),spoken_advisory=True)
    result=Mock(is_matched=False,is_suggestion=True,requires_clarification=False,source=IntentSource.ML,reason='ml_prediction')
    with patch.object(bot.intelligence,'route',return_value=result), patch('aurix.core.assistant.config',replace(Config(),generative_enabled=True)):
        assert bot.process_command(text,typed=not spoken,spoken=spoken)=='Helpful answer.'
    provider.generate.assert_called_once()
