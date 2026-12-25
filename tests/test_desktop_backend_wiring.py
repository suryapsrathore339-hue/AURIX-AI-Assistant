import os
import time
import pytest


def test_connected_window():
    os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
    widgets = pytest.importorskip('PySide6.QtWidgets')
    from aurix.desktop.window import DesktopWindow
    app = widgets.QApplication.instance() or widgets.QApplication([])
    class Fake:
        def process_command(self, text, *, typed, spoken):
            assert typed and not spoken
            return 'actual reply: ' + text
    def wait(predicate):
        deadline = time.monotonic() + 5
        while not predicate() and time.monotonic() < deadline:
            app.processEvents()
            time.sleep(.01)
        assert predicate()
    window = DesktopWindow(factory=Fake)
    window.show()
    try:
        wait(lambda: window.chat.mode == 'connected')
        window.chat.composer.setPlainText('hello')
        window.chat.submit()
        wait(lambda: window.chat.model.active is None)
        assert window.chat.model.messages[-1].text == 'actual reply: hello'
    finally:
        window.close()
        wait(lambda: not window.backend.is_running)
        app.processEvents()
        window.close()
