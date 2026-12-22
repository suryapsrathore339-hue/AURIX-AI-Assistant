"""Execute only an independently revalidated plan for the original request."""
import json
from itertools import islice

from .observations import Execution, Observation, Metric, Process, GPU, number, byte_count, label
from .planner import ToolPlan, validate_proposal
from .policy import classify_request

_RESOURCE = frozenset(("resource_status", "cpu_status", "memory_status", "disk_status"))
_PROVIDERS = frozenset(("pdh_records", "wmi_records", "psutil"))

def _get(obj, name):
    return getattr(obj, name, None)

def _metrics(tool, snapshot):
    values = []
    if tool in ("resource_status", "cpu_status"):
        values.append(("cpu_percent", number(snapshot.get("cpu_percent"))))
    if tool in ("resource_status", "memory_status"):
        memory = snapshot.get("memory")
        values.extend((
            ("ram_percent", number(_get(memory, "percent"))),
            ("ram_available_bytes", byte_count(_get(memory, "available"))),
            ("swap_percent", number(_get(snapshot.get("swap"), "percent"))),
        ))
    if tool in ("resource_status", "disk_status"):
        disk = snapshot.get("disk")
        values.extend((
            ("disk_percent", number(_get(disk, "percent"))),
            ("disk_free_bytes", byte_count(_get(disk, "free"))),
        ))
    return _metric_observation(tool, values, "psutil")

def _metric_observation(tool, values, provider):
    valid = tuple(Metric(name, value) for name, value in values if value is not None)
    status = "completed" if len(valid) == len(values) else "partial" if valid else "unavailable"
    return Observation(tool, status, metrics=valid, provider=provider)

class ExecutiveExecutor:
    def __init__(self, *, resource_factory=None, battery_factory=None, hardware_factory=None):
        self._resources = resource_factory
        self._battery = battery_factory
        self._hardware = hardware_factory

    def execute(self, text, plan, *, typed=False, spoken=False):
        if typed is not True or spoken is not False or type(plan) is not ToolPlan:
            return Execution("rejected")
        scope = classify_request(text)
        if (scope is None or plan.status != "planned" or plan.intent != scope.intent
                or type(plan.tools) is not tuple or not 1 <= len(plan.tools) <= 3
                or any(type(x) is not str or len(x) > 64 for x in plan.tools)):
            return Execution("rejected")
        valid = validate_proposal(json.dumps({"tools": plan.tools}), scope)
        if valid != plan.tools:
            return Execution("rejected")

        observations = []
        resources = None
        resource_attempted = snapshot_attempted = False
        snapshot = None
        for tool in valid:
            try:
                if tool in _RESOURCE or tool == "top_processes":
                    if not resource_attempted:
                        resource_attempted = True
                        factory = self._resources
                        if factory is None:
                            from aurix.automation.system_control.resources import ResourceController
                            factory = ResourceController
                        resources = factory()
                    if resources is None:
                        raise RuntimeError("Resource source unavailable")
                    if tool in _RESOURCE:
                        if not snapshot_attempted:
                            snapshot_attempted = True
                            snapshot = resources.snapshot()
                        if type(snapshot) is not dict:
                            raise ValueError("Invalid resource snapshot")
                        observation = _metrics(tool, snapshot)
                    else:
                        rows = resources.top_processes(5)
                        processes = []
                        seen = set()
                        invalid = False
                        for row in islice(rows, 5):
                            if type(row) is not dict:
                                invalid = True
                                continue
                            pid, rss = byte_count(row.get("pid")), byte_count(row.get("rss"))
                            if pid is not None and pid not in seen and rss is not None:
                                seen.add(pid)
                                processes.append(Process(label(row.get("name")), pid, rss))
                            else:
                                invalid = True
                        processes.sort(key=lambda p: (p.rss, -p.pid), reverse=True)
                        provider = resources.last_provider
                        status = ("partial" if invalid else "completed") if processes else "unavailable"
                        observation = Observation(tool, status,
                            processes=tuple(processes), provider=provider if provider in _PROVIDERS else "local")
                elif tool == "battery_status":
                    factory = self._battery
                    if factory is None:
                        from aurix.automation.system_control.battery import BatteryController
                        factory = BatteryController
                    data = factory().snapshot()
                    plugged = data.get("plugged")
                    observation = _metric_observation(tool, [
                        ("battery_percent", number(data.get("percent"))),
                        ("plugged", plugged if type(plugged) is bool else None),
                    ], "battery_controller")
                elif tool == "gpu_telemetry":
                    factory = self._hardware
                    if factory is None:
                        from aurix.automation.hardware.controller import HardwareController
                        factory = HardwareController
                    result = factory().get("gpu_telemetry")
                    rows = []
                    invalid = False
                    if result.status == "completed":
                        for row in islice(result.records, 8):
                            temp = number(row.get("temperature_c"), -40, 150)
                            util = number(row.get("utilization_percent"))
                            if temp is not None or util is not None:
                                rows.append(GPU(label(row.get("Name")), temp, util))
                            else:
                                invalid = True
                    status = ("completed" if not invalid and all(g.temperature_c is not None and g.utilization_percent is not None for g in rows)
                              else "partial") if rows else "unavailable"
                    observation = Observation(tool, status, gpus=tuple(rows), provider="hardware_controller")
                else:
                    return Execution("rejected")
            except Exception:
                observation = Observation(tool, "unavailable")
            observations.append(observation)
        status = ("completed" if all(o.status == "completed" for o in observations)
                  else "partial" if any(o.status != "unavailable" for o in observations)
                  else "unavailable")
        return Execution(status, tuple(observations))
