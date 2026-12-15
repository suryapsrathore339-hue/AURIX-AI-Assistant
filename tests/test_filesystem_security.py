import os
import pytest
from aurix.automation.filesystem import PathDenied, RootPolicy, PathResolver


@pytest.fixture
def setup(tmp_path):
    root = tmp_path / 'allowed'
    root.mkdir()
    (root / 'nested').mkdir()
    (root / 'nested' / 'report.pdf').write_text('test')
    return root, PathResolver(RootPolicy({'docs': root}))


@pytest.mark.parametrize('name', ['..', '../outside', 'nested/../x', '.', '/etc',
    r'C:\Windows', 'C:relative', r'\\server\share', r'\\?\C:\x',
    r'\\.\device', 'file.txt:stream', 'NUL', 'CON.txt', 'COM1', 'LPT9.txt',
    'file.', 'file ', 'a//b', 'nested/', 'a\x00b', 'a\nb', 'a?b', 'a*b',
    'a|b', 'a<b', 'a>b', 'a"b', '.env', '.env.local', '.ssh/key', '.git/config',
    'AppData/x', 'Windows/x', 'Program Files/x', 'credentials.json', 'secrets.json',
    'private.pem', 'private.key', 'id_rsa', 'vault.kdbx', 'a'*1025, None, 123])
def test_reject(setup, name):
    with pytest.raises(PathDenied):
        setup[1].resolve('docs', name, allow_missing=True)


def test_existing(setup):
    root, resolver = setup
    result = resolver.resolve('DOCS', r'nested\report.pdf')
    assert result.exists and result.path == root / 'nested' / 'report.pdf'


def test_root(setup):
    assert setup[1].resolve('docs').path == setup[0]


def test_missing(setup):
    with pytest.raises(PathDenied):
        setup[1].resolve('docs', 'missing')


def test_new(setup):
    result = setup[1].resolve('docs', 'nested/new.txt', allow_missing=True)
    assert not result.exists and not result.path.exists()


def test_missing_parent(setup):
    with pytest.raises(PathDenied):
        setup[1].resolve('docs', 'missing/new.txt', allow_missing=True)


def test_unknown(setup):
    with pytest.raises(PathDenied):
        setup[1].resolve('unknown')


def test_file_parent(setup):
    with pytest.raises(PathDenied):
        setup[1].resolve('docs', 'nested/report.pdf/new', allow_missing=True)


def test_link(setup, tmp_path):
    root, resolver = setup
    outside = tmp_path / 'outside'
    outside.mkdir()
    try:
        (root / 'link').symlink_to(outside, target_is_directory=True)
    except OSError:
        pytest.skip('Symlink creation unavailable')
    with pytest.raises(PathDenied):
        resolver.resolve('docs', 'link/new', allow_missing=True)


def test_hardlink(setup):
    root, resolver = setup
    try:
        os.link(root / 'nested/report.pdf', root / 'alias.pdf')
    except OSError:
        pytest.skip('Hard link creation unavailable')
    with pytest.raises(PathDenied):
        resolver.resolve('docs', 'alias.pdf')


def test_duplicate(setup):
    with pytest.raises(PathDenied):
        RootPolicy({'docs': setup[0], 'DOCS': setup[0]})


def test_no_default_roots():
    with pytest.raises(PathDenied):
        PathResolver(RootPolicy({})).resolve('docs')
