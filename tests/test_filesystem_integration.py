import pytest
from aurix.handlers.filesystem import FilesystemHandler

@pytest.fixture
def root(tmp_path):
    (tmp_path/'Report.txt').write_text('hello')
    return tmp_path

@pytest.mark.parametrize('text',['find Report in docs','find txt files in docs','recent files in docs','large files in docs','show files in docs'])
def test_search(root,text):
    assert 'Report.txt' in FilesystemHandler({'docs':root}).handle(text)

def test_disabled():
    assert 'disabled' in FilesystemHandler({}).handle('show authorized folders')

def test_roots(root):
    assert 'docs' in FilesystemHandler({'docs':root}).handle('show authorized folders')

def test_copy(root):
    h=FilesystemHandler({'docs':root},lambda _:True)
    assert h.handle('copy "Report.txt" to "Copy.txt" in docs').startswith('completed')
    assert (root/'Copy.txt').read_text()=='hello'

@pytest.mark.parametrize('approval',[False,None,1,'YES'])
def test_cancel(root,approval):
    h=FilesystemHandler({'docs':root},lambda _:approval)
    assert h.handle('create folder "New" in docs').startswith('cancelled')
    assert not (root/'New').exists()

def test_exception(root):
    def fail(_): raise EOFError()
    assert FilesystemHandler({'docs':root},fail).handle('create folder "New" in docs').startswith('cancelled')

def test_traversal(root):
    assert 'rejected' in FilesystemHandler({'docs':root}).handle('file info "../outside" in docs')

def test_unknown(root):
    assert 'rejected' in FilesystemHandler({'docs':root}).handle('show files in unknown')

def test_legacy(root):
    assert FilesystemHandler({'docs':root}).handle('battery') is None
