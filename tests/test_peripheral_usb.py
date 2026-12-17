import pytest
from aurix.automation.peripherals.usb_provider import group
@pytest.mark.parametrize("category",["USB","USBDevice","HIDClass","Keyboard","Mouse","usb"])
def test_group(category):
    row=dict(Name="Device",PNPClass=category,Manufacturer="Vendor",Status="OK")
    assert group([row,row])[0]["occurrences"]==2
@pytest.mark.parametrize("category",[None,"","DiskDrive",123])
def test_excluded(category):
    assert group([dict(Name="Device",PNPClass=category)])==[]
