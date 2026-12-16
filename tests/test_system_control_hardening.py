import pytest
from unittest.mock import Mock
from aurix.automation.system_control.resources import ResourceController, rank_records
from aurix.handlers.system_control import SystemControlHandler

@pytest.mark.parametrize('pid,rss,name', [(True,1,'a'),(-1,1,'a'),(1,-1,'a'),(1,True,'a'),(1,1,''),(1,1,None),(1,1.2,'a'),('1',1,'a')])
def test_invalid_record(pid,rss,name):
    with pytest.raises(ValueError): rank_records([dict(pid=pid,rss=rss,name=name)],5)

@pytest.mark.parametrize('k',[1,2,3,5,10,20,50])
def test_ranking(k):
    rows=[dict(pid=i,rss=i%3,name=str(i)) for i in range(100)]
    assert rank_records(rows,k)==sorted(rows,key=lambda r:(-r['rss'],r['pid']))[:k]

def test_duplicate():
    row=dict(pid=1,rss=2,name='x')
    with pytest.raises(ValueError): rank_records([row,row],5)

@pytest.mark.parametrize('failure',['empty','exception','invalid'])
def test_fallback(failure):
    def bad():
        if failure=='exception': raise OSError()
        return [] if failure=='empty' else [dict(pid=-1,rss=2,name='x')]
    def good(): return [dict(pid=2,rss=3,name='y')]
    c=ResourceController(Mock(),providers=(bad,good))
    assert c.top_processes()==good()
    assert c.last_provider=='good'

@pytest.mark.parametrize('command',['lock computer now','shutdown computer & calc','mute volume extra','unmute volume 1','set volume 2.5','set brightness -1'])
@pytest.mark.parametrize('typed',[True,False])
def test_malformed(command,typed):
    m=Mock()
    h=SystemControlHandler(audio=m,display=m,power=m,confirm=m)
    assert any(x in h.handle(command,typed=typed).lower() for x in ('invalid','denied'))
    assert not m.mock_calls

def test_initial_cpu():
    a=Mock(); c=ResourceController(a,providers=())
    c.snapshot(); c.snapshot()
    assert [x.kwargs['interval'] for x in a.cpu_percent.call_args_list]==[0.1,None]
