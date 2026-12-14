from unittest.mock import patch
from dataclasses import FrozenInstanceError
import pytest
from aurix.automation.discovery import ApplicationDiscovery
from aurix.automation.launcher import ApplicationLauncher, LaunchStatus

@pytest.fixture
def setup(tmp_path):
    path = tmp_path / 'System32' / 'notepad.exe'
    path.parent.mkdir()
    path.touch()
    return ApplicationLauncher(ApplicationDiscovery(roots={'SYSTEMROOT': str(tmp_path)})), path

@pytest.mark.parametrize('alias', ['notepad', ' NOTEPAD ', 'नोटपैड'])
def test_launch(setup, alias):
    launcher, path = setup
    with patch('aurix.automation.launcher.subprocess.Popen') as popen:
        popen.return_value.pid = 123
        result = launcher.launch(alias)
        assert result.status is LaunchStatus.LAUNCHED
        assert result.pid == 123
        assert result.executable == path
        assert result.elapsed_ms >= 0
        assert popen.call_args.args == ([str(path)],)
        assert popen.call_args.kwargs['shell'] is False
        assert popen.call_args.kwargs['executable'] == str(path)
        assert popen.call_args.kwargs['cwd'] == str(path.parent)

@pytest.mark.parametrize('alias', [None, 42, '', 'terminal', 'powershell', 'notepad.exe', 'notepad & calc', 'notepad --help', 'C:/Windows/notepad.exe', 'notepad; calc'])
def test_reject(setup, alias):
    with patch('aurix.automation.launcher.subprocess.Popen') as popen:
        assert setup[0].launch(alias).status is LaunchStatus.NOT_APPROVED
        popen.assert_not_called()

def test_missing(setup):
    with patch('aurix.automation.launcher.subprocess.Popen') as popen:
        assert setup[0].launch('firefox').status is LaunchStatus.NOT_AVAILABLE
        popen.assert_not_called()

def test_deleted_after_discovery(setup):
    launcher, path = setup
    assert launcher.discovery.find('notepad') == path
    path.unlink()
    with patch('aurix.automation.launcher.subprocess.Popen') as popen:
        assert launcher.launch('notepad').status is LaunchStatus.NOT_AVAILABLE
        popen.assert_not_called()

@pytest.mark.parametrize('error', [PermissionError, FileNotFoundError, OSError, ValueError])
def test_failure(setup, error):
    with patch('aurix.automation.launcher.subprocess.Popen', side_effect=error):
        result = setup[0].launch('notepad')
        assert result.status is LaunchStatus.FAILED
        assert result.pid is None

def test_immutable(setup):
    result = setup[0].launch('unknown')
    with pytest.raises(FrozenInstanceError):
        result.pid = 42
