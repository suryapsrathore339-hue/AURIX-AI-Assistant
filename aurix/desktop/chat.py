"""Native conversation composition and presentation; no intelligence calls."""
from PySide6.QtCore import Qt, Signal, QTimer
from PySide6.QtGui import QColor, QTextCharFormat, QTextCursor, QTextOption
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QPlainTextEdit, QPushButton, QTextEdit, QVBoxLayout, QWidget,
)

from .chat_model import ChatModel, MAX_INPUT
from .pages import heading
from .theme import PALETTES


class Composer(QPlainTextEdit):
    send_requested = Signal()

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and event.modifiers() in (
            Qt.KeyboardModifier.NoModifier, Qt.KeyboardModifier.KeypadModifier,
            Qt.KeyboardModifier.ControlModifier,
        ):
            self.send_requested.emit()
            event.accept()
            return
        super().keyPressEvent(event)


class ChatPage(QWidget):
    request_submitted = Signal(int, str)
    status_changed = Signal(str)

    def __init__(self, *, preview=False):
        super().__init__()
        self.setObjectName("pageBody")
        self.model = ChatModel()
        self.mode = "preview" if preview else "disconnected"
        self.theme = "dark"
        self._pending_preview = None
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._preview_reply)
        self._build()
        self._refresh()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(26, 22, 26, 20)
        layout.setSpacing(12)
        header = QHBoxLayout()
        self.title = heading("Conversation")
        header.addWidget(self.title, 1)
        self.clear_button = QPushButton("Clear transcript")
        self.clear_button.setAccessibleName("Clear displayed conversation transcript")
        self.clear_button.setToolTip("Clears displayed messages only; does not erase backend memory.")
        self.clear_button.clicked.connect(self.clear)
        header.addWidget(self.clear_button)
        layout.addLayout(header)
        self.context_label = heading("", "muted")
        layout.addWidget(self.context_label)

        from .avatar import AvatarPanel
        self.avatar = AvatarPanel()
        layout.addWidget(self.avatar, 2)
        self.transcript = QTextEdit()
        self.transcript.setObjectName("transcript")
        self.transcript.setReadOnly(True)
        self.transcript.setAcceptRichText(False)
        self.transcript.setUndoRedoEnabled(False)
        self.transcript.setAccessibleName("Conversation transcript")
        self.transcript.setWordWrapMode(QTextOption.WrapMode.WrapAtWordBoundaryOrAnywhere)
        self.transcript.document().setDocumentMargin(22)
        layout.addWidget(self.transcript, 1)
        self.history_button = QPushButton("Hide transcript")
        self.history_button.setCheckable(True)
        self.history_button.toggled.connect(self._toggle_history)
        header.insertWidget(1, self.history_button)

        composer_frame = QFrame()
        composer_frame.setObjectName("panel")
        composer_layout = QVBoxLayout(composer_frame)
        composer_layout.setContentsMargins(12, 10, 12, 10)
        composer_layout.setSpacing(6)
        self.composer = Composer()
        self.composer.setObjectName("composer")
        self.composer.setAccessibleName("Message input")
        self.composer.setPlaceholderText("Ask AURIX a question…")
        self.composer.setFixedHeight(76)
        self.composer.setTabChangesFocus(True)
        self.composer.textChanged.connect(self._refresh_controls)
        self.composer.send_requested.connect(self.submit)
        composer_layout.addWidget(self.composer)
        controls = QHBoxLayout()
        self.hint = heading("Enter to send · Shift+Enter for a new line", "muted")
        controls.addWidget(self.hint, 1)
        self.char_count = heading("0 / 4096", "muted")
        controls.addWidget(self.char_count)
        self.send_button = QPushButton("Send")
        self.send_button.setObjectName("primary")
        self.send_button.clicked.connect(self.submit)
        controls.addWidget(self.send_button)
        composer_layout.addLayout(controls)
        layout.addWidget(composer_frame)

    def _toggle_history(self, hidden):
        self.transcript.setVisible(not hidden)
        self.history_button.setText("Show transcript" if hidden else "Hide transcript")

    def set_mode(self, mode: str) -> None:
        if mode not in ("disconnected", "preview", "connected"):
            raise ValueError("Unsupported chat mode")
        if self.model.active is not None:
            raise RuntimeError("Cannot change mode during an active request")
        self.mode = mode
        self._refresh()

    def apply_theme(self, theme: str) -> None:
        if theme not in PALETTES:
            raise ValueError("Unsupported theme")
        self.theme = theme
        self._render()

    def _refresh_controls(self):
        text = self.composer.toPlainText()
        ready = self.mode != "disconnected" and self.model.active is None
        self.composer.setEnabled(ready)
        self.send_button.setEnabled(ready and bool(text.strip()) and len(text.strip()) <= MAX_INPUT and "\x00" not in text)
        self.clear_button.setEnabled(self.model.active is None and bool(self.model.messages))
        self.char_count.setText(f"{len(text)} / {MAX_INPUT}")
        self.hint.setText(
            "Message exceeds the input limit." if len(text.strip()) > MAX_INPUT
            else "Enter to send · Shift+Enter for a new line"
        )

    def _refresh(self):
        if self.mode == "disconnected":
            status = "Frontend ready · backend not connected"
            self.context_label.setText("The intelligence backend is not connected. Input is disabled.")
        elif self.mode == "preview":
            status = "Preview · local echo only" if self.model.active is None else "Preview · processing echo"
            self.context_label.setText("Interface preview — messages are echoed locally; no AI or speech is used.")
        else:
            status = "Waiting for response" if self.model.active is not None else "Ready"
            self.context_label.setText("Displayed transcript is temporary and bounded to this window.")
        self.status_changed.emit(status)
        self._refresh_controls()
        self._render()

    def _render(self):
        palette = PALETTES[self.theme]
        self.transcript.clear()
        cursor = self.transcript.textCursor()

        def insert(text, *, color, bold=False, size=11):
            fmt = QTextCharFormat()
            fmt.setForeground(QColor(color))
            fmt.setFontPointSize(size)
            if bold:
                fmt.setFontWeight(600)
            cursor.insertText(text, fmt)

        if not self.model.messages:
            insert("Welcome, Mr. Rathore.\n", color=palette.text, bold=True, size=20)
            if self.mode == "preview":
                insert("\nTry a message in English, Hindi or Hinglish. This preview only echoes it.\n",
                       color=palette.muted)
            elif self.mode == "connected":
                insert("\nWhat shall we work on today?\n", color=palette.muted)
            else:
                insert("\nThe desktop workspace is ready. Connect the intelligence engine "
                       "before sending messages.\n", color=palette.muted)
        if self.model.omitted:
            insert(f"{self.model.omitted} earlier messages omitted from this display.\n\n", color=palette.muted)
        names = {"user": "YOU", "assistant": "AURIX", "preview": "PREVIEW ECHO", "notice": "NOTICE"}
        for msg in self.model.messages:
            insert(names[msg.role] + "\n", color=palette.accent if msg.role == "assistant" else palette.focus, bold=True, size=10)
            insert(msg.text + "\n\n", color=palette.text)
        cursor.movePosition(QTextCursor.MoveOperation.End)
        self.transcript.setTextCursor(cursor)
        self.transcript.ensureCursorVisible()

    def submit(self):
        if self.mode == "disconnected":
            return
        text = self.composer.toPlainText().strip()
        request_id = self.model.submit(text)
        if request_id is None:
            return
        self.composer.clear()
        self._refresh()
        if self.mode == "preview":
            self._pending_preview = (request_id, text)
            self._timer.start(200)
        else:
            self.request_submitted.emit(request_id, text)

    def _preview_reply(self):
        pending = self._pending_preview
        self._pending_preview = None
        if pending:
            request_id, text = pending
            if self.model.complete(request_id, text, preview=True):
                self._refresh()
                self.composer.setFocus()

    def complete(self, request_id: int, response: str) -> bool:
        if self.mode != "connected" or not self.model.complete(request_id, response):
            return False
        self._refresh()
        return True

    def fail(self, request_id: int) -> bool:
        if not self.model.fail(request_id):
            return False
        self._refresh()
        return True

    def clear(self):
        if self.model.clear():
            self._refresh()
