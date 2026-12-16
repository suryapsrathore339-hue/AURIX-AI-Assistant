from dataclasses import dataclass

@dataclass(frozen=True, slots=True)
class AudioState:
    volume: float
    muted: bool

@dataclass(frozen=True, slots=True)
class AudioResult:
    status: str
    state: AudioState | None = None
    reason: str = ''
