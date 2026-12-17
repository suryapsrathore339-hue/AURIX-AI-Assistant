import pytest
from aurix.automation.peripherals import PeripheralController
@pytest.mark.parametrize("category",["usb","audio","display","network","microphone","speaker"])
def test_fresh(category):
    calls=[]
    def provider():
        calls.append(1)
        return [dict(input_channels=1,output_channels=2)]
    c=PeripheralController(dict.fromkeys(("usb","audio","display","network"),provider))
    assert c.get(category).status=="completed"
    assert c.get(category).status=="completed"
    assert len(calls)==2
@pytest.mark.parametrize("category",[None,True,[],"invalid","USB",""])
def test_reject(category):
    assert PeripheralController({}).get(category).status=="rejected"
def test_failure():
    assert PeripheralController({}).get("usb").status=="unavailable"
def test_immutable():
    result=PeripheralController({"usb":lambda:[{"name":"x"}]}).get("usb")
    with pytest.raises(TypeError):
        result.records[0]["name"]="y"
