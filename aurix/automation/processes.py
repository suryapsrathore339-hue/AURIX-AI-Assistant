"""Read-only process inventory; names are candidates, not authorization."""
from dataclasses import dataclass
from pathlib import PureWindowsPath
import os
import re
import psutil
from .discovery import ApplicationDiscovery

@dataclass(frozen=True, slots=True)
class ProcessIdentity:
    application_id: str
    pid: int
    executable: str
    created: float
    verified: bool

class ProcessScanner:
    def __init__(self, discovery=None, iterator=None, process_factory=None):
        self.discovery = discovery or ApplicationDiscovery()
        self.registry = self.discovery.registry
        self.iterator = iterator or psutil.process_iter
        self.process_factory = process_factory or psutil.Process
        self.index = {}
        for app in self.registry.all():
            for name in app.process_names:
                self.index.setdefault(name.casefold(), set()).add(app.id)

    def verify_path(self, app_id, executable, expected):
        if not executable:
            return False
        path = PureWindowsPath(executable)
        if not path.is_absolute() or '..' in path.parts:
            return False
        if expected and path == PureWindowsPath(expected):
            return True
        # Version-independent, narrowly scoped packaged Notepad identity.
        root = os.environ.get('ProgramFiles')
        if app_id != 'notepad' or not root:
            return False
        base = PureWindowsPath(root) / 'WindowsApps'
        if not base.is_absolute() or not path.is_relative_to(base):
            return False
        parts = path.relative_to(base).parts
        return (len(parts) == 3 and parts[1].casefold() == 'notepad'
                and parts[2].casefold() == 'notepad.exe'
                and re.fullmatch(r'Microsoft\.WindowsNotepad_\d+(?:\.\d+){3}_(?:x64|x86|arm64)__8wekyb3d8bbwe', parts[0], re.I) is not None)

    def scan(self):
        expected = {app.id: path for app, path in self.discovery.inventory()}
        results = []
        # Clear psutil's iterator cache to avoid stale names after PID reuse.
        if self.iterator is psutil.process_iter:
            clear = getattr(self.iterator, 'cache_clear', None)
            if clear is not None:
                clear()
        for proc in self.iterator(['pid', 'name']):
            try:
                info = proc.info
                ids = self.index.get((info.get('name') or '').casefold(), set())
                if len(ids) != 1:
                    continue
                app_id = next(iter(ids))
                fresh = self.process_factory(info['pid'])
                created = fresh.create_time()
                if not created or self.index.get(fresh.name().casefold()) != ids:
                    continue
                try:
                    exe = fresh.exe() or ''
                except psutil.AccessDenied:
                    exe = ''
                if not fresh.is_running():
                    continue
                results.append(ProcessIdentity(app_id, info['pid'], exe, created,
                    self.verify_path(app_id, exe, expected.get(app_id))))
            except (psutil.Error, OSError, ValueError):
                continue
        return tuple(results)

    def current(self, identity):
        if not identity.verified:
            return False
        try:
            proc = self.process_factory(identity.pid)
            exe = proc.exe()
            return (proc.create_time() == identity.created
                    and PureWindowsPath(exe) == PureWindowsPath(identity.executable)
                    and self.index.get(proc.name().casefold()) == {identity.application_id}
                    and self.verify_path(identity.application_id, exe, self.discovery.find(identity.application_id)))
        except (psutil.Error, OSError, ValueError):
            return False
