"""Bounded model proposals, independently validated; executable tools absent."""
from dataclasses import dataclass
import json

from .policy import classify_request, DiagnosticScope
from .registry import TOOLS, MAX_TOOLS

@dataclass(frozen=True, slots=True)
class ToolPlan:
    status: str
    intent: str = ""
    tools: tuple[str, ...] = ()
    source: str = ""
    reason: str = ""

def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate key")
        result[key] = value
    return result

def _bad_constant(value):
    raise ValueError("Non-finite JSON")

def validate_proposal(raw, scope):
    """Exact JSON object shape plus per-request scope and coverage checks."""
    if type(raw) is not str or len(raw) > 1024 or type(scope) is not DiagnosticScope:
        return None
    try:
        obj = json.loads(raw, object_pairs_hook=_unique, parse_constant=_bad_constant)
    except (ValueError, RecursionError):
        return None
    if type(obj) is not dict or set(obj) != {"tools"}:
        return None
    names = obj["tools"]
    if type(names) is not list or not 1 <= len(names) <= MAX_TOOLS:
        return None
    if any(type(name) is not str or name not in TOOLS or name not in scope.allowed for name in names):
        return None
    if len(set(names)) != len(names):
        return None
    if scope.model_selection:
        # Performance diagnosis needs a resource baseline, not arbitrary
        # telemetry. Avoid redundant combined and individual readings.
        group = {"cpu_status", "memory_status", "disk_status"}
        chosen = set(names)
        if "resource_status" in chosen:
            if chosen & group:
                return None
        elif not {"cpu_status", "memory_status"} <= chosen:
            return None
    elif tuple(names) != scope.defaults:
        return None
    return tuple(names)

def build_plan_messages(text):
    scope = classify_request(text)
    if scope is None or not scope.model_selection:
        raise ValueError("No eligible model planning scope")
    descriptions = "; ".join(f"{name}: {TOOLS[name].description}" for name in scope.allowed)
    # Send only the already classified fixed intent, not user/private text.
    return [
        {"role":"system","content": (
            'Return only a JSON object with the shape {"tools":["tool_name"]}. '
            "Select one to three read-only diagnostics from this allowlist: " + descriptions +
            ". For performance, include resource_status OR both cpu_status and memory_status. "
            "Do not combine resource_status with individual CPU, RAM or disk status. "
            "Use top_processes when useful. Never claim execution. No other keys or commentary."
        )},
        {"role":"user","content":"Plan a diagnostic inspection for local computer performance."},
    ]

class ExecutivePlanner:
    def __init__(self, provider=None):
        self.provider = provider

    def plan(self, text, *, typed=False, spoken=False, use_model=False):
        if typed is not True or spoken is not False:
            return ToolPlan("rejected", reason="Typed authorization required")
        scope = classify_request(text)
        if scope is None:
            return ToolPlan("rejected", reason="Outside diagnostic scope")
        if use_model is True and scope.model_selection:
            try:
                from aurix.generative import GenerationResult, OllamaProvider
                provider = self.provider if self.provider is not None else OllamaProvider()
                result = provider.generate_plan(text)
                if isinstance(result, GenerationResult) and result.status == "completed":
                    names = validate_proposal(result.text, scope)
                    if names is not None:
                        return ToolPlan("planned", scope.intent, names, "model")
            except Exception:
                pass
            # No model-generated names survive rejection. The fixed fallback
            # comes exclusively from trusted request policy.
            return ToolPlan("planned", scope.intent, scope.defaults, "deterministic_fallback")
        return ToolPlan("planned", scope.intent, scope.defaults, "deterministic")
