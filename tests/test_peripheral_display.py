import pytest
from aurix.automation.peripherals.display_provider import normalize
@pytest.mark.parametrize("rect",[(0,0,1920,1080),(-1920,0,0,1080),(0,0,1536,864),(1,2,3,4)])
def test_dimensions(rect):
    assert normalize("Display",rect,True)["desktop_width"]==rect[2]-rect[0]
@pytest.mark.parametrize("rect",[(0,0,0,1),(0,0,1,0),(0,0,-1,1),(0,0,1),(0,0,True,1)])
def test_invalid(rect):
    assert normalize("Display",rect,True) is None
