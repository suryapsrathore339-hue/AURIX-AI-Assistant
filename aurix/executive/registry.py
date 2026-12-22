"""Immutable metadata registry. No callables or OS operations."""
from dataclasses import dataclass
from types import MappingProxyType

MAX_TOOLS = 3

@dataclass(frozen=True, slots=True)
class ToolSpec:
    name: str
    description: str
    permission: str = "read_only"

TOOLS = MappingProxyType({name: ToolSpec(name, description) for name, description in (
    ("cpu_status", "Current CPU utilization"),
    ("memory_status", "Current RAM utilization"),
    ("disk_status", "Current system storage utilization"),
    ("battery_status", "Battery charge and charging state"),
    ("gpu_telemetry", "GPU temperature and utilization"),
    ("top_processes", "Top memory consumers; fixed bounded limit"),
    ("resource_status", "Combined CPU, RAM and storage utilization"),
)})
