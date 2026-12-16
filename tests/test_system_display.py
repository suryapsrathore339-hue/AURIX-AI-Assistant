import pytest
from aurix.automation.system_control import DisplayController, DisplayState

class Fake:
    def __init__(self, brightness=87, levels=tuple(range(101))):
        self.state = DisplayState('panel', brightness, levels)
    def read(self):
        return self.state
    def write(self, instance, value):
        assert instance == self.state.instance
        self.state = DisplayState(instance, value, self.state.levels)

@pytest.mark.parametrize('op', ['set','increase','decrease'])
@pytest.mark.parametrize('value', [-1,101,True,False,1.5,'50',None,float('nan'),float('inf'),10**500])
def test_invalid(op,value):
    def forbidden():
        pytest.fail('Hardware accessed')
    assert DisplayController(forbidden).execute(op,value).status == 'rejected'

@pytest.mark.parametrize('op,value,expected', [('set',10,10),('set',100,100),('set',70,70),('increase',10,97),('increase',100,100),('decrease',100,10),('decrease',10,77),('increase',0,87)])
def test_operations(op,value,expected):
    backend = Fake()
    result = DisplayController(lambda:backend).execute(op,value)
    assert result.status == 'completed'
    assert result.state.brightness == expected

@pytest.mark.parametrize('value',[0,1,9])
def test_floor(value):
    assert DisplayController().execute('set',value).status == 'rejected'

def test_status():
    assert DisplayController(lambda:Fake(0)).execute('status').state.brightness == 0

def test_quantization():
    assert DisplayController(lambda:Fake(50,(0,25,50,75,100))).execute('set',62).state.brightness == 50

def test_no_safe_level():
    assert DisplayController(lambda:Fake(0,(0,5))).execute('set',50).status == 'rejected'

def test_unverified():
    backend = Fake()
    backend.write = lambda *args: None
    assert DisplayController(lambda:backend).execute('set',50).status == 'unverified'

def test_failure():
    def fail():
        raise RuntimeError('Unavailable')
    assert DisplayController(fail).execute('status').status == 'failed'

def test_invalid_state():
    assert DisplayController(lambda:Fake(101)).execute('status').status == 'failed'

def test_unknown():
    assert DisplayController().execute('unknown').status == 'rejected'


@pytest.mark.parametrize("return_code,expected", [(None,"completed"),(0,"completed"),(1,"failed")])
def test_native_write_return(return_code, expected):
    from types import SimpleNamespace as NS
    from unittest.mock import Mock
    from aurix.automation.system_control.display import WindowsDisplayBackend
    backend = WindowsDisplayBackend.__new__(WindowsDisplayBackend)
    panel = NS(Active=True, InstanceName="panel", CurrentBrightness=87, Level=tuple(range(101)))
    row = Mock(Active=True, InstanceName="panel")
    args = row.Methods_.Item.return_value.InParameters.SpawnInstance_.return_value
    def execute(name, params):
        assert name == "WmiSetBrightness"
        assert params is args
        assert args.Properties_.Item.call_args_list[-1].args == ("Brightness",)
        panel.CurrentBrightness = 60
        return None if return_code is None else NS(Properties_=NS(Item=lambda name: NS(Value=return_code)))
    row.ExecMethod_.side_effect = execute
    backend.service = NS(ExecQuery=lambda query: [row] if query.endswith("Methods") else [panel])
    assert DisplayController(lambda: backend).execute("set",60).status == expected


def test_delayed_write():
    backend = Fake()
    original = backend.read
    reads = iter([87, 87, 87, 60])
    backend.read = lambda: DisplayState('panel', next(reads), tuple(range(101)))
    assert DisplayController(lambda: backend).execute('set', 60).status == 'completed'

def test_changed_display():
    backend = Fake()
    backend.write = lambda *args: setattr(backend, 'state', DisplayState('other', 60, tuple(range(101))))
    assert DisplayController(lambda: backend).execute('set', 60).status == 'unverified'
