"""Small, reusable color system for Qt Widgets; no backend dependencies."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Palette:
    background: str
    sidebar: str
    panel: str
    raised: str
    text: str
    muted: str
    accent: str
    focus: str
    border: str
    on_accent: str


PALETTES = {
    "dark": Palette("#10191e", "#131f25", "#19282e", "#263940",
                    "#edf2f1", "#b0c0c1", "#e6c89b", "#83c8bd",
                    "#40545a", "#132026"),
    "light": Palette("#f4f3ef", "#e9ece8", "#ffffff", "#e3eae7",
                     "#233337", "#4a6061", "#765029", "#276c62",
                     "#a6b6b2", "#ffffff"),
}


def stylesheet(theme: str) -> str:
    p = PALETTES[theme]
    return f"""
    QMainWindow, QWidget#root, QWidget#content, QWidget#pageBody {{
        background: {p.background}; color: {p.text};
    }}
    QWidget {{ color: {p.text}; font-family: "Segoe UI"; font-size: 10.5pt; }}
    QFrame#sidebar {{ background: {p.sidebar}; border-right: 1px solid {p.border}; }}
    QFrame#panel {{ background: {p.panel}; border: 1px solid {p.border}; border-radius: 12px; }}
    QFrame#statusbar {{ background: {p.sidebar}; border-top: 1px solid {p.border}; }}
    QLabel {{ background: transparent; }}
    QLabel#brand {{ color: {p.accent}; font-size: 20pt; font-weight: 700; }}
    QLabel#heading {{ color: {p.text}; font-size: 23pt; font-weight: 600; }}
    QLabel#sectionTitle {{ color: {p.text}; font-size: 13pt; font-weight: 600; }}
    QLabel#muted {{ color: {p.muted}; }}
    QLabel#accent {{ color: {p.accent}; font-weight: 600; }}
    QPushButton {{
        background: {p.panel}; border: 1px solid {p.border};
        border-radius: 7px; padding: 9px 12px; min-height: 20px;
    }}
    QPushButton:hover {{ background: {p.raised}; }}
    QPushButton:focus, QComboBox:focus, QPlainTextEdit:focus {{
        border: 2px solid {p.focus};
    }}
    QPushButton#nav {{ text-align: left; border: 1px solid transparent;
        background: transparent; padding: 12px; }}
    QPushButton#nav:hover {{ background: {p.raised}; }}
    QPushButton#nav:checked {{ background: {p.raised}; border: 1px solid {p.focus};
        color: {p.text}; font-weight: 600; }}
    QPushButton#nav:focus {{ border: 2px solid {p.focus}; }}
    QPushButton#primary {{ background: {p.accent}; color: {p.on_accent}; font-weight: 600; }}
    QPushButton:disabled {{ color: {p.muted}; background: {p.sidebar}; }}
    QTextEdit#transcript {{ background: {p.panel}; border: 1px solid {p.border};
        border-radius: 12px; selection-background-color: {p.focus}; selection-color: {p.on_accent}; }}
    QPlainTextEdit#composer {{ background: {p.background}; }}
    QScrollArea {{ border: none; background: transparent; }}
    QScrollBar:vertical {{ width: 10px; background: {p.background}; }}
    QScrollBar::handle:vertical {{ background: {p.border}; min-height: 28px; border-radius: 4px; }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0px; }}
    QComboBox, QPlainTextEdit {{ background: {p.panel}; border: 1px solid {p.border};
        border-radius: 7px; padding: 8px; selection-background-color: {p.focus};
        selection-color: {p.on_accent}; }}
    QComboBox QAbstractItemView {{ background: {p.panel}; color: {p.text};
        selection-background-color: {p.raised}; selection-color: {p.text}; }}
    QToolTip {{ background: {p.panel}; color: {p.text}; border: 1px solid {p.border}; }}
    """
