import pytest
from aurix.automation.browser.registry import WEBSITES
from aurix.automation.browser import validate_url

@pytest.mark.parametrize("name", list(WEBSITES))
def test_registry(name):
    assert validate_url(WEBSITES[name]) == WEBSITES[name]

def test_immutable():
    with pytest.raises(TypeError):
        WEBSITES["new"] = "https://example.com"
