"""Thread-owned desktop backend."""
from PySide6.QtCore import QObject, Signal, Slot, QTimer
import os

class BackendWorker(QObject):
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

    def __init__(self, factory):
        super().__init__()
        self._factory = factory
        self._assistant = None
        self._closed = False
        self._voice = None
        self._tts = None
        self._wake = None
        self._wake_timer = None

    @Slot()
    def initialize(self):
        if self._closed or self._assistant is not None:
            return
        try:
            self._assistant = self._factory()
        except Exception as exc:
            self.startup_failed.emit(type(exc).__name__)
            return
        self.ready.emit()
        if os.getenv("AURIX_DESKTOP_WAKE", "false") == "true":
            self._wake_timer = QTimer(self)
            self._wake_timer.timeout.connect(self._poll_wake)
            self._resume_wake()

    def _pause_wake(self):
        if self._wake_timer is not None:
            self._wake_timer.stop()
        if self._wake is not None:
            self._wake.stop()

    def _resume_wake(self):
        if self._closed or self._wake_timer is None:
            return
        try:
            if self._wake is None:
                from aurix.desktop.wake import WakeMonitor
                self._wake = WakeMonitor()
            self._wake.start()
            self._wake_timer.start(40)
            self.voice_status.emit("Listening for Hey AURIX…")
        except Exception:
            self._wake_timer.stop()
            self._wake_timer = None
            self.voice_status.emit("Wake word unavailable; use Speak")

    def _poll_wake(self):
        try:
            if self._wake.poll():
                self._pause_wake()
                self.wake_detected.emit()
                # Resume if the GUI cannot accept the request.
                QTimer.singleShot(1500, self._resume_if_idle)
        except Exception:
            self._pause_wake()
            self._wake_timer = None
            self.voice_status.emit("Wake word unavailable; use Speak")

    def _resume_if_idle(self):
        if self._wake_timer is not None and not self._wake_timer.isActive():
            self._resume_wake()

    @Slot(int, str)
    def execute(self, request_id, text):
        if self._closed or self._assistant is None:
            self.failed.emit(request_id)
            return
        self._pause_wake()
        try:
            self._process(request_id, text, spoken=False)
        finally:
            self._resume_wake()

    def _process(self, request_id, text, *, spoken):
        try:
            if not isinstance(text, str) or not text.strip() or len(text) > 500 or "\x00" in text:
                raise ValueError("Invalid command")
            if spoken:
                from aurix.desktop.speech_normalization import normalize_spoken_command
                registry = getattr(self._assistant, "registry", None)
                if registry is not None:
                    text = normalize_spoken_command(text, registry)
            response = self._assistant.process_command(text, typed=not spoken, spoken=spoken)
            if spoken or os.getenv("AURIX_AVATAR_VOICE", "false") == "true":
                try:
                    from aurix.desktop.voice_policy import speak_response
                    from aurix.tts.manager import TTSManager
                    if self._tts is None:
                        from aurix.tts.winrt import WinRTTTS, _play
                        import io, wave
                        def player(data):
                            with wave.open(io.BytesIO(data), "rb") as wav:
                                duration = wav.getnframes() / wav.getframerate()
                            from aurix.desktop.avatar_audio import mouth_envelope
                            self.mouth_motion.emit(mouth_envelope(data))
                            self.voice_status.emit("Speaking locally…")
                            self.speech_started.emit(self._caption_text, duration)
                            try:
                                _play(data)
                            finally:
                                self.speech_finished.emit()
                        self._tts = TTSManager(offline=WinRTTTS(persistent=True, player=player))
                    self.voice_status.emit("Preparing voice…")
                    self._caption_text = str(response)
                    try:
                        speak_response(self._tts, response)
                    finally:
                        self._caption_text = ""
                        self.voice_status.emit("Microphone off")
                except Exception:
                    self.voice_status.emit("Voice playback unavailable")
            self.completed.emit(request_id, str(response))
        except Exception:
            self.failed.emit(request_id)

    @Slot(int)
    def listen(self, request_id):
        if self._closed or self._assistant is None:
            self.failed.emit(request_id)
            return
        try:
            self._pause_wake()
            from aurix.speech.controller import VoiceController
            if self._voice is None:
                self._voice = VoiceController()
            self.voice_status.emit("Listening…")
            result = self._voice.listen()
            if result.is_silent or not result.has_text:
                raise ValueError("No speech detected")
            text = result.text.strip()
            self.transcribed.emit(request_id, text)
            self.voice_status.emit("Processing…")
            self._process(request_id, text, spoken=True)
        except Exception:
            self.failed.emit(request_id)
        finally:
            self.voice_status.emit("Microphone off")
            self._resume_wake()

    @Slot()
    def shutdown(self):
        if self._closed:
            return
        self._closed = True
        try:
            self._pause_wake()
            if self._tts is not None:
                self._tts.close()
        finally:
            self._assistant = None
            self.stopped.emit()
