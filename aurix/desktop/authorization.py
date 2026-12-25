"""Fail-closed GUI confirmation bridge."""
from threading import Event, Lock
from PySide6.QtCore import QObject, Signal, Slot, Qt, QTimer
from PySide6.QtWidgets import QMessageBox

class AuthorizationBridge(QObject):
    requested = Signal(object)

    def __init__(self, parent=None, timeout=30):
        super().__init__(parent)
        self.timeout = timeout
        self._lock = Lock()
        self._closed = False
        self._pending = None
        self._dialog = None
        self.requested.connect(self._show, Qt.ConnectionType.QueuedConnection)

    def confirm(self, command):
        request = {"event": Event(), "approved": False, "command": command}
        with self._lock:
            if self._closed or self._pending is not None:
                return False
            self._pending = request
        self.requested.emit(request)
        request["event"].wait(self.timeout)
        with self._lock:
            approved = request["approved"] is True and not self._closed
            if self._pending is request:
                self._pending = None
            return approved

    @Slot(object)
    def _show(self, request):
        with self._lock:
            if self._closed or self._pending is not request:
                return
        box = QMessageBox(self.parent())
        box.setWindowTitle("AURIX — Authorization")
        box.setTextFormat(Qt.TextFormat.PlainText)
        box.setText("Allow this operation?\n" + request["command"].name)
        box.setInformativeText(request["command"].description)
        box.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        box.setDefaultButton(QMessageBox.StandardButton.No)
        box.setEscapeButton(QMessageBox.StandardButton.No)
        self._dialog = box
        timer = QTimer(box)
        timer.setSingleShot(True)
        timer.timeout.connect(box.reject)
        timer.start(max(1, int(self.timeout * 1000)))
        result = box.exec()
        timer.stop()
        self._dialog = None
        with self._lock:
            if self._pending is request and not self._closed:
                request["approved"] = result == QMessageBox.StandardButton.Yes
                request["event"].set()
        box.deleteLater()

    def close(self):
        with self._lock:
            self._closed = True
            if self._pending is not None:
                self._pending["approved"] = False
                self._pending["event"].set()
        if self._dialog is not None:
            self._dialog.reject()
