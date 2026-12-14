from unittest.mock import Mock
import pytest
from aurix.core.router import CommandRegistry
from aurix.core.security import SecurityManager
from aurix.core.exceptions import PermissionDeniedError, ConfirmationRequiredError
from aurix.handlers.desktop import register_desktop_commands, desktop_allowed_actions

@pytest.fixture
def setup():
    handlers = Mock()
    handlers.execute.return_value = 'ok'
    handlers.running.return_value = 'running'
    handlers.installed.return_value = 'installed'
    def build(allow=True, confirm=None):
        registry = CommandRegistry(SecurityManager(allowed_actions=desktop_allowed_actions() if allow else frozenset(), confirmation_callback=confirm))
        register_desktop_commands(registry, handlers)
        return registry
    return build, handlers

@pytest.mark.parametrize('text,app,action', [('open chrome','chrome','open'),('open vs code','vscode','open'),('chrome kholo','chrome','open'),('नोटपैड खोलो','notepad','open'),('minimize notepad','notepad','minimize'),('restore chrome','chrome','restore'),('focus chrome','chrome','focus')])
def test_alias(setup,text,app,action):
    build,h=setup
    assert build().execute(text)=='ok'
    args=h.execute.call_args.args
    assert (args[0].id,args[1])==(app,action)

@pytest.mark.parametrize('text',['open powershell','open chrome & calc','close file explorer','minimize task manager','kill chrome','open chrome --help'])
def test_unknown(setup,text):
    build,h=setup
    assert build().execute(text) is None
    h.execute.assert_not_called()

def test_default_denied(setup):
    build,h=setup
    with pytest.raises(PermissionDeniedError): build(False).execute('open chrome')
    h.execute.assert_not_called()

@pytest.mark.parametrize('answer',[False,None,1,'YES'])
def test_close_denied(setup,answer):
    build,h=setup
    with pytest.raises(ConfirmationRequiredError): build(confirm=lambda _:answer).execute('close chrome')
    h.execute.assert_not_called()

def test_close_allowed(setup):
    build,h=setup
    assert build(confirm=lambda _:True).execute('close chrome')=='ok'
    assert h.execute.call_args.args[1]=='close'

def test_inventory(setup):
    build,h=setup
    r=build(False)
    assert r.execute('show running applications')=='running'
    assert r.execute('show installed applications')=='installed'
