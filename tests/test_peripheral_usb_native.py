import pytest
from aurix.automation.peripherals import usb_provider as u

def test_native_group(monkeypatch):
    monkeypatch.setattr(u,'native_rows',lambda:[dict(Name='Mouse',PNPClass='Mouse')]*2)
    assert u.native_query()[0]['occurrences']==2

@pytest.mark.parametrize('error',[OSError,AttributeError])
def test_fallback(monkeypatch,error):
    def fail(): raise error()
    monkeypatch.setattr(u,'native_query',fail)
    monkeypatch.setattr(u,'wmi_query',lambda:['fallback'])
    assert u.query()==['fallback']

def test_empty_native(monkeypatch):
    monkeypatch.setattr(u,'native_query',lambda:[])
    monkeypatch.setattr(u,'wmi_query',lambda:pytest.fail('unexpected fallback'))
    assert u.query()==[]

def test_native_success(monkeypatch):
    monkeypatch.setattr(u,'native_query',lambda:['native'])
    monkeypatch.setattr(u,'wmi_query',lambda:pytest.fail('unexpected fallback'))
    assert u.query()==['native']
