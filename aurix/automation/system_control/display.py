import time
from dataclasses import dataclass
from threading import RLock

@dataclass(frozen=True, slots=True)
class DisplayState:
    instance: str
    brightness: int
    levels: tuple[int, ...]

@dataclass(frozen=True, slots=True)
class DisplayResult:
    status: str
    state: DisplayState | None = None
    reason: str = ''

class WindowsDisplayBackend:
    def __init__(self):
        import win32com.client
        self.service = win32com.client.Dispatch('WbemScripting.SWbemLocator').ConnectServer('.', r'root\WMI')

    def read(self):
        rows = [r for r in self.service.ExecQuery('SELECT * FROM WmiMonitorBrightness') if r.Active]
        if len(rows) != 1:
            raise RuntimeError('Expected exactly one active brightness interface')
        r = rows[0]
        return DisplayState(str(r.InstanceName), int(r.CurrentBrightness), tuple(int(v) for v in r.Level))

    def write(self, instance, value):
        rows = [r for r in self.service.ExecQuery('SELECT * FROM WmiMonitorBrightnessMethods') if r.Active and str(r.InstanceName) == instance]
        if len(rows) != 1 or self.read().instance != instance:
            raise RuntimeError('Display target unavailable or ambiguous')
        method = rows[0].Methods_.Item('WmiSetBrightness')
        args = method.InParameters.SpawnInstance_()
        args.Properties_.Item('Timeout').Value = 0
        args.Properties_.Item('Brightness').Value = value
        result = rows[0].ExecMethod_('WmiSetBrightness', args)
        # Some WMI providers return no output object for this method.
        # The controller independently verifies the actual brightness.
        if result is not None and int(result.Properties_.Item('ReturnValue').Value) != 0:
            raise RuntimeError('WMI brightness operation failed')

class DisplayController:
    def __init__(self, backend_factory=WindowsDisplayBackend):
        self.factory = backend_factory
        self.lock = RLock()

    @staticmethod
    def validate(operation, value):
        if not isinstance(operation, str):
            return False
        if operation == 'status':
            return value is None
        if operation not in ('set', 'increase', 'decrease') or type(value) is not int:
            return False
        return (10 if operation == 'set' else 0) <= value <= 100

    @staticmethod
    def check(state):
        if not isinstance(state, DisplayState) or not state.instance or type(state.brightness) is not int or not 0 <= state.brightness <= 100 or not state.levels or any(type(v) is not int or not 0 <= v <= 100 for v in state.levels):
            raise ValueError('Invalid display state')
        return state

    def execute(self, operation, value=None):
        if not self.validate(operation, value):
            return DisplayResult('rejected', reason='Invalid operation or parameter')
        with self.lock:
            try:
                backend = self.factory()
                state = self.check(backend.read())
                if operation == 'status':
                    return DisplayResult('completed', state)
                target = value if operation == 'set' else state.brightness + (value if operation == 'increase' else -value)
                target = max(10, min(100, target))
                safe = [v for v in state.levels if v >= 10]
                if not safe:
                    return DisplayResult('rejected', state, 'No supported safe brightness level')
                target = min(safe, key=lambda v: (abs(v-target), -v))
                backend.write(state.instance, target)
                deadline = time.monotonic() + 1.0
                while True:
                    actual = self.check(backend.read())
                    if actual.instance != state.instance:
                        return DisplayResult('unverified', actual, 'Display target changed')
                    if actual.brightness == target:
                        return DisplayResult('completed', actual)
                    remaining = deadline - time.monotonic()
                    if remaining <= 0:
                        return DisplayResult('unverified', actual, 'Read-back differs from target')
                    time.sleep(min(0.025, remaining))
            except Exception as exc:
                return DisplayResult('failed', reason=type(exc).__name__ + ': ' + str(exc))
