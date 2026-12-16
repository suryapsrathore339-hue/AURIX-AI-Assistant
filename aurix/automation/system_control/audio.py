from threading import RLock
from typing import Protocol
from .models import AudioState, AudioResult

class AudioBackend(Protocol):
    def read(self) -> AudioState: ...
    def set_volume(self, value: float) -> None: ...
    def set_mute(self, value: bool) -> None: ...

class WindowsAudioBackend:
    def __init__(self):
        from pycaw.pycaw import AudioUtilities
        self.endpoint = AudioUtilities.GetSpeakers().EndpointVolume

    def read(self):
        return AudioState(self.endpoint.GetMasterVolumeLevelScalar() * 100,
                          bool(self.endpoint.GetMute()))

    def set_volume(self, value):
        self.endpoint.SetMasterVolumeLevelScalar(value / 100, None)

    def set_mute(self, value):
        self.endpoint.SetMute(int(value), None)

class AudioController:
    def __init__(self, backend_factory=WindowsAudioBackend, tolerance=1.0):
        if type(tolerance) not in (int, float) or not 0 <= tolerance <= 1:
            raise ValueError('Invalid verification tolerance')
        self.factory = backend_factory
        self.tolerance = tolerance
        self.lock = RLock()

    @staticmethod
    def valid_level(value):
        return type(value) is int and 0 <= value <= 100

    @staticmethod
    def read(backend):
        state = backend.read()
        if (not isinstance(state, AudioState) or
                type(state.volume) not in (int, float) or
                not 0 <= state.volume <= 100 or type(state.muted) is not bool):
            raise ValueError('Invalid endpoint state')
        return state

    def execute(self, operation, value=None):
        if not isinstance(operation, str) or operation not in ('status', 'set', 'increase', 'decrease', 'mute', 'unmute'):
            return AudioResult('rejected', reason='Unsupported operation')
        numeric = operation in ('set', 'increase', 'decrease')
        if (numeric and not self.valid_level(value)) or (not numeric and value is not None):
            return AudioResult('rejected', reason='Invalid parameter')
        with self.lock:
            try:
                backend = self.factory()
                before = self.read(backend)
                if operation == 'status':
                    return AudioResult('completed', before)
                if numeric:
                    target = value if operation == 'set' else max(0, min(100, before.volume + (value if operation == 'increase' else -value)))
                    backend.set_volume(target)
                    after = self.read(backend)
                    verified = abs(after.volume - target) <= self.tolerance and after.muted == before.muted
                else:
                    target = operation == 'mute'
                    backend.set_mute(target)
                    after = self.read(backend)
                    verified = after.muted == target and abs(after.volume - before.volume) <= self.tolerance
                return AudioResult('completed' if verified else 'unverified', after,
                                   '' if verified else 'Endpoint state differs from request')
            except Exception as exc:
                return AudioResult('failed', reason=f'{type(exc).__name__}: endpoint operation failed; state may have changed')
