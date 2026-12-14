"""Explicit application launching; command authorization belongs to the caller."""
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
import subprocess
from time import perf_counter
from .discovery import ApplicationDiscovery


class LaunchStatus(str, Enum):
    LAUNCHED = 'launched'
    NOT_APPROVED = 'not_approved'
    NOT_AVAILABLE = 'not_available'
    FAILED = 'failed'


@dataclass(frozen=True, slots=True)
class LaunchResult:
    application_id: str
    status: LaunchStatus
    pid: int | None = None
    executable: Path | None = None
    reason: str = ''
    elapsed_ms: float = 0.0


class ApplicationLauncher:
    def __init__(self, discovery=None):
        self.discovery = discovery if discovery is not None else ApplicationDiscovery()

    def launch(self, alias: str) -> LaunchResult:
        start = perf_counter()
        app = self.discovery.registry.get(alias)

        def result(status, reason, path=None, pid=None):
            return LaunchResult(app.id if app else '', status, pid, path,
                                reason, (perf_counter() - start) * 1000)

        if app is None:
            return result(LaunchStatus.NOT_APPROVED, 'Application not approved.')
        path = self.discovery.find(app.id)
        if path is None:
            return result(LaunchStatus.NOT_AVAILABLE, 'Executable not discovered.')
        try:
            process = subprocess.Popen([str(path)], executable=str(path),
                                       shell=False, cwd=str(path.parent),
                                       stdin=subprocess.DEVNULL,
                                       stdout=subprocess.DEVNULL,
                                       stderr=subprocess.DEVNULL)
        except (OSError, ValueError):
            return result(LaunchStatus.FAILED, 'Process creation failed.', path)
        return result(LaunchStatus.LAUNCHED, 'Process creation succeeded.', path, process.pid)
