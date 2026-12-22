"""Bounded immutable observations from local read-only providers."""
from dataclasses import dataclass
from math import isfinite
import re

def number(value, low=0, high=100):
    if type(value) not in (int, float) or not low <= value <= high or not isfinite(value):
        return None
    return float(value)

def byte_count(value):
    return value if type(value) is int and 0 <= value < 2**63 else None

def label(value):
    # No terminal control sequences, markup, paths or arbitrary prompt text.
    if type(value) is not str:
        return "Unnamed"
    return re.sub(r"[^a-zA-Z0-9 ._()+#-]", "_", value[:100]).strip() or "Unnamed"

@dataclass(frozen=True, slots=True)
class Metric:
    name: str
    value: float | int | bool

@dataclass(frozen=True, slots=True)
class Process:
    name: str
    pid: int
    rss: int

@dataclass(frozen=True, slots=True)
class GPU:
    name: str
    temperature_c: float | None
    utilization_percent: float | None

@dataclass(frozen=True, slots=True)
class Observation:
    tool: str
    status: str
    metrics: tuple[Metric, ...] = ()
    processes: tuple[Process, ...] = ()
    gpus: tuple[GPU, ...] = ()
    provider: str = ""

@dataclass(frozen=True, slots=True)
class Execution:
    status: str
    observations: tuple[Observation, ...] = ()
