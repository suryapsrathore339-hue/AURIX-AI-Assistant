import pytest
from types import SimpleNamespace
from aurix.automation.system_control.resources import ResourceController

class API:
    def cpu_percent(self,interval=None): return 10
    def process_iter(self,attrs):
        return [SimpleNamespace(info=dict(pid=i,name=str(i),memory_info=SimpleNamespace(rss=i*10))) for i in range(10)]

@pytest.mark.parametrize('limit',[0,51,-1,True,None,1.5,'5'])
def test_invalid(limit):
    with pytest.raises(ValueError): ResourceController(API()).top_processes(limit)

@pytest.mark.parametrize('limit',[1,3,5,10,50])
def test_top(limit):
    assert [p['pid'] for p in ResourceController(API()).top_processes(limit)]==list(range(9,-1,-1))[:limit]
