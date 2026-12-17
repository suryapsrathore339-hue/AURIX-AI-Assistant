import pytest
from unittest.mock import Mock
from types import SimpleNamespace
from aurix.handlers.device_intelligence import DeviceIntelligenceHandler, parse, HARDWARE, PERIPHERALS
from aurix.automation.browser.registry import WEBSITES

@pytest.mark.parametrize("command,key", HARDWARE.items())
def test_hardware(command,key):
    h=Mock(); h.get.return_value=SimpleNamespace(status="completed",records=())
    assert "0 records" in DeviceIntelligenceHandler(hardware=h).handle(command,spoken=True)
    h.get.assert_called_once_with(key)

@pytest.mark.parametrize("command,key", PERIPHERALS.items())
def test_peripheral(command,key):
    p=Mock(); p.get.return_value=SimpleNamespace(status="completed",records=())
    assert "0 records" in DeviceIntelligenceHandler(peripherals=p).handle(command,spoken=True)
    p.get.assert_called_once_with(key)

@pytest.mark.parametrize("site", WEBSITES)
@pytest.mark.parametrize("typed,spoken", [(False,False),(False,True),(True,True),(1,False),(True,None)])
def test_denied(site,typed,spoken):
    b=Mock(); assert "denied" in DeviceIntelligenceHandler(browser=b).handle("open "+site,typed=typed,spoken=spoken)
    b.execute.assert_not_called()

@pytest.mark.parametrize("site", WEBSITES)
def test_registered(site):
    b=Mock(); b.execute.return_value=SimpleNamespace(status="requested")
    assert "requested" in DeviceIntelligenceHandler(browser=b).handle("OPEN "+site,typed=True)
    b.execute.assert_called_once_with("registered",site,typed=True,spoken=False)

@pytest.mark.parametrize("text,expected", [("search web PyTorch CUDA",("web","PyTorch CUDA")),("open website https://python.org/ABC",("website","https://python.org/ABC")),("search youtube Python",("youtube","Python")),("open website",("website","")),("open github extra",("invalid","")),("open chrome",None),("display status",None),("battery status",None)])
def test_parse(text,expected):
    assert parse(text)==expected

@pytest.mark.parametrize("command,refresh", [("hardware status",False),("refresh hardware",True)])
def test_snapshot(command,refresh):
    h=Mock(); h.snapshot.return_value={}; DeviceIntelligenceHandler(hardware=h).handle(command); h.snapshot.assert_called_once_with(refresh=refresh)
