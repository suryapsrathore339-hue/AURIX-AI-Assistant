import pytest
from aurix.automation.hardware import HardwareController
from aurix.automation.hardware.wmi_provider import SCHEMA
@pytest.mark.parametrize('category',list(SCHEMA))
def test_cache(category):
    calls=[]; field=SCHEMA[category][1][0]
    def reader(k): calls.append(k); return [{field:'device','SerialNumber':'secret'}]
    c=HardwareController(reader,lambda _:[]); a=c.get(category); b=c.get(category)
    assert a.status=='completed' and not a.cached and b.cached and calls==[category]
    assert 'SerialNumber' not in b.records[0]
    with pytest.raises(TypeError): b.records[0][field]='changed'
    assert not c.get(category,refresh=True).cached and len(calls)==2
@pytest.mark.parametrize('category',[None,[],1,'unknown','SELECT * FROM Win32_BIOS'])
def test_invalid(category): assert HardwareController().get(category).status=='rejected'
@pytest.mark.parametrize('rows',[[],[{}],[{'Name':None}]])
def test_empty(rows): assert HardwareController(lambda _:rows).get('processor').status=='unavailable'
def test_gpu():
    c=HardwareController(lambda _:[{'Name':'NVIDIA GPU','AdapterRAM':-1},{'Name':'Intel GPU'}],lambda _:[{'Name':'NVIDIA GPU','vram_mib':6144}]); r=c.get('gpu').records; assert r[0]['vram_mib']==6144 and r[1]['vram_mib'] is None

def test_dynamic():
    calls=[]
    def gpu(t): calls.append(t); return [{'Name':'GPU','temperature_c':37,'utilization_percent':0}]
    c=HardwareController(gpu_reader=gpu); assert not c.get('gpu_telemetry').cached; assert not c.get('gpu_telemetry').cached; assert calls==[True,True]

def test_failure():
    def fail(_): raise OSError()
    assert HardwareController(fail).get('bios').status=='unavailable'

def test_refresh_failure():
    rows=[{'Name':'CPU'}]; c=HardwareController(lambda _:rows); assert c.get('processor').status=='completed'; rows.clear(); assert c.get('processor',refresh=True).status=='unavailable'; assert c.get('processor').status=='unavailable'
