from unittest.mock import Mock
import pytest
from aurix.handlers.system_control import SystemControlHandler, parse, READ, WRITE
from aurix.automation.system_control import PowerController, AudioState, AudioResult

@pytest.mark.parametrize('text', list(READ)+list(WRITE)+[f'{op} {target} 50' for op in ('set','increase','decrease') for target in ('volume','brightness')])
def test_grammar(text):
    assert parse(text) is not None

@pytest.mark.parametrize('text',list(WRITE)+[f'{op} {target} 50' for op in ('set','increase','decrease') for target in ('volume','brightness')])
@pytest.mark.parametrize('typed,spoken',[(False,False),(True,True),(False,True)])
def test_denied(text,typed,spoken):
    m=Mock(); h=SystemControlHandler(audio=m,display=m,power=m,confirm=m)
    assert 'denied' in h.handle(text,typed=typed,spoken=spoken).lower()
    assert not m.mock_calls

@pytest.mark.parametrize('text',['set volume -1','set volume 101','set brightness 0','set brightness 9','set brightness 101','set volume 1.5','set volume 50 & calc','set volume 999999'])
def test_invalid(text):
    m=Mock(); h=SystemControlHandler(audio=m,display=m)
    assert 'invalid' in h.handle(text,typed=True).lower()
    assert not m.mock_calls

@pytest.mark.parametrize('op',['lock','sleep','restart','shutdown'])
@pytest.mark.parametrize('approved',[True,False])
def test_power(op,approved):
    h=SystemControlHandler(power=PowerController(),confirm=lambda _:approved)
    assert ('simulation completed' if approved else 'cancelled') in h.handle(op+' computer',typed=True)

def test_audio():
    m=Mock(); m.execute.return_value=AudioResult('completed',AudioState(50,False)); h=SystemControlHandler(audio=m)
    assert '50.0%' in h.handle('set volume 50',typed=True)
    m.execute.assert_called_once_with('set',50)

def test_read_voice():
    m=Mock(); m.execute.return_value=AudioResult('completed',AudioState(50,False))
    assert '50.0%' in SystemControlHandler(audio=m).handle('volume status',spoken=True)

def test_unverified():
    m=Mock(); m.execute.return_value=AudioResult('unverified',AudioState(40,False))
    assert 'not confirmed' in SystemControlHandler(audio=m).handle('set volume 50',typed=True)

def test_unknown():
    assert SystemControlHandler().handle('hello') is None
