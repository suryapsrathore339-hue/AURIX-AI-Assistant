import pytest
from aurix.automation.system_control import AudioController, AudioState

class Fake:
    def __init__(self):
        self.volume = 55.91
        self.muted = False
    def read(self):
        return AudioState(self.volume, self.muted)
    def set_volume(self, value):
        self.volume = value
    def set_mute(self, value):
        self.muted = value

@pytest.mark.parametrize('op', ['set','increase','decrease'])
@pytest.mark.parametrize('value', [-1,101,True,False,1.5,'50',None,float('nan'),float('inf'),10**1000])
def test_invalid(op,value):
    def forbidden():
        pytest.fail('Invalid request accessed hardware')
    assert AudioController(forbidden).execute(op,value).status == 'rejected'

@pytest.mark.parametrize('op,value,expected', [('set',0,0),('set',100,100),('set',75,75),('increase',10,65.91),('increase',100,100),('decrease',10,45.91),('decrease',100,0),('increase',0,55.91)])
def test_volume(op,value,expected):
    fake = Fake()
    result = AudioController(lambda:fake).execute(op,value)
    assert result.status == 'completed'
    assert result.state.volume == pytest.approx(expected)

@pytest.mark.parametrize('op', ['mute','unmute'])
def test_mute(op):
    fake = Fake()
    fake.muted = op == 'unmute'
    result = AudioController(lambda:fake).execute(op)
    assert result.status == 'completed'
    assert result.state.muted == (op == 'mute')
    assert result.state.volume == 55.91

def test_status():
    assert AudioController(Fake).execute('status').state == AudioState(55.91,False)

@pytest.mark.parametrize('op,value', [('status',0),('mute',1),('unmute',False),('unknown',None),([],None)])
def test_invalid_operation(op,value):
    assert AudioController(lambda:pytest.fail('Hardware accessed')).execute(op,value).status == 'rejected'

def test_failure():
    def fail():
        raise OSError('Disconnected')
    assert AudioController(fail).execute('status').status == 'failed'

def test_unverified():
    fake = Fake()
    fake.set_volume = lambda value: None
    assert AudioController(lambda:fake).execute('set',75).status == 'unverified'

def test_quantization():
    fake = Fake()
    fake.set_volume = lambda value: setattr(fake,'volume',value-.5)
    assert AudioController(lambda:fake).execute('set',75).status == 'completed'

def test_endpoint_refresh():
    devices = iter([Fake(),Fake()])
    controller = AudioController(lambda:next(devices))
    controller.execute('set',75)
    assert controller.execute('status').state.volume == 55.91

@pytest.mark.parametrize('state',[AudioState(-1,False),AudioState(101,False),AudioState(float('nan'),False),AudioState(50,1),None])
def test_invalid_state(state):
    fake = Fake()
    fake.read = lambda:state
    assert AudioController(lambda:fake).execute('status').status == 'failed'
