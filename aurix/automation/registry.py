"""Static application allowlist and constant-time alias lookup."""
from types import MappingProxyType
import unicodedata
from .models import Application

def normalize(value: str) -> str:
    return ' '.join(unicodedata.normalize('NFKC', value).casefold().split())

def browser(id, name, exe, aliases, relative):
    return Application(id, name, exe, aliases, (exe,), tuple((root, relative) for root in ('ProgramFiles', 'ProgramFiles(x86)', 'LOCALAPPDATA')))

APPROVED = (
    browser('chrome', 'Google Chrome', 'chrome.exe', ('google chrome','क्रोम'), 'Google/Chrome/Application/chrome.exe'),
    Application('notepad','Notepad','notepad.exe',('नोटपैड',),('notepad.exe',),(('SystemRoot','System32/notepad.exe'),)),
    Application('calculator','Calculator','calc.exe',('calc','कैलकुलेटर'),('CalculatorApp.exe','Calculator.exe','calc.exe'),(('SystemRoot','System32/calc.exe'),)),
    Application('vscode','Visual Studio Code','Code.exe',('visual studio code','vs code'),('Code.exe',),(('LOCALAPPDATA','Programs/Microsoft VS Code/Code.exe'),('ProgramFiles','Microsoft VS Code/Code.exe'),('ProgramFiles(x86)','Microsoft VS Code/Code.exe'))),
    browser('edge','Microsoft Edge','msedge.exe',('microsoft edge',),'Microsoft/Edge/Application/msedge.exe'),
    browser('firefox','Mozilla Firefox','firefox.exe',('mozilla firefox',),'Mozilla Firefox/firefox.exe'),
    Application('file_explorer','File Explorer','explorer.exe',('file explorer','windows explorer'),('explorer.exe',),(('SystemRoot','explorer.exe'),)),
    Application('task_manager','Task Manager','Taskmgr.exe',('task manager',),('Taskmgr.exe',),(('SystemRoot','System32/Taskmgr.exe'),)),
)

class ApplicationRegistry:
    def __init__(self, applications=APPROVED):
        ids, aliases = {}, {}
        for app in applications:
            if not isinstance(app, Application) or app.id in ids:
                raise ValueError('Invalid or duplicate application')
            ids[app.id] = app
            for alias in (app.id, app.name, *app.aliases):
                key = normalize(alias)
                if key in aliases and aliases[key] != app:
                    raise ValueError('Conflicting application alias')
                aliases[key] = app
        self._ids = MappingProxyType(ids)
        self._aliases = MappingProxyType(aliases)

    def get(self, value):
        if not isinstance(value, str) or len(value) > 500:
            return None
        return self._aliases.get(normalize(value))

    def all(self):
        return tuple(self._ids.values())
