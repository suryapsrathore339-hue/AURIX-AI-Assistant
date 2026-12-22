"""Explicit opt-in orchestration; private evidence stays out of model context."""
import unicodedata
from dataclasses import dataclass

from aurix.handlers.response_types import LocalSpeechResponse
from .executor import ExecutiveExecutor
from .observations import Execution
from .planner import ExecutivePlanner, ToolPlan
from .policy import classify_request, is_detailed_request
from .reasoning import interpret
from .communication import concise

HELP = ("Executive diagnostics (typed only): /diagnose performance; /diagnose cpu and ram; "
        "/diagnose battery; /diagnose gpu; /diagnose disk; /diagnose top processes; "
        "Why is my laptop slow? Append detailed to an explicit /diagnose request for raw readings.")

def claims_request(text):
    return type(text) is str and (
        unicodedata.normalize("NFKC", text).strip().casefold().startswith("/diagnose")
        or classify_request(text) is not None
    )

@dataclass(frozen=True, slots=True)
class DiagnosticResult:
    status: str
    text: str
    execution: Execution
    source: str = ""

class ExecutiveController:
    def __init__(self, *, planner=None, executor=None):
        self.planner = planner if planner is not None else ExecutivePlanner()
        self.executor = executor if executor is not None else ExecutiveExecutor()

    def diagnose(self, text, *, typed=False, spoken=False, use_model=False, detailed=True):
        scope = classify_request(text)
        if scope is None or typed is not True or spoken is not False:
            return DiagnosticResult("rejected", "Sir, type a supported /diagnose request explicitly.",
                                    Execution("rejected"))
        try:
            plan = self.planner.plan(text, typed=typed, spoken=spoken, use_model=use_model)
        except Exception:
            plan = None
        if type(plan) is not ToolPlan:
            return DiagnosticResult("rejected", "Sir, a valid diagnostic plan is unavailable.",
                                    Execution("rejected"))
        execution = self.executor.execute(text, plan, typed=typed, spoken=spoken)
        normalized = unicodedata.normalize("NFKC", text).casefold().rstrip("?.!")
        hinglish = (any(word in normalized.split() for word in ("mera", "kyun", "kyon", "hai"))
                    or any("\u0900" <= c <= "\u097f" for c in normalized))
        renderer = interpret if detailed is True or is_detailed_request(text) else concise
        answer = renderer(execution, performance=scope.intent == "performance", hinglish=hinglish)
        source = plan.source if plan.source in ("deterministic", "model", "deterministic_fallback") else ""
        return DiagnosticResult(execution.status, answer, execution, source)

    def handle(self, text, *, typed=False, spoken=False, use_model=False):
        return LocalSpeechResponse(self.diagnose(text, typed=typed, spoken=spoken,
                                                use_model=use_model, detailed=False).text)
