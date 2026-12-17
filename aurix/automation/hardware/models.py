from dataclasses import dataclass

@dataclass(frozen=True, slots=True)
class HardwareResult:
    status: str
    records: tuple = ()
    cached: bool = False
    reason: str = ''
