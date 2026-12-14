import pytest
from dataclasses import FrozenInstanceError, replace
from aurix.automation.registry import ApplicationRegistry, APPROVED

@pytest.mark.parametrize('alias,expected', [('Chrome','chrome'),(' GOOGLE   CHROME ','chrome'),('क्रोम','chrome'),('नोटपैड','notepad'),('calc','calculator'),('VS Code','vscode'),('Microsoft Edge','edge'),('Mozilla Firefox','firefox'),('Windows Explorer','file_explorer'),('Task Manager','task_manager')])
def test_alias(alias, expected):
    assert ApplicationRegistry().get(alias).id == expected

@pytest.mark.parametrize('alias', [None, 42, '', 'terminal', 'powershell', 'chrome.exe', 'chrome & calc', 'x'*501])
def test_unknown(alias):
    assert ApplicationRegistry().get(alias) is None

def test_inventory():
    assert len(ApplicationRegistry().all()) == 8

def test_immutable():
    with pytest.raises(FrozenInstanceError):
        APPROVED[0].id = 'other'

def test_duplicate():
    with pytest.raises(ValueError):
        ApplicationRegistry((APPROVED[0], APPROVED[0]))

def test_collision():
    with pytest.raises(ValueError):
        ApplicationRegistry((APPROVED[0], replace(APPROVED[1], aliases=('chrome',))))
