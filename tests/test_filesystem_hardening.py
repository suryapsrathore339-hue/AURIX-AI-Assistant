import pytest
from aurix.automation.filesystem import RootPolicy, PathResolver, FileSearch, SearchQuery, PathDenied
from aurix.automation.filesystem.policy import check_component
from aurix.automation.filesystem.search_baseline import FileSearch as Baseline, SearchQuery as OldQuery

@pytest.mark.parametrize('name',['a/b','a\\b','/a','\\a','a/b/c','a\\b\\c'])
def test_separator(name):
    with pytest.raises(PathDenied): check_component(name)

@pytest.mark.parametrize('order',['recent','largest','relevance'])
@pytest.mark.parametrize('limit',[1,3,10,100])
def test_equivalence(tmp_path,order,limit):
    for i in range(20): (tmp_path/f'file{i}.txt').write_bytes(b'x'*i)
    r=PathResolver(RootPolicy({'demo':tmp_path}))
    a=Baseline(r).search('demo',OldQuery(order=order,limit=limit))
    b=FileSearch(r).search('demo',SearchQuery(order=order,limit=limit))
    assert [x.relative for x in a.matches]==[x.relative for x in b.matches]
    assert b.complete

@pytest.mark.parametrize('name',['.env','.ssh','secrets.json','private.pem','.hidden.txt'])
def test_exclusion(tmp_path,name):
    (tmp_path/name).write_text('secret')
    (tmp_path/'safe.txt').write_text('safe')
    r=FileSearch(PathResolver(RootPolicy({'demo':tmp_path}))).search('demo')
    assert r.complete and [x.relative for x in r.matches]==['safe.txt']

@pytest.mark.parametrize('field',['timeout','modified_after'])
def test_huge_number(field):
    with pytest.raises(ValueError): SearchQuery(**{field:10**1000})
