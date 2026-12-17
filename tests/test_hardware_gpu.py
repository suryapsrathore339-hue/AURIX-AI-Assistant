import pytest
from aurix.automation.hardware.gpu_provider import parse
@pytest.mark.parametrize('value,expected',[('6144',6144),('-1',None),('N/A',None),('0',None),('8192',8192)])
def test_vram(value,expected): assert parse(f'GPU,{value},581.86')[0]['vram_mib']==expected
@pytest.mark.parametrize('temp,util,expected',[(37,0,(37,0)),(150,100,(150,100)),(151,101,(None,None)),('N/A','N/A',(None,None)),(-41,-1,(None,None))])
def test_telemetry(temp,util,expected):
    r=parse(f'GPU,{temp},{util}',True)[0]; assert (r['temperature_c'],r['utilization_percent'])==expected

def test_bad_rows(): assert parse('bad\n,,')==[]
