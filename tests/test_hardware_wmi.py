import pytest
from aurix.automation.hardware.wmi_provider import normalize,SCHEMA
@pytest.mark.parametrize('value,expected',[(1,1),('123',123),(-1,None),(0,None),(True,None),(None,None),(1.5,None),('abc',None),('１２',None),(2**64,None)])
def test_numeric(value,expected): assert normalize('Capacity',value)==expected
@pytest.mark.parametrize('value,expected',[('  Intel  CPU ','Intel CPU'),('',None),(None,None),(123,None),('a\x00b',None),('a'*513,None)])
def test_text(value,expected): assert normalize('Name',value)==expected
@pytest.mark.parametrize('category',list(SCHEMA))
def test_privacy(category): assert not {'SerialNumber','UUID','MACAddress','AdapterRAM'}.intersection(SCHEMA[category][1])
