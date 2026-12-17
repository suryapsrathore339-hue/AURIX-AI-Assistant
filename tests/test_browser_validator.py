import pytest
from aurix.automation.browser import validate_url

@pytest.mark.parametrize("url", ["https://github.com", "https://python.org/a?x=1#b", "https://www.google.com:443", "https://example.com/a%20b", "https://a-b.example.com", "https://123.example.com"])
def test_valid(url):
    assert validate_url(url) == url

@pytest.mark.parametrize("url", [None, 1, "", "http://github.com", "javascript:alert(1)", "file:///C:/Windows", "data:text/html,x", "https://github.com@evil.com", "https://user:pass@github.com", "https://localhost", "https://127.0.0.1", "https://192.168.1.1", "https://[::1]", "https://2130706433", "https://0x7f000001", "https://127.1", "https://foo.local", "https://foo.internal", "https://foo.lan", "https://foo.home", "https://foo.onion", "https://github.com:80", "https://github.com:0443", "https://github.com:", "https://github.com.", "https://-foo.com", "https://foo-.com", "https://foo..com", "https://foo_bar.com", "https://%67ithub.com", "https://github.com/%00", "https://github.com/%0a", "https://github.com/%5C", "https://github.com/%zz", "https://github.com/a b", "https://github.com/\\evil", "https://github.com/é", " https://github.com", "https://github.com/"+"a"*2048])
def test_invalid(url):
    with pytest.raises(ValueError):
        validate_url(url)
