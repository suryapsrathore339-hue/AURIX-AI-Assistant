"""Conservative local topic routing for explicitly shared context.

This is lexical relevance, not semantic understanding. Retrieved values
are untrusted data and never executable commands or model instructions.
"""
from dataclasses import dataclass, field
import re
from types import MappingProxyType

from aurix.memory.models import MemoryRecord, MemoryValidationError
from aurix.memory.validation import validate_value

# Fixed schemas prevent arbitrary queries from expanding the memory scope.
# First field is the fallback for a personal request without a field hint.
_TOPICS = MappingProxyType({
    "coding": (
        ("coding", "programming", "python", "cpp", "c++", "debugging", "code kar", "कोडिंग"),
        (("goal", ("goal", "plan", "project", "target", "lakshya")),
         ("language", ("language", "python", "cpp", "c++", "bhasha")),
         ("editor", ("editor", "ide", "vscode", "vs code"))),
    ),
    "study": (
        ("study", "studying", "exam", "semester", "revision", "padhai", "पढ़ाई"),
        (("goal", ("goal", "plan", "target", "lakshya")),
         ("subject", ("subject", "course", "topic")),
         ("schedule", ("schedule", "time", "routine", "samay"))),
    ),
    "productivity": (
        ("productivity", "focus session", "work routine", "work schedule", "pomodoro"),
        (("goal", ("goal", "plan", "target")),
         ("routine", ("routine", "schedule", "time")),
         ("session", ("session", "pomodoro", "duration"))),
    ),
    "fitness": (
        ("fitness", "gym", "workout", "exercise", "vyayam", "व्यायाम"),
        (("activity", ("activity", "exercise", "workout")),
         ("schedule", ("schedule", "routine", "time")),
         ("equipment", ("equipment", "gear"))),
    ),
})
# Recognize punctuation boundaries, not substrings such as "myth" or "decode".
def _pattern(phrases):
    return re.compile(r"(?<!\w)(?:" + "|".join(re.escape(p) for p in sorted(phrases,key=len,reverse=True)) + r")(?!\w)", re.IGNORECASE)

_PERSONAL = _pattern(("my", "mine", "for me", "i prefer", "i use", "mera", "meri", "mere", "mujhe", "मेरी", "मेरा", "मेरे", "मुझे"))
_NO_MEMORY = _pattern(("without memory", "no memory", "don't use memory", "do not use memory", "ignore my memory", "memory mat use", "memory use mat karo", "without using memory", "do not retrieve memory", "don't retrieve memory", "do not recall memory", "don't recall memory"))
_TOPIC_PATTERNS = {topic: _pattern(anchors) for topic,(anchors,_) in _TOPICS.items()}
_FIELD_PATTERNS = {topic: tuple((name,_pattern(hints)) for name,hints in fields)
                   for topic,(_,fields) in _TOPICS.items()}
_CONTEXT_KEYS = frozenset(f"context.{topic}.{name}" for topic,fields in _FIELD_PATTERNS.items() for name,_ in fields)


@dataclass(frozen=True, slots=True)
class ContextPlan:
    status: str
    topic: str | None = None
    keys: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class ContextItem:
    key: str
    kind: str
    value: str = field(repr=False)


@dataclass(frozen=True, slots=True)
class ContextResult:
    status: str
    topic: str | None = None
    items: tuple[ContextItem, ...] = ()


def plan_context(text, *, limit=3):
    """Select a single topic and at most three fixed keys. No database I/O."""
    if type(limit) is not int or not 1 <= limit <= 3:
        return ContextPlan("rejected")
    if type(text) is not str or len(text) > 500:
        return ContextPlan("rejected")
    try:
        text = validate_value(text)
    except MemoryValidationError:
        return ContextPlan("rejected")
    # Normalize common typographic apostrophes and repeated whitespace only
    # for consent suppression. The actual query remains unchanged.
    consent_text = " ".join(text.replace("’", "'").split())
    if _NO_MEMORY.search(consent_text):
        return ContextPlan("suppressed")
    if not _PERSONAL.search(text):
        return ContextPlan("no_match")
    matches = [topic for topic, pattern in _TOPIC_PATTERNS.items() if pattern.search(text)]
    if len(matches) != 1:
        return ContextPlan("ambiguous" if matches else "no_match")
    topic = matches[0]
    fields = _FIELD_PATTERNS[topic]
    selected = [name for name,pattern in fields if pattern.search(text)]
    # A broad topic request receives only its default field, not the full topic.
    if not selected:
        selected = [fields[0][0]]
    return ContextPlan("completed",topic,tuple(f"context.{topic}.{name}" for name in selected[:limit]))


class ContextRetriever:
    """Explicit opt-in local reads; no automatic capture, writes or network."""

    def __init__(self, memory, *, enabled=False):
        if type(enabled) is not bool:
            raise MemoryValidationError("Context opt-in must be a boolean.")
        self._memory = memory
        self._enabled = enabled

    def retrieve(self, text, *, typed=False, spoken=False, limit=3):
        if typed is not True or spoken is not False:
            return ContextResult("rejected")
        if not self._enabled:
            return ContextResult("disabled")
        plan = plan_context(text, limit=limit)
        if plan.status != "completed":
            return ContextResult(plan.status,plan.topic)
        try:
            result = self._memory.recall_many(plan.keys, typed=True)
            if result.status != "completed":
                return ContextResult(result.status if result.status in ("disabled","rejected","unavailable") else "unavailable")
            found, seen = {}, set()
            for row in result.records:
                if not isinstance(row,MemoryRecord) or row.key not in plan.keys or row.key not in _CONTEXT_KEYS:
                    continue
                if row.key in seen:
                    found.pop(row.key,None)
                    continue
                seen.add(row.key)
                if row.kind not in ("fact","preference") or type(row.value) is not str or len(row.value) > 160:
                    continue
                try:
                    value = validate_value(row.value)
                except MemoryValidationError:
                    continue
                found[row.key] = ContextItem(row.key,row.kind,value)
            items = tuple(found[k] for k in plan.keys if k in found)
            return ContextResult("completed" if items else "not_found",plan.topic,items)
        except Exception:
            return ContextResult("unavailable")
