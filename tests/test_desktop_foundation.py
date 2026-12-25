"""Optional Qt regression tests. No display hardware or model needed."""
import os
import pytest

from aurix.desktop.theme import PALETTES, stylesheet


def test_theme_variants():
    assert set(PALETTES) == {"dark", "light"}
    for name, palette in PALETTES.items():
        style = stylesheet(name)
        assert palette.background in style
        assert palette.focus in style
        assert palette.text in style
    assert stylesheet("dark") != stylesheet("light")


def test_unknown_theme():
    with pytest.raises(KeyError):
        stylesheet("unknown")


@pytest.fixture(scope="module")
def qtapp():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    widgets = pytest.importorskip("PySide6.QtWidgets")
    app = widgets.QApplication.instance() or widgets.QApplication([])
    yield app


@pytest.fixture
def window(qtapp):
    from aurix.desktop.window import DesktopWindow
    instance = DesktopWindow()
    yield instance
    instance.close()
    instance.deleteLater()
    qtapp.processEvents()


def test_default_window(window):
    assert window.stack.count() == 3
    assert window.stack.currentIndex() == 0
    assert window.theme == "dark"
    assert "not connected" in window.state_label.text()
    assert window.mic_status.text() == "Microphone off"


@pytest.mark.parametrize("index", [0, 1, 2])
def test_navigation(window, index):
    window.nav_buttons[index].click()
    assert window.stack.currentIndex() == index
    assert window.nav_buttons[index].isChecked()


@pytest.mark.parametrize("index", [-1, 3, True, "2", None])
def test_invalid_navigation(window, index):
    window.navigate(1)
    window.navigate(index)
    assert window.stack.currentIndex() == 1


def test_theme_switch(window):
    window.theme_selector.setCurrentIndex(1)
    assert window.theme == "light"
    assert PALETTES["light"].background in window.styleSheet()
    window.apply_theme("dark")
    assert window.theme_selector.currentData() == "dark"


def test_bad_theme(window):
    with pytest.raises(ValueError):
        window.apply_theme("unknown")
    assert window.theme == "dark"


def test_close(window, qtapp):
    window.show()
    qtapp.processEvents()
    assert window.isVisible()
    window.close()
    qtapp.processEvents()
    assert not window.isVisible()
