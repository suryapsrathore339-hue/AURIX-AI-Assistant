import pytest
from aurix.automation.filesystem.parser import parse

@pytest.mark.parametrize('text,op',[
 ('find Resume in Docs','search'),('find PDF files in Docs','extension'),
 ('recent files in docs','recent'),('large files in docs','largest'),('show files in docs','list'),
 ('file info "A.txt" in docs','info'),('open file "A.txt" in docs','open'),
 ('create folder "Projects" in docs','mkdir'),('copy "A.txt" to "B.txt" in docs','copy'),
 ('move "A.txt" to "B.txt" in docs','move'),('rename "A.txt" to "B.txt" in docs','rename'),
 ('show authorized folders','roots')])
def test_valid(text,op):
    assert parse(text).operation == op

@pytest.mark.parametrize('text',['battery','open chrome','close notepad','help','version','hello','',None,123,'x'*501])
def test_other(text):
    assert parse(text) is None

@pytest.mark.parametrize('text',['copy','move a to b in docs','delete "a" in docs','open file a in docs','find','show files','recent files in C:/','create folder "" in docs','copy "a" to "b" in docs extra','find a\n in docs','rename "a" to "b"','file info "a" in docs; exit'])
def test_invalid(text):
    with pytest.raises(ValueError): parse(text)

def test_case():
    r=parse('COPY "Research Report.PDF" to "New.PDF" in DOCS')
    assert (r.source,r.destination,r.root)==('Research Report.PDF','New.PDF','docs')
