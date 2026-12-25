"""Page building blocks for the native frontend."""
import platform
import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox, QFrame, QHBoxLayout, QLabel, QScrollArea, QVBoxLayout, QWidget,
)


def heading(text: str, role: str = "heading") -> QLabel:
    label = QLabel(text)
    label.setObjectName(role)
    label.setTextFormat(Qt.TextFormat.PlainText)
    label.setWordWrap(True)
    return label


def panel(title: str, description: str) -> QFrame:
    frame = QFrame()
    frame.setObjectName("panel")
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(20, 18, 20, 18)
    layout.setSpacing(8)
    layout.addWidget(heading(title, "sectionTitle"))
    layout.addWidget(heading(description, "muted"))
    return frame


def page_body() -> tuple[QWidget, QVBoxLayout]:
    body = QWidget()
    body.setObjectName("pageBody")
    layout = QVBoxLayout(body)
    layout.setContentsMargins(28, 28, 28, 26)
    layout.setSpacing(16)
    return body, layout


def scroll_page(body: QWidget) -> QScrollArea:
    scroll = QScrollArea()
    scroll.setWidgetResizable(True)
    scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    scroll.setWidget(body)
    return scroll


def conversation_page() -> QScrollArea:
    body, layout = page_body()
    layout.addWidget(heading("Welcome, Mr. Rathore."))
    layout.addWidget(heading("Your personal executive workspace", "muted"))
    layout.addWidget(panel(
        "Conversation",
        "The desktop shell is ready. Text input and voice controls will appear "
        "when the existing intelligence engine is connected. No model is loaded "
        "and no microphone is active in this phase.",
    ))
    layout.addStretch(1)
    return scroll_page(body)


def system_page() -> QScrollArea:
    body, layout = page_body()
    layout.addWidget(heading("System"))
    layout.addWidget(heading("Current application environment", "muted"))
    layout.addWidget(panel("Operating system", f"{platform.system()} {platform.release()}"))
    layout.addWidget(panel("Python runtime", platform.python_version()))
    from PySide6.QtCore import qVersion
    layout.addWidget(panel("Qt runtime", qVersion()))
    layout.addWidget(panel(
        "Diagnostics",
        "Live resource monitoring and native diagnostics are not connected yet. "
        "The desktop shell does not execute or authorize system actions.",
    ))
    layout.addStretch(1)
    return scroll_page(body)


def settings_page() -> tuple[QScrollArea, QComboBox]:
    body, layout = page_body()
    layout.addWidget(heading("Settings"))
    layout.addWidget(heading("Make the workspace comfortable to use.", "muted"))
    frame = panel("Appearance", "Choose a theme for this session.")
    chooser = QComboBox()
    chooser.setObjectName("themeSelector")
    chooser.setAccessibleName("Color theme")
    chooser.addItem("Graphite — dark", "dark")
    chooser.addItem("Ivory — light", "light")
    frame.layout().addWidget(chooser)
    layout.addWidget(frame)
    layout.addWidget(panel(
        "Privacy",
        "Preview messages are displayed temporarily in memory and are not written to disk. "
        "Preview mode does not access personal memory, audio, a model, or network services.",
    ))
    layout.addStretch(1)
    return scroll_page(body), chooser
