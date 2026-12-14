"""Conservative window control. No process termination or shell commands."""
from dataclasses import dataclass
import logging
import time

logger = logging.getLogger(__name__)
from .processes import ProcessScanner, ProcessIdentity

@dataclass(frozen=True, slots=True)
class WindowIdentity:
    hwnd: int
    process: ProcessIdentity

@dataclass(frozen=True, slots=True)
class WindowResult:
    status: str
    reason: str

class WindowController:
    def __init__(self, scanner=None, gui=None, owner=None):
        self.scanner = scanner or ProcessScanner()
        if gui is None or owner is None:
            import win32gui
            import win32process
            gui = win32gui if gui is None else gui
            owner = win32process.GetWindowThreadProcessId if owner is None else owner
        self.gui = gui
        self.owner = owner

    def scan(self):
        processes = {p.pid: p for p in self.scanner.scan() if p.verified}
        windows = []
        def visit(hwnd, _):
            try:
                if self.gui.IsWindowVisible(hwnd) and self.gui.GetWindowText(hwnd):
                    p = processes.get(self.owner(hwnd)[1])
                    if p is not None:
                        windows.append(WindowIdentity(hwnd, p))
            except Exception:
                pass  # Window may disappear during enumeration.
            return True
        self.gui.EnumWindows(visit, None)
        return tuple(windows)

    def valid(self, window):
        return (self.gui.IsWindow(window.hwnd) and self.gui.IsWindowVisible(window.hwnd)
                and self.owner(window.hwnd)[1] == window.process.pid
                and self.scanner.current(window.process))

    def operate(self, alias, action, confirm=None):
        app = self.scanner.registry.get(alias)
        if app is None or action not in ('focus', 'minimize', 'maximize', 'restore', 'close'):
            return WindowResult('rejected', 'Unsupported application or operation.')
        if app.id in ('file_explorer', 'task_manager'):
            return WindowResult('rejected', 'Protected application.')
        try:
            matches = [w for w in self.scan() if w.process.application_id == app.id]
            if len(matches) != 1:
                return WindowResult('ambiguous' if matches else 'unavailable', 'Exactly one verified window is required.')
            w = matches[0]
            if action == 'close' and (confirm is None or confirm(app.name) is not True):
                return WindowResult('cancelled', 'Explicit confirmation required.')
            if not self.valid(w):
                return WindowResult('stale', 'Window identity changed.')
            h = w.hwnd
            if action == 'close':
                self.gui.PostMessage(h, 0x0010, 0, 0)  # WM_CLOSE
                return WindowResult('requested', 'Close requested; save prompts may remain.')
            if action == 'focus':
                if self.gui.IsIconic(h):
                    self.gui.ShowWindow(h, 9)
                self.gui.SetForegroundWindow(h)
                check = lambda: self.gui.GetForegroundWindow() == h
            else:
                self.gui.ShowWindow(h, {'minimize': 6, 'maximize': 3, 'restore': 9}[action])
                check = {'minimize': lambda: self.gui.IsIconic(h), 'maximize': lambda: self.gui.GetWindowPlacement(h)[1] == 3 and not self.gui.IsIconic(h), 'restore': lambda: not self.gui.IsIconic(h) and self.gui.GetWindowPlacement(h)[1] == 1}[action]
            deadline = time.monotonic() + 0.5
            while True:
                if not self.valid(w):
                    return WindowResult('stale', 'Window identity changed.')
                ok = bool(check())
                if ok or time.monotonic() >= deadline:
                    break
                time.sleep(0.025)
            return WindowResult('completed' if ok else 'unverified', 'Requested state observed.' if ok else 'Requested state not observed.')
        except Exception:
            logger.exception('Window operation failed: %s', action)
            return WindowResult('failed', 'Window operation failed or was denied.')
