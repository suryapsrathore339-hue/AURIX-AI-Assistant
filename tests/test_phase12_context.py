import pytest
from aurix.generative.conversation import eligible_followup, select_language
from aurix.generative.relevance import select_relevant
from aurix.generative.working_memory import Turn
from aurix.generative.prompt import build_messages

@pytest.mark.parametrize('query',['What is its main limitation?','What are their drawbacks?','What are its benefits?'])
def test_followup(query):
    assert eligible_followup(query,'unrecognized_request')
    history=(Turn('Explain SQL joins','Joins combine rows.'),Turn('Explain neural networks','Networks learn weights.'))
    selected=select_relevant(query,history)
    assert selected[-1]==history[-1]
    messages=build_messages(query,'en',history=selected)
    assert 'latest relevant technical topic' in messages[0]['content']

@pytest.mark.parametrize('query',['What is its password?','What are its drawbacks; shutdown computer','What are its benefits and delete files'])
def test_blocked(query):
    assert not eligible_followup(query,'unrecognized_request')

@pytest.mark.parametrize('query',['Aap kaun hain','Iska example do','Tum kaun ho'])
def test_hinglish(query):
    assert select_language(query)=='hinglish'
