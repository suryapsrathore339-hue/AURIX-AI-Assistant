from unittest.mock import Mock
import pytest
from aurix.automation.windows import WindowController
from aurix.automation.processes import ProcessIdentity
from aurix.automation.registry import ApplicationRegistry

@pytest.fixture
def controller():
    scanner=Mock(); scanner.registry=ApplicationRegistry()
    scanner.scan.return_value=[ProcessIdentity('chrome',12,'chrome.exe',1,True)]
    scanner.current.return_value=True
    gui=Mock(spec=['EnumWindows','IsWindow','IsWindowVisible','GetWindowText','IsIconic','GetWindowPlacement','GetForegroundWindow','ShowWindow','SetForegroundWindow','PostMessage']); gui.EnumWindows.side_effect=lambda cb,arg: cb(100,arg)
    gui.IsWindow.return_value=True; gui.IsWindowVisible.return_value=True
    gui.GetWindowText.return_value='Chrome'; gui.IsIconic.return_value=False
    gui.GetWindowPlacement.return_value=(0,1,(),(),()); gui.GetForegroundWindow.return_value=100
    return WindowController(scanner,gui,Mock(return_value=(1,12)))

@pytest.mark.parametrize('alias,action', [('powershell','focus'),('file explorer','close'),('task manager','minimize'),('chrome','kill')])
def test_reject(controller,alias,action):
    assert controller.operate(alias,action).status=='rejected'
    controller.gui.EnumWindows.assert_not_called()

def test_focus(controller):
    assert controller.operate('chrome','focus').status=='completed'

def test_focus_denied(controller):
    controller.gui.GetForegroundWindow.return_value=999
    assert controller.operate('chrome','focus').status=='unverified'

def test_minimize(controller):
    controller.gui.IsIconic.return_value=True
    assert controller.operate('chrome','minimize').status=='completed'

def test_maximize(controller):
    controller.gui.GetWindowPlacement.return_value=(0,3,(),(),())
    assert controller.operate('chrome','maximize').status=='completed'

def test_restore(controller):
    assert controller.operate('chrome','restore').status=='completed'

@pytest.mark.parametrize('answer',[False,None,1,'YES'])
def test_close_cancel(controller,answer):
    assert controller.operate('chrome','close',lambda _:answer).status=='cancelled'
    controller.gui.PostMessage.assert_not_called()

def test_close(controller):
    assert controller.operate('chrome','close',lambda _:True).status=='requested'
    controller.gui.PostMessage.assert_called_once_with(100,16,0,0)

def test_stale(controller):
    controller.scanner.current.return_value=False
    assert controller.operate('chrome','close',lambda _:True).status=='stale'
    controller.gui.PostMessage.assert_not_called()

def test_ambiguous(controller):
    controller.gui.EnumWindows.side_effect=lambda cb,arg: (cb(100,arg),cb(101,arg))
    assert controller.operate('chrome','close',lambda _:True).status=='ambiguous'
    controller.gui.PostMessage.assert_not_called()

def test_unverified(controller):
    controller.scanner.scan.return_value=[ProcessIdentity('chrome',12,'chrome.exe',1,False)]
    assert controller.operate('chrome','focus').status=='unavailable'

def test_os_failure(controller):
    controller.gui.SetForegroundWindow.side_effect=OSError
    assert controller.operate('chrome','focus').status=='failed'


def test_delayed_maximize(controller):
    controller.gui.GetWindowPlacement.side_effect=[(0,1,(),(),()),(0,3,(),(),())]
    assert controller.operate('chrome','maximize').status=='completed'


def test_restore_not_observed(controller):
    controller.gui.GetWindowPlacement.return_value=(0,3,(),(),())
    assert controller.operate('chrome','restore').status=='unverified'


def test_stale_during_poll(controller):
    controller.scanner.current.side_effect=[True,False]
    assert controller.operate('chrome','maximize').status=='stale'
