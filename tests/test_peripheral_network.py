import pytest
from types import SimpleNamespace
from aurix.automation.peripherals.network_provider import normalize
@pytest.mark.parametrize("up,speed,expected",[(True,72,72),(False,3,None),(True,0,None),(True,-1,None),(True,True,None),(True,1000,1000),(False,0,None)])
def test_speed(up,speed,expected):
    assert normalize({"Wi-Fi":SimpleNamespace(isup=up,speed=speed,mtu=1500)})[0]["link_mbps"]==expected
