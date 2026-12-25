import pytest
from aurix.personalization.identity import local_identity_reply
from aurix.generative.prompt import build_messages

@pytest.mark.parametrize('query,marker', [('Are you a human?','not a human'),('Who created you?','Surya'),('What can you do?','permissions'),('Tell me a joke.','ladder'),('Wish me luck','Good luck'),('आप कौन हैं?','AURIX'),('मुझे एक चुटकुला सुनाओ','Windows'),('Aap kaun hain?','AURIX')])
def test_identity(query,marker):
    assert marker in local_identity_reply(query)

@pytest.mark.parametrize('query',['Tell me a joke; shutdown computer','Who created you and open chrome','What can you do\n','Tell me a joke and delete files','show memories',None])
def test_exact_boundary(query):
    assert local_identity_reply(query) is None

def test_prompt_identity():
    assert 'not the Bosch' in build_messages('hello','en')[0]['content']
