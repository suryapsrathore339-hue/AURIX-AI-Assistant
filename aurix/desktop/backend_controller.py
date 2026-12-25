"""Lifecycle controller for desktop backend."""
from PySide6.QtCore import QObject, QThread, Signal, Slot, Qt
from aurix.desktop.backend import BackendWorker

class BackendController(QObject):
    speech_started = Signal(str, float)
    speech_finished = Signal()
    mouth_motion = Signal(object)
    wake_detected = Signal()
    ready = Signal()
    startup_failed = Signal(str)
    completed = Signal(int, str)
    failed = Signal(int)
    stopped = Signal()
    voice_status = Signal(str)
    transcribed = Signal(int, str)
    _listen_requested = Signal(int)
    _execute_requested = Signal(int, str)
    _shutdown_requested = Signal()

    def __init__(self, factory, parent=None):
        super().__init__(parent)
        self._ready = self._closing = self._started = self._busy = False
        self._thread = QThread(self)
        self._worker = BackendWorker(factory)
        self._worker.moveToThread(self._thread)
        queued = Qt.ConnectionType.QueuedConnection
        self._thread.started.connect(self._worker.initialize, queued)
        self._execute_requested.connect(self._worker.execute, queued)
        self._listen_requested.connect(self._worker.listen, queued)
        self._worker.mouth_motion.connect(self.mouth_motion)
        self._worker.speech_started.connect(self.speech_started)
        self._worker.speech_finished.connect(self.speech_finished)
        self._worker.wake_detected.connect(self.wake_detected)
        self._worker.voice_status.connect(self.voice_status)
        self._worker.transcribed.connect(self.transcribed)
        self._shutdown_requested.connect(self._worker.shutdown, queued)
        self._worker.ready.connect(self._on_ready)
        self._worker.startup_failed.connect(self._on_startup_failed)
        self._worker.completed.connect(self._on_completed)
        self._worker.failed.connect(self._on_failed)
        self._worker.stopped.connect(self._thread.quit, Qt.ConnectionType.DirectConnection)
        self._thread.finished.connect(self._worker.deleteLater)
        self._thread.finished.connect(self._on_stopped)

    @property
    def is_ready(self):
        return self._ready and not self._closing

    @property
    def is_busy(self):
        return self._busy

    @property
    def is_running(self):
        return self._thread.isRunning()

    def start(self):
        if not self._started and not self._closing:
            self._started = True
            self._thread.start()

    def submit(self, request_id, text):
        if not self.is_ready or self._busy:
            return False
        self._busy = True
        self._execute_requested.emit(request_id, text)
        return True

    def listen(self, request_id):
        if not self.is_ready or self._busy:
            return False
        self._busy = True
        self._listen_requested.emit(request_id)
        return True

    def shutdown(self):
        if self._closing:
            return
        self._closing = True
        self._ready = False
        if self._started:
            self._shutdown_requested.emit()
        else:
            self.stopped.emit()

    @Slot()
    def _on_ready(self):
        if not self._closing:
            self._ready = True
            self.ready.emit()

    @Slot(str)
    def _on_startup_failed(self, error):
        self._ready = False
        self.startup_failed.emit(error)
        self.shutdown()

    @Slot(int, str)
    def _on_completed(self, request_id, response):
        self._busy = False
        self.completed.emit(request_id, response)

    @Slot(int)
    def _on_failed(self, request_id):
        self._busy = False
        self.failed.emit(request_id)

    @Slot()
    def _on_stopped(self):
        self._ready = self._busy = False
        self._closing = True
        self.stopped.emit()
