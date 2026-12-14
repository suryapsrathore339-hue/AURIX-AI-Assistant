from types import SimpleNamespace
from unittest.mock import Mock
import pytest
from aurix.automation.processes import ProcessScanner
from aurix.automation.registry import ApplicationRegistry

@pytest.fixture
def scanner():
    d = Mock()
    d.registry = ApplicationRegistry()
    d.inventory.return_value = [(a, r'C:\Apps\chrome.exe' if a.id == 'chrome' else None) for a in d.registry.all()]
    d.find.return_value = r'C:\Apps\chrome.exe'
    return ProcessScanner(d, Mock(), Mock())

@pytest.mark.parametrize('name,exe,count,verified', [('chrome.exe',r'C:\Apps\chrome.exe',1,True),('CHROME.EXE',r'C:\Other\chrome.exe',1,False),('msedgewebview2.exe','',0,False),('codex.exe','',0,False),('ApplicationFrameHost.exe','',0,False),('chrome.exe','',1,False)])
def test_scan(scanner,name,exe,count,verified):
    scanner.iterator.return_value = [SimpleNamespace(info=dict(pid=12,name=name,exe=exe,create_time=1.0))]
    p = scanner.process_factory.return_value
    p.name.return_value = name
    p.exe.return_value = exe
    p.create_time.return_value = 1.0
    p.is_running.return_value = True
    rows = scanner.scan()
    assert len(rows)==count
    if rows: assert rows[0].verified is verified
    scanner.iterator.assert_called_once_with(["pid", "name"])
    assert scanner.process_factory.call_count == count

@pytest.mark.parametrize('suffix,valid', [('Microsoft.WindowsNotepad_11.2609.11.0_x64__8wekyb3d8bbwe\\Notepad\\Notepad.exe',True),('FakeNotepad\\Notepad\\Notepad.exe',False),('Microsoft.WindowsNotepad_11.2609.11.0_x64__8wekyb3d8bbwe\\Other\\Notepad.exe',False)])
def test_package(scanner,monkeypatch,suffix,valid):
    monkeypatch.setenv('ProgramFiles',r'C:\Program Files')
    assert scanner.verify_path('notepad',r'C:\Program Files\WindowsApps'+'\\'+suffix,None) is valid

@pytest.mark.parametrize('created,valid', [(1.0,True),(2.0,False)])
def test_current(scanner,created,valid):
    scanner.iterator.return_value=[SimpleNamespace(info=dict(pid=12,name='chrome.exe',exe=r'C:\Apps\chrome.exe',create_time=1.0))]
    p=scanner.process_factory.return_value
    p.exe.return_value=r'C:\Apps\chrome.exe'
    p.name.return_value='chrome.exe'
    p.create_time.return_value=created
    p.is_running.return_value = True
    identity = scanner.scan()[0]
    from dataclasses import replace
    assert scanner.current(replace(identity, created=1.0)) is valid


@pytest.mark.parametrize("failure", ["gone", "changed_name", "reused", "denied"])
def test_candidate_race(scanner, failure):
    import psutil
    scanner.iterator.return_value = [SimpleNamespace(info=dict(pid=12,name="chrome.exe"))]
    p = scanner.process_factory.return_value
    p.name.return_value = "chrome.exe"
    p.exe.return_value = r"C:\Apps\chrome.exe"
    p.create_time.return_value = 1.0
    p.is_running.return_value = True
    if failure == "gone":
        p.create_time.side_effect = psutil.NoSuchProcess(12)
    elif failure == "changed_name":
        p.name.return_value = "other.exe"
    elif failure == "reused":
        p.is_running.return_value = False
    else:
        p.exe.side_effect = psutil.AccessDenied(12)
    rows = scanner.scan()
    if failure == "denied":
        assert len(rows) == 1 and not rows[0].verified
    else:
        assert not rows
