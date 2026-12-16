import pytest
from types import SimpleNamespace
from aurix.automation.system_control.battery import BatteryController

@pytest.mark.parametrize('design,full,expected', [(60000,62070,103.45),(60000,30000,50),(0,100,None),(None,100,None),(100,0,None),(100,-1,None),(True,100,None),(100,0xffffffff,None),(100,1.5,None)])
def test_health(design,full,expected):
    result=BatteryController(lambda:dict(DesignedCapacity=design,FullChargedCapacity=full),lambda:None).snapshot()
    assert result['health_percent']==expected

@pytest.mark.parametrize('seconds,plugged,expected', [(5795,False,5795),(-1,False,None),(-2,False,None),(100,True,None)])
def test_runtime(seconds,plugged,expected):
    assert BatteryController(lambda:{},lambda:SimpleNamespace(percent=61,secsleft=seconds,power_plugged=plugged)).snapshot()['runtime_seconds']==expected

@pytest.mark.parametrize('rate,discharging,expected',[(100,True,3600),(0,True,None),(100,False,None),(None,True,None)])
def test_energy(rate,discharging,expected):
    assert BatteryController(lambda:dict(RemainingCapacity=100,DischargeRate=rate,Discharging=discharging),lambda:None).snapshot()['energy_runtime_seconds']==expected
