import os
import pytest
from aurix.automation.filesystem import FileSearch, SearchQuery, RootPolicy, PathResolver, PathDenied

@pytest.fixture
def search(tmp_path):
    root = tmp_path / 'allowed'
    root.mkdir()
    (root/'nested').mkdir()
    for name,size in [('resume.pdf',10),('resume_final.pdf',20),('old_resume.pdf',30),('notes.txt',40),('nested/code.py',50),('.hidden.pdf',60),('.env',70)]:
        (root/name).write_bytes(b'x'*size)
    return root, FileSearch(PathResolver(RootPolicy({'docs':root})))

@pytest.mark.parametrize('kwargs',[{'limit':0},{'limit':101},{'limit':True},{'max_depth':16},{'max_depth':-1},{'max_entries':0},{'max_entries':50001},{'timeout':0},{'timeout':6},{'timeout':float('nan')},{'min_size':-1},{'modified_after':float('inf')},{'order':'bad'},{'name':'../x'},{'name':None},{'extension':'pdf'},{'extension':'.'},{'name':'x'*256}])
def test_invalid(kwargs):
    with pytest.raises(ValueError): SearchQuery(**kwargs)

def test_rank(search):
    _,s=search
    assert [m.score for m in s.search('docs',SearchQuery(name='resume')).matches]==[100,80,60]

def test_extension(search):
    _,s=search
    assert len(s.search('docs',SearchQuery(extension='.PDF')).matches)==3

def test_top_k(search):
    _,s=search
    assert len(s.search('docs',SearchQuery(limit=2)).matches)==2

def test_largest(search):
    _,s=search
    assert s.search('docs',SearchQuery(order='largest',limit=1)).matches[0].size==50

def test_recent(search):
    root,s=search
    os.utime(root/'resume.pdf',(2000000000,2000000000))
    assert s.search('docs',SearchQuery(order='recent',limit=1)).matches[0].relative=='resume.pdf'

def test_size(search):
    _,s=search
    assert len(s.search('docs',SearchQuery(min_size=40)).matches)==2

def test_combined(search):
    _,s=search
    assert len(s.search('docs',SearchQuery(name='resume',extension='.pdf',min_size=20)).matches)==2

def test_depth(search):
    _,s=search
    r=s.search('docs',SearchQuery(max_depth=0))
    assert not r.complete and 'depth_limit' in r.reasons

def test_budget(search):
    _,s=search
    r=s.search('docs',SearchQuery(max_entries=1))
    assert r.visited==1 and not r.complete

def test_timeout(search):
    _,s=search
    ticks=iter(range(100))
    s.clock=lambda: next(ticks)
    assert 'timeout' in s.search('docs',SearchQuery(timeout=.1)).reasons

def test_unknown(search):
    _,s=search
    with pytest.raises(PathDenied): s.search('unknown')

def test_escape(search):
    _,s=search
    with pytest.raises(PathDenied): s.search('docs',relative='../outside')

def test_nested(search):
    _,s=search
    assert s.search('docs',relative='nested').matches[0].relative=='nested/code.py'

def test_hardlink(search):
    root,s=search
    os.link(root/'resume.pdf',root/'alias.pdf')
    assert all(m.relative not in ('resume.pdf','alias.pdf') for m in s.search('docs').matches)

def test_link(search):
    root,s=search
    try: (root/'link.pdf').symlink_to(root/'resume.pdf')
    except OSError: pytest.skip('Symlink creation unavailable')
    assert all(m.relative!='link.pdf' for m in s.search('docs').matches)

def test_empty(search):
    _,s=search
    assert not s.search('docs',SearchQuery(name='nonexistent')).matches
