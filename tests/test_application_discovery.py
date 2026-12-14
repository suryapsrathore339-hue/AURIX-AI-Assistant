from aurix.automation.discovery import ApplicationDiscovery
import pytest

@pytest.fixture
def setup(tmp_path):
    root = tmp_path / 'Windows'
    root.mkdir()
    path = root / 'System32' / 'notepad.exe'
    path.parent.mkdir()
    return ApplicationDiscovery(roots={'SystemRoot': str(root)}), path

def test_found(setup):
    d, p = setup
    p.touch()
    assert d.find('notepad') == p.resolve()

def test_missing(setup):
    d, _ = setup
    assert d.find('notepad') is None

def test_cache_revalidation(setup):
    d, p = setup
    p.touch()
    assert d.find('notepad') == p.resolve()
    p.unlink()
    assert d.find('notepad') is None

def test_directory(setup):
    d, p = setup
    p.mkdir()
    assert d.find('notepad') is None

def test_path_ignored(setup, monkeypatch):
    d, p = setup
    other = p.parent.parent / 'notepad.exe'
    other.touch()
    monkeypatch.setenv('PATH', str(other.parent))
    assert d.find('notepad') is None

def test_unknown(setup):
    assert setup[0].find('terminal') is None

def test_relative_root():
    assert ApplicationDiscovery(roots={'SystemRoot':'relative'}).find('notepad') is None

def test_symlink(setup, tmp_path):
    d, p = setup
    outside = tmp_path / 'notepad.exe'
    outside.touch()
    try:
        p.symlink_to(outside)
    except OSError:
        pytest.skip('Symlinks unavailable')
    assert d.find('notepad') is None

def test_inventory(setup):
    assert len(setup[0].inventory()) == 8


@pytest.mark.parametrize("key", ["SYSTEMROOT", "systemroot", "SystemRoot"])
def test_case_insensitive_root(setup, key):
    _, path = setup
    path.touch()
    discovery = ApplicationDiscovery(roots={key: str(path.parent.parent)})
    assert discovery.find("notepad") == path.resolve()


def test_environment_uppercase(setup, monkeypatch):
    _, path = setup
    path.touch()
    monkeypatch.setenv("SYSTEMROOT", str(path.parent.parent))
    assert ApplicationDiscovery().find("notepad") == path.resolve()
