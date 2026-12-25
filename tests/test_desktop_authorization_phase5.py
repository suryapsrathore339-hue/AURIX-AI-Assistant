import os
import threading
import pytest
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
pytest.importorskip("PySide6")
from PySide6.QtWidgets import QApplication
from aurix.desktop.authorization import AuthorizationBridge
from aurix.core.command import Command, CommandCategory, PermissionLevel
from aurix.core.security import SecurityManager, SecurityDecision

@pytest.fixture
def app():
    return QApplication.instance() or QApplication([])

def command(permission=PermissionLevel.SENSITIVE):
    return Command("example", lambda: "ok", CommandCategory.AUTOMATION, "Example", permission=permission)

def test_timeout_denies(app):
    bridge = AuthorizationBridge(timeout=.01)
    assert bridge.confirm(command()) is False
    bridge.close()

def test_closed_denies(app):
    bridge = AuthorizationBridge()
    bridge.close()
    assert bridge.confirm(command()) is False

def test_restricted_and_unlisted_denied(app):
    bridge = AuthorizationBridge()
    manager = SecurityManager(confirmation_callback=bridge.confirm)
    assert manager.evaluate(command()) == SecurityDecision.DENY
    assert manager.evaluate(command(PermissionLevel.RESTRICTED)) == SecurityDecision.DENY
    bridge.close()
