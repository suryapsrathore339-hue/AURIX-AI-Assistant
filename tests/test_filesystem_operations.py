import pytest
from aurix.automation.filesystem import RootPolicy, PathResolver, FileOperations

@pytest.fixture
def env(tmp_path):
    root=tmp_path/'allowed'; root.mkdir()
    (root/'report.pdf').write_bytes(b'example')
    return root, PathResolver(RootPolicy({'docs':root}))

@pytest.mark.parametrize('name',['../outside','/outside','C:relative','.env','NUL','a:stream','AppData/x','missing.txt','nested/missing.txt'])
@pytest.mark.parametrize('op',['info','open','copy'])
def test_denied(env,name,op):
    root,r=env
    assert FileOperations(r,lambda _:True).execute(op,'docs',name,'new.txt').status=='rejected'

@pytest.mark.parametrize('op',['mkdir','copy'])
@pytest.mark.parametrize('answer',[False,None,1,'YES'])
def test_confirmation(env,op,answer):
    root,r=env
    assert FileOperations(r,lambda _:answer).execute(op,'docs','new' if op=='mkdir' else 'report.pdf','new').status=='cancelled'
    assert not (root/'new').exists()

def test_info(env):
    root,r=env
    assert FileOperations(r).execute('info','docs','report.pdf').size==7

def test_copy(env):
    root,r=env
    assert FileOperations(r,lambda _:True).execute('copy','docs','report.pdf','new.pdf').status=='completed'
    assert (root/'new.pdf').read_bytes()==b'example'

def test_mkdir(env):
    root,r=env
    assert FileOperations(r,lambda _:True).execute('mkdir','docs','new').status=='completed'
    assert (root/'new').is_dir()

def test_conflict(env):
    root,r=env
    assert FileOperations(r,lambda _:True).execute('copy','docs','report.pdf','report.pdf').status=='conflict'

def test_changed(env):
    root,r=env
    def confirm(_):
        (root/'report.pdf').write_bytes(b'changed content'); return True
    assert FileOperations(r,confirm).execute('copy','docs','report.pdf','new.pdf').status=='stale'
    assert not (root/'new.pdf').exists()

def test_open(env):
    root,r=env; calls=[]
    assert FileOperations(r,opener=calls.append).execute('open','docs','report.pdf').status=='requested'
    assert calls==[str(root/'report.pdf')]

def test_executable(env):
    root,r=env; (root/'run.exe').touch()
    assert FileOperations(r,opener=lambda _:pytest.fail('opened')).execute('open','docs','run.exe').status=='rejected'

def test_delete(env):
    root,r=env
    assert FileOperations(r).execute('delete','docs','report.pdf').status=='rejected'
