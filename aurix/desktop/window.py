"""AURIX native window. Later phases attach an adapter to the existing core."""
from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import (
    QButtonGroup, QFrame, QHBoxLayout, QLabel, QMainWindow, QPushButton,
    QStackedWidget, QVBoxLayout, QWidget,
)

from .pages import heading, settings_page, system_page
from .chat import ChatPage
from .theme import stylesheet


class DesktopWindow(QMainWindow):
    def __init__(self, *, preview: bool = False, factory=None) -> None:
        super().__init__()
        self.setWindowTitle("AURIX — Personal Executive")
        self.setMinimumSize(720, 480)
        self.resize(1120, 700)
        self.theme = "dark"
        self.preview = preview
        self._make_ui()
        self.apply_theme("dark")
        self.navigate(0)
        self.backend = None
        self._closing_backend = False
        self.authorization = None
        if factory is not None and not preview:
            from .backend_controller import BackendController
            from .factory import create_assistant
            if factory is create_assistant:
                from .authorization import AuthorizationBridge
                self.authorization = AuthorizationBridge(self)
                factory = lambda: create_assistant(self.authorization.confirm)
            self.backend = BackendController(factory, self)
            self.backend.mouth_motion.connect(self.chat.avatar.set_envelope)
            self.backend.speech_started.connect(self.chat.avatar.start)
            self.backend.speech_finished.connect(self.chat.avatar.stop)
            self.backend.ready.connect(self._backend_ready)
            self.backend.startup_failed.connect(self._backend_error)
            self.backend.completed.connect(self.chat.complete)
            self.backend.failed.connect(self.chat.fail)
            self.backend.wake_detected.connect(self._listen)
            self.backend.voice_status.connect(self.mic_status.setText)
            self.backend.transcribed.connect(self._voice_transcribed)
            self.chat.status_changed.connect(self._refresh_mic)
            self.backend.completed.connect(lambda *_: self._refresh_mic())
            self.backend.failed.connect(lambda *_: self._refresh_mic())
            self.backend.stopped.connect(self._backend_stopped)
            self.chat.request_submitted.connect(self._submit_backend)
            self.state_label.setText("Starting intelligence engine…")
            self.backend.start()

    def _backend_ready(self):
        if not self._closing_backend:
            self.chat.set_mode("connected")
            self._refresh_mic()

    def _refresh_mic(self, *_):
        self.mic_button.setEnabled(bool(self.backend and self.backend.is_ready
            and not self.backend.is_busy and self.chat.model.active is None))

    def _listen(self):
        if not self.backend or not self.backend.is_ready or self.backend.is_busy:
            return
        request_id = self.chat.model.submit("[Voice request]")
        if request_id is None:
            return
        self.chat._refresh()
        if not self.backend.listen(request_id):
            self.chat.fail(request_id)
        self._refresh_mic()

    def _voice_transcribed(self, request_id, text):
        if self.chat.model.replace_voice_prompt(request_id, text):
            self.chat._refresh()

    def _backend_error(self, error):
        self.state_label.setText(f"Backend startup failed: {error}")

    def _submit_backend(self, request_id, text):
        if not self.backend.submit(request_id, text):
            self.chat.fail(request_id)

    def _backend_stopped(self):
        if self._closing_backend:
            self.close()

    def closeEvent(self, event):
        if self.backend is not None and self.backend.is_running:
            event.ignore()
            self._closing_backend = True
            if self.authorization is not None:
                self.authorization.close()
            self.chat.setEnabled(False)
            self.state_label.setText("Waiting for backend shutdown…")
            self.backend.shutdown()
            return
        super().closeEvent(event)

    def _make_ui(self) -> None:
        root = QWidget()
        root.setObjectName("root")
        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)
        main = QHBoxLayout()
        main.setContentsMargins(0, 0, 0, 0)
        main.setSpacing(0)
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(198)
        nav_layout = QVBoxLayout(sidebar)
        nav_layout.setContentsMargins(16, 24, 16, 18)
        nav_layout.setSpacing(9)
        nav_layout.addWidget(heading("A U R I X", "brand"))
        nav_layout.addWidget(heading("Personal executive", "muted"))
        nav_layout.addSpacing(22)
        self.navigation = QButtonGroup(self)
        self.navigation.setExclusive(True)
        self.nav_buttons = []
        for index, name in enumerate(("Conversation", "System", "Settings")):
            button = QPushButton(name)
            button.setObjectName("nav")
            button.setCheckable(True)
            button.setAccessibleName(name)
            button.setToolTip(f"{name} (Ctrl+{index+1})")
            self.navigation.addButton(button, index)
            nav_layout.addWidget(button)
            self.nav_buttons.append(button)
            shortcut = QAction(name, self)
            shortcut.setShortcut(QKeySequence(f"Ctrl+{index+1}"))
            shortcut.triggered.connect(lambda checked=False, n=index: self.navigate(n))
            self.addAction(shortcut)
        self.navigation.idClicked.connect(self.navigate)
        nav_layout.addStretch(1)
        nav_layout.addWidget(heading("Desktop foundation", "muted"))
        main.addWidget(sidebar)
        self.stack = QStackedWidget()
        self.stack.setObjectName("content")
        self.chat = ChatPage(preview=self.preview)
        import os
        from .preferences import settings
        store = settings()
        enabled = not self.preview and store.value('avatar_voice', False, type=bool)
        self.chat.avatar.voice.setChecked(enabled)
        self.chat.avatar.voice.setEnabled(not self.preview)
        os.environ['AURIX_AVATAR_VOICE'] = 'true' if enabled else 'false'
        def set_voice(value):
            store.setValue('avatar_voice', value)
            os.environ['AURIX_AVATAR_VOICE'] = 'true' if value else 'false'
        self.chat.avatar.voice.toggled.connect(set_voice)
        self.stack.addWidget(self.chat)
        self.stack.addWidget(system_page())
        settings, self.theme_selector = settings_page()
        self.stack.addWidget(settings)
        self.theme_selector.currentIndexChanged.connect(self._theme_changed)
        main.addWidget(self.stack, 1)
        root_layout.addLayout(main, 1)
        footer = QFrame()
        footer.setObjectName("statusbar")
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(18, 8, 18, 8)
        self.state_label = heading("Frontend ready · backend not connected", "accent")
        self.state_label.setAccessibleName("Application status")
        footer_layout.addWidget(self.state_label, 1)
        self.mic_status = heading("Microphone off", "muted")
        self.mic_button = QPushButton("Speak")
        self.mic_button.setEnabled(False)
        self.mic_button.clicked.connect(self._listen)
        footer_layout.addWidget(self.mic_button)
        footer_layout.addWidget(self.mic_status, 0, Qt.AlignmentFlag.AlignRight)
        root_layout.addWidget(footer)
        self.setCentralWidget(root)
        self.chat.status_changed.connect(self.state_label.setText)
        if self.preview:
            self.state_label.setText("Preview · local echo only")

    def navigate(self, index: int) -> None:
        if type(index) is not int or not 0 <= index < self.stack.count():
            return
        self.stack.setCurrentIndex(index)
        self.nav_buttons[index].setChecked(True)

    def _theme_changed(self, index: int) -> None:
        theme = self.theme_selector.itemData(index)
        if theme in ("dark", "light"):
            self.apply_theme(theme)

    def apply_theme(self, theme: str) -> None:
        if theme not in ("dark", "light"):
            raise ValueError("Unsupported theme")
        self.theme = theme
        self.setStyleSheet(stylesheet(theme))
        self.chat.apply_theme(theme)
        index = self.theme_selector.findData(theme)
        if self.theme_selector.currentIndex() != index:
            previous = self.theme_selector.blockSignals(True)
            try:
                self.theme_selector.setCurrentIndex(index)
            finally:
                self.theme_selector.blockSignals(previous)
