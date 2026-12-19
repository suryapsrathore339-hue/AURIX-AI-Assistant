"""Allowlisted communication preferences; no inference or automatic capture."""
from dataclasses import dataclass
from types import MappingProxyType

from aurix.memory.validation import validate_value
from aurix.memory.models import MemoryValidationError, MemoryRecord

OPTIONS = MappingProxyType({
    "address": frozenset(("sir", "mr. rathore", "none", "contextual")),
    "language": frozenset(("english", "hindi", "hinglish", "adaptive")),
    "tone": frozenset(("adaptive", "professional", "witty", "friendly", "analytical", "supportive")),
    "humor": frozenset(("off", "subtle", "medium", "adaptive")),
    "detail": frozenset(("brief", "balanced", "detailed", "adaptive")),
    "proactive": frozenset(("off", "occasional", "contextual")),
    "relationship": frozenset(("formal", "companion", "executive")),
    "correction": frozenset(("polite", "constructive")),
})
_KEYS = tuple("profile." + field for field in OPTIONS)


@dataclass(frozen=True, slots=True)
class UserProfile:
    address: str = "sir"
    language: str = "english"
    tone: str = "adaptive"
    humor: str = "subtle"
    detail: str = "balanced"
    proactive: str = "off"
    relationship: str = "formal"
    correction: str = "polite"

    def __post_init__(self):
        for field in OPTIONS:
            value = getattr(self, field)
            if type(value) is not str or value not in OPTIONS[field]:
                raise MemoryValidationError("Invalid communication preference.")

    @property
    def title(self):
        return self.title_for()

    def title_for(self, *, formal=False):
        """Resolve address from trusted situation metadata, not user text."""
        if type(formal) is not bool:
            raise MemoryValidationError("Invalid situation metadata.")
        return {"sir": "Sir", "mr. rathore": "Mr. Rathore", "none": "",
                "contextual": "Mr. Rathore" if formal else "Sir"}[self.address]


@dataclass(frozen=True, slots=True)
class ProfileResult:
    status: str
    profile: UserProfile = UserProfile()
    stored: tuple[str, ...] = ()
    invalid: tuple[str, ...] = ()


def normalize_preference(field, value):
    if type(field) is not str or field not in OPTIONS:
        raise MemoryValidationError("Unknown communication preference.")
    # Strict validation before trimming; canonical values only.
    normalized = validate_value(value).casefold()
    if normalized not in OPTIONS[field]:
        raise MemoryValidationError("Unsupported communication preference.")
    return normalized


class ProfileController:
    """Explicit local read/write API; caller must supply trusted provenance.

    Uses existing memory consent and opt-in, with a separate profile opt-in.
    No automatic reads, background observation, caches or external transmission.
    """

    def __init__(self, memory, *, enabled=False):
        if type(enabled) is not bool:
            raise MemoryValidationError("Profile opt-in must be a boolean.")
        self._memory = memory
        self._enabled = enabled

    def _access(self, typed, spoken):
        if typed is not True or spoken is not False:
            return "rejected"
        if not self._enabled:
            return "disabled"
        return None

    def snapshot(self, *, typed=False, spoken=False):
        access = self._access(typed, spoken)
        if access:
            return ProfileResult(access)
        try:
            result = self._memory.recall_many(_KEYS, typed=True)
            if result.status != "completed":
                return ProfileResult(result.status if result.status in
                                     ("disabled", "rejected", "unavailable") else "unavailable")
            values, invalid = {}, set()
            for row in result.records:
                if not isinstance(row, MemoryRecord) or row.key not in _KEYS:
                    continue
                field = row.key.removeprefix("profile.")
                if row.kind != "preference" or field in values or field in invalid:
                    invalid.add(field)
                    values.pop(field, None)
                    continue
                try:
                    values[field] = normalize_preference(field, row.value)
                except MemoryValidationError:
                    invalid.add(field)
            return ProfileResult("completed", UserProfile(**values),
                                 tuple(sorted(values)), tuple(sorted(invalid)))
        except Exception:
            return ProfileResult("unavailable")

    def set(self, field, value, *, typed=False, spoken=False):
        """Choose create or update, delegating explicit confirmation to memory."""
        access = self._access(typed, spoken)
        if access:
            return access
        try:
            value = normalize_preference(field, value)
            key = "profile." + field
            result = self._memory.execute("recall", key=key, typed=True)
            expected = None
            if result.status == "not_found":
                operation = "remember"
            elif result.status == "completed":
                if (len(result.records) != 1 or type(result.records[0]) is not MemoryRecord
                    or result.records[0].kind != "preference" or result.records[0].key != key):
                    return "conflict"
                operation = "update"
                expected = result.records[0]
            else:
                return result.status
            # The memory controller revalidates identity after confirmation.
            guard = {"expected_record": expected} if expected is not None else {}
            return self._memory.execute(operation, key=key, value=value,
                                        kind="preference", typed=True, **guard).status
        except MemoryValidationError:
            return "rejected"
        except Exception:
            return "unavailable"

    def reset(self, field, *, typed=False, spoken=False):
        access = self._access(typed, spoken)
        if access:
            return access
        if type(field) is not str or field not in OPTIONS:
            return "rejected"
        try:
            key = "profile." + field
            result = self._memory.execute("recall", key=key, typed=True)
            if result.status != "completed":
                return result.status
            if (len(result.records) != 1 or type(result.records[0]) is not MemoryRecord
                    or result.records[0].kind != "preference" or result.records[0].key != key):
                return "conflict"
            return self._memory.execute("forget", key=key, typed=True,
                                        expected_record=result.records[0]).status
        except Exception:
            return "unavailable"
