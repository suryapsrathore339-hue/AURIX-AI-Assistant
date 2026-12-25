import pytest
from aurix.core.assistant import Aurix
from aurix.intelligence.multilingual import read_only_alias
from aurix.generative.prompt import build_messages

@pytest.mark.parametrize('query,target,marker',[
 ('What is the current time?', 'time','current time is'),
 ('What time is it?', 'time','current time is'),
 ('अभी कितने बजे हैं?', 'time','अभी समय है'),
 ('time batao','time','abhi samay hai'),
 ('आज की तारीख बताओ','date','आज की तारीख है'),
 ('aaj ki date batao','date','Aaj ki tareekh hai'),
])
def test_clock(query,target,marker):
    bot=Aurix()
    assert bot.registry.get(read_only_alias(query,bot.registry)).name == target
    assert marker in bot.process_command(query,typed=True)

def test_unrelated_prompt():
    assert 'base case' not in build_messages('Explain neural networks','en')[0]['content']

@pytest.mark.parametrize('query',['namaste sir','नमस्ते सर'])
def test_greeting_alias(query):
    bot=Aurix()
    assert bot.registry.get(read_only_alias(query,bot.registry)).name=='hello'
