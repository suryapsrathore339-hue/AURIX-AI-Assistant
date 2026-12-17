from dataclasses import dataclass
from collections.abc import Mapping

@dataclass(frozen=True)
class PeripheralResult:
    status: str
    records: tuple[Mapping, ...] = ()
    reason: str = ""

def clean(value):
    if type(value) is not str:
        return None
    value = " ".join(value.split())
    return value if value and len(value) <= 512 and value.isprintable() else None

def integer(value, minimum=0):
    return value if type(value) is int and minimum <= value < 2**63 else None
