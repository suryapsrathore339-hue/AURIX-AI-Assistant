"""Deterministic read-only inventory and typed browser navigation."""
import re
from aurix.automation.browser.controller import BrowserController
from aurix.automation.browser.registry import WEBSITES
from aurix.automation.hardware.controller import HardwareController
from aurix.automation.peripherals.controller import PeripheralController

HARDWARE = {f"{key} information": key for key in ("processor", "gpu", "ram", "motherboard", "bios", "storage", "computer")}
HARDWARE["gpu telemetry"] = "gpu_telemetry"
PERIPHERALS = dict(zip(("usb devices", "audio devices", "microphone devices", "speaker devices", "display devices", "network adapters"), ("usb", "audio", "microphone", "speaker", "display", "network")))
HELP = "Device intelligence: " + "; ".join((*HARDWARE, *PERIPHERALS, "hardware status", "refresh hardware", "peripheral status", *("open " + key for key in WEBSITES), "open website URL", "search web QUERY", "search youtube QUERY")) + ". Browser commands require typed input; custom navigation and searches require confirmation."

READ_COMMANDS = frozenset((*HARDWARE, *PERIPHERALS, "hardware status", "refresh hardware", "peripheral status"))
REGISTERED = frozenset("open " + key for key in WEBSITES)
BROWSER_PREFIXES = ("open website", "search web", "search youtube", *REGISTERED)
HELP += " Append detailed to any hardware or peripheral command for raw properties."

def parse(text):
    if not isinstance(text, str) or len(text) > 500:
        return None
    normalized = " ".join(text.lower().split())
    if normalized.endswith(" detailed") and normalized[:-9] in READ_COMMANDS:
        op, value = parse(normalized[:-9])
        return op + "_detailed", value
    if normalized in HARDWARE:
        return "hardware", HARDWARE[normalized]
    if normalized in PERIPHERALS:
        return "peripheral", PERIPHERALS[normalized]
    if normalized in ("hardware status", "refresh hardware", "peripheral status"):
        return "inventory", normalized
    if normalized in REGISTERED:
        return "registered", normalized[5:]
    match = re.fullmatch(r"\s*(open\s+website|search\s+web|search\s+youtube)(?:[ \t]+(.*?))?\s*", text, re.I)
    if match:
        op = " ".join(match[1].lower().split()).split()[-1]
        return op, match[2] or ""
    if any(normalized.startswith(prefix + " ") for prefix in BROWSER_PREFIXES):
        return "invalid", ""
    return None

def safe(value):
    if value is None:
        return "unavailable"
    return "".join(c if c.isprintable() else " " for c in str(value))[:512]

def capacity(value, scale, unit):
    return f"{value / scale:.2f} {unit}" if type(value) is int and value >= 0 else "unavailable"

def summary(category, row):
    def v(key): return safe(row.get(key))
    if category == "processor":
        return f"{v('Name')} | {v('NumberOfCores')} cores / {v('NumberOfLogicalProcessors')} threads | max clock {v('MaxClockSpeed')} MHz"
    if category == "gpu":
        return f"{v('Name')} | dedicated VRAM: {capacity(row.get('vram_mib'),1024,'GiB')} | driver: {safe(row.get('nvidia_driver') or row.get('DriverVersion'))}"
    if category == "gpu_telemetry":
        return f"{v('Name')} | {v('temperature_c')} °C | utilization {v('utilization_percent')}%"
    if category == "ram":
        return f"{v('Manufacturer')} | {capacity(row.get('Capacity'),1024**3,'GiB')} | {'DDR5' if row.get('SMBIOSMemoryType') == 34 else 'memory type code '+v('SMBIOSMemoryType')} | configured speed {v('ConfiguredClockSpeed')} (WMI reported)"
    if category == "storage":
        return f"{v('Model')} | {capacity(row.get('Size'),10**9,'GB')} ({capacity(row.get('Size'),1024**3,'GiB')})"
    if category == "computer":
        return f"{v('Manufacturer')} {v('Model')} | {v('SystemType')} | usable memory {capacity(row.get('TotalPhysicalMemory'),1024**3,'GiB')}"
    if category == "motherboard":
        return f"{v('Manufacturer')} {v('Product')} | {v('Version')}"
    if category == "bios":
        return f"{v('Manufacturer')} | BIOS {v('SMBIOSBIOSVersion')}"
    if category == "display":
        return f"{v('name')} | {v('mode_width')} x {v('mode_height')} | {v('refresh_hz')} Hz | primary: {v('primary')}"
    if category == "network":
        return f"{v('name')} | {'up' if row.get('is_up') is True else 'down'} | link {v('link_mbps')} Mbps"
    if category == "usb":
        return f"{v('name')} | {v('category')} | count {v('occurrences')}"
    return "; ".join(f"{safe(k)}: {safe(value)}" for k,value in row.items())

def render(category, result, detailed=False):
    if result.status != "completed":
        return f"{category}: {result.status}."
    rows = result.records
    lines = [f"{category}: {len(rows)} records" + (" (cached)" if getattr(result, "cached", False) else "")]
    if not detailed and category in ("audio", "microphone", "speaker"):
        lines.append(f"Input-capable: {sum(r.get('input_channels',0)>0 for r in rows)}; output-capable: {sum(r.get('output_channels',0)>0 for r in rows)}")
        for key,label in (("default_input","Default input"),("default_output","Default output")):
            lines.append(label + ": " + (next((safe(r.get('name')) for r in rows if r.get(key) is True), "not listed")))
        lines.append("Use detailed for endpoint properties.")
    else:
        limit = 40 if detailed else 8
        for row in rows[:limit]:
            lines.append("; ".join(f"{safe(k)}: {safe(v)}" for k,v in row.items()) if detailed else summary(category,row))
        if len(rows)>limit:
            lines.append(f"Showing {limit} of {len(rows)} records." + (" Use detailed for more." if not detailed else ""))
    return bounded("\n".join(lines))

def bounded(text):
    return text if len(text)<=12000 else text[:11960]+"\n[Response truncated at length limit.]"

class DeviceIntelligenceHandler:
    def __init__(self, *, browser=None, hardware=None, peripherals=None, confirm=None):
        self.browser = browser if browser is not None else BrowserController(confirm=confirm)
        self.hardware = hardware if hardware is not None else HardwareController()
        self.peripherals = peripherals if peripherals is not None else PeripheralController()

    def handle(self, text, *, typed=False, spoken=False):
        request = parse(text)
        if request is None:
            return None
        op, value = request
        detailed = op.endswith("_detailed")
        if detailed:
            op = op[:-9]
        try:
            if op == "hardware":
                return render(value, self.hardware.get(value), detailed)
            if op == "peripheral":
                return render(value, self.peripherals.get(value), detailed)
            if op == "inventory":
                rows = self.peripherals.inventory() if value == "peripheral status" else self.hardware.snapshot(refresh=value == "refresh hardware")
                return bounded("\n".join(render(key, result, detailed) for key, result in rows.items()))
            if typed is not True or spoken is not False:
                return "Access denied, Sir. Type the browser command explicitly."
            if op == "invalid" or not value or any(ord(c) < 32 or ord(c) == 127 for c in text):
                return "Invalid browser request, Sir."
            result = self.browser.execute(op, value, typed=True, spoken=False)
            return "Browser navigation requested, Sir." if result.status == "requested" else f"Browser operation {result.status}, Sir."
        except Exception:
            return "Device intelligence unavailable, Sir."
