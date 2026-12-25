import pytest
pytest.importorskip('PySide6')
from aurix.desktop.preferences import apply_preferences, DEFAULTS

class Store:
    def __init__(self, values): self.values = values
    def value(self, key, default, type=str): return self.values.get(key, default)

def test_preferences(monkeypatch):
    import os
    for key in (*DEFAULTS, 'AURIX_DESKTOP_MICROPHONE'): monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv('AURIX_GENERATIVE_ENABLED','false')
    apply_preferences(Store({'AURIX_SPEECH_MODEL':'invalid','microphone':'Headset'}))
    assert os.environ['AURIX_SPEECH_MODEL']=='small'
    assert os.environ['AURIX_GENERATIVE_ENABLED']=='false'
    assert os.environ['AURIX_DESKTOP_MICROPHONE']=='Headset'
