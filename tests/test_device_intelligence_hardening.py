import pytest
from unittest.mock import Mock
from types import SimpleNamespace
from aurix.handlers.device_intelligence import parse, render, DeviceIntelligenceHandler, READ_COMMANDS, bounded

@pytest.mark.parametrize('command',sorted(READ_COMMANDS))
def test_detailed_parse(command):
    op,value=parse(command)
    assert parse(command+' detailed')==(op+'_detailed',value)

@pytest.mark.parametrize('command',['open github\n','open\tgithub','open website https://python.org\x00','search web hello\nworld','search youtube','open github detailed'])
def test_bad_browser(command):
    browser=Mock()
    assert 'Invalid' in DeviceIntelligenceHandler(browser=browser).handle(command,typed=True)
    browser.execute.assert_not_called()

@pytest.mark.parametrize('command',['open website https://python.org','search web Python','search youtube Python'])
@pytest.mark.parametrize('typed,spoken',[(False,False),(True,True),(1,False),(True,None)])
def test_authorization(command,typed,spoken):
    browser=Mock()
    assert 'denied' in DeviceIntelligenceHandler(browser=browser).handle(command,typed=typed,spoken=spoken)
    browser.execute.assert_not_called()

def test_audio_summary():
    r=SimpleNamespace(status='completed',records=({'name':'Mic','input_channels':2,'output_channels':0,'default_input':True},))
    assert 'Default input: Mic' in render('audio',r)
    assert 'input_channels: 2' in render('audio',r,True)

def test_ram_units():
    r=SimpleNamespace(status='completed',records=({'Capacity':16*1024**3,'SMBIOSMemoryType':34},))
    assert '16.00 GiB' in render('ram',r) and 'DDR5' in render('ram',r)

def test_limit():
    r=SimpleNamespace(status='completed',records=tuple({'name':'x'*512,'api':'y'*512} for _ in range(100)))
    assert len(render('audio',r,True))<=12000
    assert 'truncated' in bounded('x'*13000)

def test_detailed_dispatch():
    h=Mock(); h.get.return_value=SimpleNamespace(status='completed',records=({'Name':'CPU'},))
    assert 'Name: CPU' in DeviceIntelligenceHandler(hardware=h).handle('processor information detailed',spoken=True)
    h.get.assert_called_once_with('processor')
