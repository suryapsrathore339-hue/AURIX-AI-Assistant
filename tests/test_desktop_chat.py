import os
import pytest


@pytest.fixture(scope="module")
def qtapp():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    widgets = pytest.importorskip("PySide6.QtWidgets")
    return widgets.QApplication.instance() or widgets.QApplication([])


@pytest.fixture
def chat(qtapp):
    from aurix.desktop.chat import ChatPage
    page = ChatPage()
    yield page
    page.close()
    page.deleteLater()
    qtapp.processEvents()


def test_disconnected(chat):
    assert not chat.composer.isEnabled()
    assert not chat.send_button.isEnabled()
    chat.composer.setPlainText("hello")
    chat.submit()
    assert not chat.model.messages


def test_connected_roundtrip(chat):
    calls = []
    chat.request_submitted.connect(lambda ident, message: calls.append((ident, message)))
    chat.set_mode("connected")
    chat.composer.setPlainText("मुझे समझना है।")
    chat.send_button.click()
    assert len(calls) == 1
    ident, text = calls[0]
    assert text == "मुझे समझना है।"
    assert not chat.send_button.isEnabled()
    assert not chat.clear_button.isEnabled()
    assert not chat.complete(ident + 1, "Wrong")
    assert chat.complete(ident, "<b>Plain text</b>")
    assert "<b>Plain text</b>" in chat.transcript.toPlainText()
    assert chat.composer.isEnabled()


def test_preview(chat):
    chat.set_mode("preview")
    chat.composer.setPlainText("Hello")
    chat.submit()
    chat._timer.stop()
    chat._preview_reply()
    assert "PREVIEW ECHO" in chat.transcript.toPlainText()
    assert chat.model.messages[-1].role == "preview"
    chat.clear_button.click()
    assert not chat.model.messages


def test_theme_preserves_messages(chat):
    chat.set_mode("connected")
    chat.composer.setPlainText("Hello")
    chat.submit()
    chat.complete(chat.model.active, "Hi")
    chat.apply_theme("light")
    assert "Hi" in chat.transcript.toPlainText()
    assert chat.theme == "light"


def test_overlength(chat):
    chat.set_mode("connected")
    chat.composer.setPlainText("x" * 4097)
    assert not chat.send_button.isEnabled()
    chat.submit()
    assert chat.model.active is None
