import pytest
from unittest.mock import Mock
from aurix.automation.browser import BrowserController

@pytest.mark.parametrize("operation,value", [("registered","github"),("website","https://python.org"),("web","Python"),("youtube","Python")])
def test_authorized(operation,value):
    launch, confirm = Mock(return_value=True), Mock(return_value=True)
    result = BrowserController(launch=launch,confirm=confirm).execute(operation,value,typed=True)
    assert result.status == "requested"
    launch.assert_called_once_with(result.url)
    if operation == "registered": confirm.assert_not_called()
    else: confirm.assert_called_once_with(result.url)

@pytest.mark.parametrize("typed,spoken", [(False,False),(True,True),(1,False),(True,0),(None,False)])
def test_denied(typed,spoken):
    launch, confirm = Mock(), Mock()
    assert BrowserController(launch=launch,confirm=confirm).execute("registered","github",typed=typed,spoken=spoken).status == "rejected"
    launch.assert_not_called(); confirm.assert_not_called()

@pytest.mark.parametrize("approval", [False,None,1,"YES"])
def test_cancelled(approval):
    launch=Mock()
    assert BrowserController(launch=launch,confirm=lambda _:approval).execute("web","Python",typed=True).status == "cancelled"
    launch.assert_not_called()

@pytest.mark.parametrize("operation,value", [("registered","unknown"),("website","http://github.com"),("web",""),("unknown","github")])
def test_invalid(operation,value):
    launch,confirm=Mock(),Mock()
    assert BrowserController(launch=launch,confirm=confirm).execute(operation,value,typed=True).status == "rejected"
    launch.assert_not_called(); confirm.assert_not_called()

def test_failed():
    assert BrowserController(launch=lambda _:False).execute("registered","github",typed=True).status == "failed"

def test_exception():
    assert BrowserController(launch=Mock(side_effect=OSError)).execute("registered","github",typed=True).status == "failed"
