import os
import time
import threading
import pytest

@pytest.fixture
def qtapp():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    widgets = pytest.importorskip("PySide6.QtWidgets")
    return widgets.QApplication.instance() or widgets.QApplication([])

def wait(app, predicate):
    deadline = time.monotonic() + 5
    while not predicate() and time.monotonic() < deadline:
        app.processEvents()
        time.sleep(.005)
    assert predicate()

class Fake:
    def __init__(self):
        self.thread = threading.get_ident()
    def process_command(self, text, *, typed, spoken):
        assert threading.get_ident() == self.thread
        assert typed and not spoken
        if text == "error":
            raise RuntimeError()
        return text.upper()

def test_roundtrip(qtapp):
    from aurix.desktop.backend_controller import BackendController
    c = BackendController(Fake)
    replies, errors = [], []
    c.completed.connect(lambda i, t: replies.append((i,t)))
    c.failed.connect(errors.append)
    try:
        assert not c.submit(1,"hello")
        c.start()
        wait(qtapp, lambda: c.is_ready)
        assert c.submit(1,"hello")
        assert not c.submit(2,"other")
        wait(qtapp, lambda: bool(replies))
        assert replies == [(1,"HELLO")]
        assert c.submit(2,"error")
        wait(qtapp, lambda: bool(errors))
        assert errors == [2]
        assert c.submit(3,"x"*501)
        wait(qtapp, lambda: len(errors)==2)
        assert errors == [2,3]
    finally:
        c.shutdown()
        wait(qtapp, lambda: not c.is_running)
        qtapp.processEvents()

def test_startup_failure(qtapp):
    from aurix.desktop.backend_controller import BackendController
    def factory():
        raise RuntimeError()
    c = BackendController(factory)
    errors = []
    c.startup_failed.connect(errors.append)
    try:
        c.start()
        wait(qtapp, lambda: bool(errors))
        assert errors == ["RuntimeError"]
    finally:
        c.shutdown()
        wait(qtapp, lambda: not c.is_running)
        qtapp.processEvents()
