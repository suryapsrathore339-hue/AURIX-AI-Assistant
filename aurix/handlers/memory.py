"""Strict memory command grammar and text-only responses.

No memory operation is registered with intent classification, contextual
resolution, speech recovery, desktop automation or the command registry.
"""
from dataclasses import dataclass
import re
import unicodedata

HELP = (
    "Persistent memory (typed only; disabled unless configured): "
    "memory status; remember [fact|preference] KEY as VALUE; recall KEY; "
    "update KEY to VALUE; forget KEY; search memories QUERY; "
    "prefix memories PREFIX; show memories. Saving, updating and forgetting "
    "require confirmation. Memory responses are text-only."
)
_INVALID = "Invalid memory command, Sir. See help for memory syntax."
_TYPED = "Access denied, Sir. Type memory commands explicitly."
_DISABLED = "Persistent memory is disabled, Sir."
_RESERVED = re.compile(
    r"^(?:remember\b|recall\b|forget\b|update\b|"
    r"(?:search|prefix)\s+memor(?:y|ies)\b|show\s+memories\b|memory\s+status\b)",
    re.I,
)

class MemoryResponse(str):
    """A string compatible with process_command, marked for local text only."""

@dataclass(frozen=True, slots=True)
class MemoryRequest:
    operation: str
    key: str | None = None
    value: str | None = None
    kind: str | None = None
    query: str | None = None

def is_memory_command(text):
    # The reservation check deliberately recognizes malformed commands as well.
    # Ordinary 'memory diagnostics', 'search web' and 'search youtube' are not
    # memory commands.
    return isinstance(text, str) and bool(_RESERVED.match(text.lstrip()))

def parse(text):
    if not is_memory_command(text):
        return None
    invalid = MemoryRequest("invalid")
    if len(text) > 500 or any(unicodedata.category(c).startswith("C") for c in text):
        return invalid
    text = text.strip(" ")
    if re.fullmatch(r"memory +status", text, re.I):
        return MemoryRequest("status")
    if re.fullmatch(r"show +memories", text, re.I):
        return MemoryRequest("list")
    match = re.fullmatch(r"remember +(?:(fact|preference) +)?(.+?) +as +(.+)", text, re.I)
    if match:
        kind, key, value = match.groups()
        return MemoryRequest("remember", key=key.strip(), value=value.strip(),
                             kind=kind.lower() if kind else "fact")
    match = re.fullmatch(r"update +(.+?) +to +(.+)", text, re.I)
    if match:
        return MemoryRequest("update", key=match[1].strip(), value=match[2].strip())
    match = re.fullmatch(r"(recall|forget) +(.+)", text, re.I)
    if match:
        return MemoryRequest(match[1].lower(), key=match[2].strip())
    match = re.fullmatch(r"(search|prefix) +memories +(.+)", text, re.I)
    if match:
        return MemoryRequest(match[1].lower(), query=match[2].strip())
    return invalid

def _safe(text):
    return "".join(c if c.isprintable() and not unicodedata.category(c).startswith("C") else " "
                   for c in text)

class MemoryHandler:
    def __init__(self, controller=None):
        self.controller = controller

    def handle(self, text, *, typed=False, spoken=False):
        request = parse(text)
        if request is None:
            return None
        if typed is not True or spoken is not False:
            return MemoryResponse(_TYPED)
        if request.operation == "invalid":
            return MemoryResponse(_INVALID)
        if self.controller is None:
            return MemoryResponse(_DISABLED)
        try:
            result = self.controller.execute(
                request.operation, typed=True, spoken=False, key=request.key,
                value=request.value, kind=request.kind, query=request.query,
            )
            return self._render(request, result)
        except Exception:
            # Do not propagate raw memory values or exception details to logs.
            return MemoryResponse("Local memory is unavailable, Sir.")

    @staticmethod
    def _render(request, result):
        responses = {
            "enabled": "Persistent memory is enabled, Sir. Local text only; storage is not encrypted.",
            "disabled": _DISABLED,
            "rejected": "Invalid or sensitive memory request, Sir.",
            "cancelled": "Memory operation cancelled, Sir.",
            "expired": "Memory confirmation expired, Sir.",
            "conflict": "Memory already exists or changed, Sir. Recall it and retry explicitly.",
            "not_found": "No matching memory, Sir.",
            "unavailable": "Local memory is unavailable, Sir.",
        }
        if result.status != "completed":
            return MemoryResponse(responses.get(result.status, "Local memory is unavailable, Sir."))
        if request.operation == "remember":
            return MemoryResponse("Memory saved, Sir.")
        if request.operation == "update":
            return MemoryResponse("Memory updated, Sir.")
        if request.operation == "forget":
            return MemoryResponse("Memory forgotten, Sir.")
        if not result.records:
            return MemoryResponse("No matching memories, Sir.")
        lines = [f"Memories: {len(result.records)}"]
        for row in result.records:
            line = f"{_safe(row.key)} [{_safe(row.kind)}]: {_safe(row.value)}"
            if sum(map(len, lines)) + len(lines) + len(line) > 6000:
                lines.append("[Further results omitted at display limit.]")
                break
            lines.append(line)
        return MemoryResponse("\n".join(lines))
