"""Public immutable memory record and storage errors."""
from dataclasses import dataclass, field

class MemoryErrorBase(Exception):
    """Base error for the memory subsystem."""

class MemoryValidationError(MemoryErrorBase, ValueError):
    pass

class MemoryConflict(MemoryErrorBase):
    pass

class MemoryNotFound(MemoryErrorBase):
    pass

class MemoryStorageError(MemoryErrorBase):
    pass

@dataclass(frozen=True, slots=True)
class MemoryRecord:
    key: str
    value: str
    kind: str
    created_at: str
    updated_at: str
    revision: int
    generation: str = field(repr=False)

@dataclass(frozen=True, slots=True)
class MemoryResult:
    status: str
    records: tuple[MemoryRecord, ...] = ()
    reason: str = ""
