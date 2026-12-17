import pytest
from urllib.parse import urlsplit, parse_qs
from aurix.automation.browser import search_url, validate_url

@pytest.mark.parametrize("engine,key", [("web","q"),("youtube","search_query")])
@pytest.mark.parametrize("query", ["machine learning", "C++ & Python", "हिंदी", "a?x=1#b"])
def test_encoding(engine,key,query):
    assert parse_qs(urlsplit(validate_url(search_url(engine,query))).query) == {key:[query]}

@pytest.mark.parametrize("query", [None, "", "  ", "a\nb", "a"*301])
def test_invalid(query):
    with pytest.raises(ValueError):
        search_url("web",query)
