from aurix.desktop.voice_policy import speak_response
from aurix.handlers.memory import MemoryResponse
from aurix.handlers.response_types import GeneratedResponse
from aurix.desktop.chat_model import ChatModel

class Fake:
    def __init__(self): self.calls = []
    def speak(self, text, **kwargs): self.calls.append((text, kwargs))

def test_memory_never_spoken():
    t = Fake()
    speak_response(t, MemoryResponse('private'))
    assert not t.calls

def test_local_only():
    t = Fake()
    response = GeneratedResponse('answer')
    speak_response(t, response)
    assert t.calls == [(response, {'sensitive': True})]
    assert t.calls[0][0] is response

def test_voice_transcript():
    model = ChatModel()
    i = model.submit('[Voice request]')
    assert not model.replace_voice_prompt(i+1, 'wrong')
    assert model.replace_voice_prompt(i, 'battery status')
    assert model.messages[-1].text == 'battery status'
    assert model.complete(i, 'ok')
