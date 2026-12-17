import pytest
from aurix.automation.hardware.cache import HardwareCache
@pytest.mark.parametrize('ttl',[0,-1,True,None,float('inf'),float('nan'),'5'])
def test_invalid(ttl):
    with pytest.raises(ValueError): HardwareCache(ttl)
@pytest.mark.parametrize('elapsed,expected',[(0,1),(299,1),(300,None),(301,None)])
def test_expiration(elapsed,expected):
    t=[0]; c=HardwareCache(clock=lambda:t[0]); c.put('a',1); t[0]=elapsed; assert c.get('a')==expected

def test_clear():
    c=HardwareCache(); c.put('a',1); c.clear(); assert c.get('a') is None
