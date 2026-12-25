"""Allowlisted desktop preferences, applied before importing the backend."""
import os
from PySide6.QtCore import QSettings

DEFAULTS = {'AURIX_DESKTOP_WAKE':'false', 'AURIX_SPEECH_MODEL':'small', 'AURIX_SPEECH_CONTEXT_ENABLED':'true',
            'AURIX_GENERATIVE_ENABLED':'true', 'AURIX_GENERATIVE_CONTEXT_ENABLED':'true'}

def settings():
    return QSettings('AURIX', 'AURIX')

def apply_preferences(store=None):
    store = settings() if store is None else store
    for key, default in DEFAULTS.items():
        value = store.value(key, default, type=str)
        allowed = {'base','small'} if key == 'AURIX_SPEECH_MODEL' else {'true','false'}
        os.environ.setdefault(key, value if value in allowed else default)
    name = store.value('microphone', '', type=str)
    if name and name.isprintable() and len(name) <= 512:
        os.environ.setdefault('AURIX_DESKTOP_MICROPHONE', name)

def install_controls(window):
    from PySide6.QtWidgets import QComboBox, QLabel, QPushButton, QCheckBox
    store = settings()
    layout = window.stack.widget(2).widget().layout()
    layout.insertWidget(layout.count()-1, QLabel('Voice and intelligence (restart to apply)'))
    model = QComboBox(); model.addItems(['base','small'])
    model.setCurrentText(store.value('AURIX_SPEECH_MODEL','small',type=str))
    layout.insertWidget(layout.count()-1, model)
    model.currentTextChanged.connect(lambda v: store.setValue('AURIX_SPEECH_MODEL',v))
    for key, label in [('AURIX_SPEECH_CONTEXT_ENABLED','Recognition vocabulary assistance'),('AURIX_GENERATIVE_ENABLED','Local generative intelligence'),('AURIX_GENERATIVE_CONTEXT_ENABLED','Generative conversation context')]:
        check = QCheckBox(label); check.setChecked(store.value(key,'true',type=str)=='true')
        check.toggled.connect(lambda v,k=key: store.setValue(k,'true' if v else 'false'))
        layout.insertWidget(layout.count()-1,check)
    wake = QCheckBox('Enable Hey AURIX (continuous local microphone monitoring)')
    wake.setChecked(store.value('AURIX_DESKTOP_WAKE','false',type=str)=='true')
    wake.toggled.connect(lambda v: store.setValue('AURIX_DESKTOP_WAKE','true' if v else 'false'))
    layout.insertWidget(layout.count()-1,wake)
    mic = QComboBox(); mic.addItem('Windows default','')
    saved = store.value('microphone','',type=str)
    try:
        from aurix.audio.devices import AudioDeviceManager
        names = [d.name for d in AudioDeviceManager().list_input_devices()]
        for name in dict.fromkeys(names):
            if names.count(name)==1: mic.addItem(name,name)
    except Exception:
        pass
    if saved and mic.findData(saved)<0: mic.addItem(saved+' (unavailable or ambiguous)',saved)
    mic.setCurrentIndex(max(0,mic.findData(saved)))
    mic.currentIndexChanged.connect(lambda _: store.setValue('microphone',mic.currentData()))
    layout.insertWidget(layout.count()-1,QLabel('Microphone'))
    layout.insertWidget(layout.count()-1,mic)
    theme = store.value('theme','dark',type=str)
    if theme in ('dark','light'): window.apply_theme(theme)
    window.theme_selector.currentIndexChanged.connect(lambda _: store.setValue('theme',window.theme))
    from PySide6.QtWidgets import QSystemTrayIcon, QMenu, QStyle
    if QSystemTrayIcon.isSystemTrayAvailable():
        tray = QSystemTrayIcon(window.style().standardIcon(QStyle.StandardPixmap.SP_ComputerIcon),window)
        menu = QMenu(window); menu.addAction('Show AURIX',lambda: (window.showNormal(),window.raise_(),window.activateWindow()))
        menu.addAction('Exit AURIX',window.close)
        tray.setContextMenu(menu); tray.setToolTip('AURIX'); tray.show()
        button = QPushButton('Hide to system tray'); button.clicked.connect(window.hide)
        layout.insertWidget(layout.count()-1,button)
        window._desktop_tray = tray
