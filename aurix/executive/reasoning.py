"""Transparent threshold-based interpretation, never LLM-fabricated telemetry."""
from .observations import Execution

# Shared heuristic thresholds for both concise and detailed presentations.
def load_signals(metrics):
    return tuple(name for name, threshold in (
        ("cpu_percent", 90), ("ram_percent", 85), ("disk_percent", 90),
    ) if metrics.get(name, -1) >= threshold)


def interpret(execution: Execution, *, performance=False, hinglish=False):
    if execution.status == "rejected":
        return "Diagnostic request rejected, Sir."
    lines = ["Sir, here is the local diagnostic snapshot:" if not hinglish else
             "Sir, system check ke results ye hain:"]
    metrics = {}
    findings = []
    for obs in execution.observations:
        if obs.status == "unavailable":
            lines.append(f"{obs.tool}: unavailable.")
            continue
        if obs.status == "partial":
            lines.append(f"{obs.tool}: partial data.")
        for item in obs.metrics:
            metrics[item.name] = item.value
        if obs.processes:
            lines.append(f"Top accessible processes by RSS ({obs.provider}):")
            lines.extend(f"{p.name} (PID {p.pid}): {p.rss/1048576:.1f} MiB"
                         for p in obs.processes)
        for gpu in obs.gpus:
            temp = "unavailable" if gpu.temperature_c is None else f"{gpu.temperature_c:.1f} C"
            util = "unavailable" if gpu.utilization_percent is None else f"{gpu.utilization_percent:.1f}%"
            lines.append(f"{gpu.name}: temperature {temp}; utilization {util}.")
    for key, title, unit in (
        ("cpu_percent", "CPU", "%"), ("ram_percent", "RAM", "%"),
        ("ram_available_bytes", "RAM available", "GiB"),
        ("swap_percent", "Swap used", "%"), ("disk_percent", "System disk capacity used", "%"),
        ("disk_free_bytes", "System disk free", "GiB"), ("battery_percent", "Battery", "%"),
    ):
        if key in metrics:
            value = metrics[key] / 2**30 if unit == "GiB" else metrics[key]
            lines.append(f"{title}: {value:.1f}{unit if unit == '%' else ' GiB'}.")
    if "plugged" in metrics:
        lines.append("External power: connected." if metrics["plugged"] else "External power: not connected.")
    if performance:
        signals = load_signals(metrics)
        if "cpu_percent" in signals:
            findings.append("CPU load is high in this sample; check whether it persists." if not hinglish else
                            "CPU load is sample mein high hai; dekhiye kya yeh lagatar high rehta hai.")
        if "ram_percent" in signals:
            findings.append("High RAM use may contribute to memory pressure. Review memory-consuming applications and paging." if not hinglish else
                            "RAM usage high hai; memory pressure ek possible reason hai. Memory-heavy apps aur paging review kijiye.")
        if "disk_percent" in signals:
            findings.append("System disk is nearly full. Review storage; capacity alone does not measure disk speed." if not hinglish else
                            "System disk lagbhag full hai. Storage check kijiye; capacity se disk speed pata nahi chalti.")
        if not findings and not any(k in metrics for k in ("cpu_percent", "ram_percent", "disk_percent")):
            findings.append("Insufficient resource readings to assess load." if not hinglish else
                            "Load assess karne ke liye readings available nahi hain.")
        if not findings:
            findings.append("No high-load threshold was crossed in the available readings." if not hinglish else
                            "Available readings mein high-load threshold cross nahi hua.")
        lines.extend(findings)
        lines.append("One snapshot cannot establish the root cause. No settings were changed." if not hinglish else
                     "Ek snapshot se exact cause confirm nahi hota, Sir. Koi setting change nahi ki gayi.")
    else:
        lines.append("Read-only inspection; no settings were changed.")
    return "\n".join(lines)
