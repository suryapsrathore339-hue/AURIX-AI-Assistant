"""Narrow diagnostic admission. Unknown or compound requests are not authorized."""
from dataclasses import dataclass
import re
import unicodedata

@dataclass(frozen=True, slots=True)
class DiagnosticScope:
    intent: str
    allowed: tuple[str, ...]
    defaults: tuple[str, ...]
    model_selection: bool = False

PERFORMANCE = DiagnosticScope("performance", (
    "resource_status", "cpu_status", "memory_status", "disk_status", "top_processes",
), ("resource_status", "top_processes"), True)

_DIRECT = {
    "cpu": ("cpu_status",), "cpu status": ("cpu_status",), "cpu diagnostics": ("cpu_status",),
    "ram": ("memory_status",), "memory": ("memory_status",), "ram status": ("memory_status",),
    "memory status": ("memory_status",), "disk": ("disk_status",), "disk status": ("disk_status",),
    "battery": ("battery_status",), "battery status": ("battery_status",),
    "gpu": ("gpu_telemetry",), "gpu telemetry": ("gpu_telemetry",),
    "top processes": ("top_processes",), "resource status": ("resource_status",),
    "cpu and ram": ("cpu_status", "memory_status"),
    "cpu and ram status": ("cpu_status", "memory_status"),
}
_PERFORMANCE = re.compile(
    r"(?:performance|performance diagnosis|diagnose performance|"
    r"(?:why is|why's) my (?:laptop|computer|pc) (?:so )?(?:slow|lagging)|"
    r"my (?:laptop|computer|pc) is (?:running )?(?:very |too )?slow|"
    r"(?:mera|mera ye) (?:laptop|computer|pc) (?:aaj )?(?:kaafi |bahut )?slow (?:kyun |kyon )?(?:chal raha hai|hai)|"
    r"laptop slow kyun chal raha hai|laptop slow hai|"
    r"मेरा लैपटॉप धीमा क्यों चल रहा है|मेरा कंप्यूटर धीमा है)"
)

def _normalized(text):
    if (type(text) is not str or not 1 <= len(text) <= 500
            or any(unicodedata.category(c).startswith("C") or (c.isspace() and c != " ") for c in text)):
        return None
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split()).rstrip("?.!")

def classify_request(text, *, explicit=False):
    """Detailed is a presentation option, not additional authority."""
    normalized = _normalized(text)
    if normalized is None:
        return None
    if normalized.startswith("/diagnose "):
        explicit = True
        normalized = normalized[10:].strip()
        if normalized.endswith(" detailed"):
            normalized = normalized[:-9].strip()
    if _PERFORMANCE.fullmatch(normalized):
        # Bare diagnostic names are allowed only in explicit mode; full
        # natural performance phrases carry a diagnostic request themselves.
        if not explicit and normalized in ("performance", "performance diagnosis", "diagnose performance"):
            return None
        return PERFORMANCE
    if explicit and normalized in _DIRECT:
        tools = _DIRECT[normalized]
        return DiagnosticScope("read_status", tools, tools)
    return None

def is_detailed_request(text):
    normalized = _normalized(text)
    return bool(normalized and normalized.startswith("/diagnose ")
                and normalized.endswith(" detailed") and classify_request(text) is not None)
