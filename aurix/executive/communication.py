"""Concise, local, evidence-grounded presentation; no model or tool invocation."""
from .reasoning import load_signals, interpret

_LABELS = {
    "resource_status": ("system resources", "system resources"),
    "cpu_status": ("CPU", "CPU"),
    "memory_status": ("memory", "memory"),
    "disk_status": ("system disk", "system disk"),
    "battery_status": ("battery", "battery"),
    "gpu_telemetry": ("GPU", "GPU"),
    "top_processes": ("process list", "process list"),
}

def _join(items):
    return ", ".join(items)

def concise(execution, *, performance=False, hinglish=False):
    if execution.status == "rejected":
        return "Diagnostic request rejected, Sir."
    if execution.status == "unavailable":
        return ("Sir, abhi diagnostic readings available nahi hain. Thodi der baad dobara check kijiye."
                if hinglish else "Sir, I couldn't retrieve the diagnostic readings. Please try again shortly.")
    metrics = {m.name:m.value for o in execution.observations for m in o.metrics}
    processes = tuple(p for o in execution.observations for p in o.processes)
    gpus = tuple(g for o in execution.observations for g in o.gpus)
    incomplete = [_LABELS[o.tool][int(hinglish)] for o in execution.observations
                  if o.status != "completed" and o.tool in _LABELS]

    # A dedicated process-list request is inherently detailed. Preserve the
    # accessible RSS list, even though broad performance questions omit it.
    if not performance and processes:
        return interpret(execution, hinglish=hinglish)

    lines = []
    if performance:
        signals = load_signals(metrics)
        needed = ("cpu_percent", "ram_percent", "disk_percent")
        if signals:
            descriptions = {"cpu_percent":"CPU load", "ram_percent":"RAM usage",
                            "disk_percent":"system disk space usage"}
            items = _join([descriptions[x] for x in signals])
            lines.append(f"Sir, {items} abhi high hai." if hinglish
                         else f"Sir, the current snapshot shows high {items}.")
        elif all(k in metrics for k in needed):
            lines.append("Sir, abhi ke readings mein CPU, RAM aur disk space par koi high-usage warning nahi dikh rahi."
                         if hinglish else
                         "Sir, the current CPU, memory and disk-space readings show no obvious high-load warning.")
        elif any(k in metrics for k in needed):
            lines.append("Sir, available readings mein high usage nahi dikhi, lekin check abhi incomplete hai."
                         if hinglish else "Sir, the available readings show no high-load warning, but the check is incomplete.")
        else:
            lines.append("Sir, resource load assess karne ke liye readings available nahi hain."
                         if hinglish else "Sir, there are not enough resource readings to assess load.")

        readings = []
        for key, title in (("cpu_percent","CPU"),("ram_percent","RAM"),("disk_percent","system disk used")):
            if key in metrics:
                readings.append(f"{title} {metrics[key]:.1f}%")
        if "ram_available_bytes" in metrics:
            readings.append(f"{metrics['ram_available_bytes']/2**30:.1f} GiB RAM available")
        if readings:
            lines.append(_join(readings)+".")
        if "cpu_percent" in signals:
            lines.append("CPU load lagatar high rehta hai ya nahi, ye check karna useful hoga."
                         if hinglish else "Check whether CPU load stays high while the slowdown occurs.")
        if "ram_percent" in signals:
            lines.append("Yahan memory pressure ek possible reason hai. Memory-heavy apps aur paging review kijiye."
                         if hinglish else "Memory pressure may be contributing; review memory-heavy apps and paging.")
            if processes:
                lines.append(("Accessible RSS list mein sabse upar " if hinglish else "Largest accessible RSS entry: ")
                             + f"{processes[0].name} ({processes[0].rss/1048576:.0f} MiB).")
        if "disk_percent" in signals:
            lines.append("Free space review kijiye; disk capacity se speed pata nahi chalti."
                         if hinglish else "Review free space; disk capacity alone does not indicate disk speed.")
        if not signals:
            lines.append("Lag kisi particular app mein ho raha hai ya poore system mein?"
                         if hinglish else "Is the slowdown limited to a particular app, or does it affect the whole system?")
        lines.append("Ek snapshot se exact cause confirm nahi hota."
                     if hinglish else "One snapshot cannot confirm the root cause.")
        if incomplete:
            lines.append(("Kuch data incomplete hai: " if hinglish else "Some readings are incomplete: ")
                         + _join(incomplete)+".")
        lines.append("Details ke liye /diagnose performance detailed type kijiye."
                     if hinglish else "For full readings, type /diagnose performance detailed.")
    else:
        segments = []
        for key, title in (("cpu_percent","CPU"),("ram_percent","RAM"),("disk_percent","System disk used"),
                           ("battery_percent","Battery"),("swap_percent","Swap used")):
            if key in metrics:
                segments.append(f"{title} {metrics[key]:.1f}%")
        for key, title in (("ram_available_bytes","RAM available"),("disk_free_bytes","System disk free")):
            if key in metrics:
                segments.append(f"{title} {metrics[key]/2**30:.1f} GiB")
        if "plugged" in metrics:
            segments.append("External power connected" if metrics["plugged"]
                            else "External power not connected")
        for gpu in gpus:
            fields = []
            if gpu.temperature_c is not None:
                fields.append(f"{gpu.temperature_c:.1f} C")
            if gpu.utilization_percent is not None:
                fields.append(f"{gpu.utilization_percent:.1f}% utilization")
            segments.append(f"{gpu.name}: "+_join(fields))
        if segments:
            lines.append("Sir, "+_join(segments)+".")
        if incomplete:
            lines.append("Some readings are incomplete: "+_join(incomplete)+".")
    lines.append("Koi setting change nahi ki gayi." if hinglish else "No settings were changed.")
    return "\n".join(lines)
