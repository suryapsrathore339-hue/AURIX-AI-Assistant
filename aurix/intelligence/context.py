
from __future__ import annotations

import math
import time

from collections import deque
from collections.abc import Callable
from dataclasses import dataclass

from aurix.intelligence.entities import (
    EntityType,
    normalize_entity_text,
)

from aurix.intelligence.structured_intent import (
    StructuredIntent,
    IntentSource,
    IntentDisposition,
)


# Only supported read-only resource commands
# are eligible for contextual suggestions.

CONTEXT_COMMANDS = {
    "system.battery": "battery",
    "system.cpu": "cpu",
    "system.ram": "ram",
    "system.disk": "disk",
    "system.uptime": "uptime",
    "system.info": "system status",
}


FOLLOW_UP_PHRASES = frozenset({
    "check it again",
    "check again",
    "check it",
    "show it again",
    "show again",
    "show it",
    "check that again",
    "check this again",
    "check once more",
    "again",
    "once more",
    "dobara check karo",
    "phir se check karo",
    "isko dobara check karo",
    "isko check karo",
    "दोबारा चेक करो",
    "फिर से चेक करो",
    "इसे दोबारा चेक करो",
    "इसे चेक करो",
    "दोबारा बताओ",
})


@dataclass(frozen=True, slots=True)
class ContextEntry:

    intent: str
    command: str
    timestamp: float


@dataclass(frozen=True, slots=True)
class ContextResolution:

    resolved: bool
    intent: str = "unknown"
    command: str | None = None
    reason: str = ""


class ContextManager:

    def __init__(
        self,
        max_entries: int = 10,
        ttl_seconds: float = 120.0,
        clock: Callable[[], float] | None = None,
    ) -> None:

        if (
            type(max_entries) is not int
            or not 1 <= max_entries <= 100
        ):
            raise ValueError(
                "max_entries must be between 1 and 100"
            )

        if (
            isinstance(ttl_seconds, bool)
            or not isinstance(ttl_seconds, (int, float))
            or not math.isfinite(ttl_seconds)
            or not 0 < ttl_seconds <= 3600
        ):
            raise ValueError(
                "Invalid context TTL"
            )

        if clock is not None and not callable(clock):
            raise TypeError("Clock must be callable")

        self._history: deque[ContextEntry] = deque(
            maxlen=max_entries
        )

        self._ttl = float(ttl_seconds)
        self._clock = clock or time.monotonic

    def _purge_expired(self) -> None:

        now = self._clock()

        while self._history:

            oldest = self._history[0]

            if now - oldest.timestamp < self._ttl:
                break

            self._history.popleft()

    @property
    def size(self) -> int:

        self._purge_expired()

        return len(self._history)

    @property
    def history(self) -> tuple[ContextEntry, ...]:

        self._purge_expired()

        return tuple(self._history)

    def clear(self) -> None:

        self._history.clear()

    def latest(self) -> ContextEntry | None:

        self._purge_expired()

        if not self._history:
            return None

        return self._history[-1]

    def record(
        self,
        result: StructuredIntent,
        *,
        execution_succeeded: bool = False,
    ) -> bool:

        if not isinstance(result, StructuredIntent):
            return False

        # Suggestions must never become trusted context.
        if execution_succeeded is not True:
            self.clear()
            return False

        if result.source is not IntentSource.DETERMINISTIC:
            self.clear()
            return False

        if result.disposition is not IntentDisposition.MATCHED:
            self.clear()
            return False

        expected_command = CONTEXT_COMMANDS.get(
            result.intent
        )

        if (
            expected_command is None
            or result.command != expected_command
        ):
            self.clear()
            return False

        self._purge_expired()

        self._history.append(
            ContextEntry(
                intent=result.intent,
                command=expected_command,
                timestamp=self._clock(),
            )
        )

        return True

    @staticmethod
    def normalize_follow_up(text: str) -> str:

        normalized = normalize_entity_text(text)

        normalized = normalized.strip(
            " \t\r\n.,!?;:।"
        )

        return " ".join(normalized.split())

    def resolve(
        self,
        result: StructuredIntent,
    ) -> ContextResolution:

        if not isinstance(result, StructuredIntent):

            return ContextResolution(
                resolved=False,
                reason="invalid_input",
            )

        if result.is_matched:

            return ContextResolution(
                resolved=False,
                reason="already_matched",
            )

        normalized = self.normalize_follow_up(
            result.text
        )

        if normalized not in FOLLOW_UP_PHRASES:

            return ContextResolution(
                resolved=False,
                reason="unsupported_follow_up",
            )

        if result.has_entity(EntityType.APPLICATION):

            return ContextResolution(
                resolved=False,
                reason="explicit_application",
            )

        if result.has_entity(EntityType.SYSTEM_RESOURCE):

            return ContextResolution(
                resolved=False,
                reason="explicit_resource",
            )

        if result.has_entity(EntityType.FILENAME):

            return ContextResolution(
                resolved=False,
                reason="explicit_filename",
            )

        if (
            result.has_entity(EntityType.PERCENTAGE)
            or result.has_entity(EntityType.DURATION)
        ):

            return ContextResolution(
                resolved=False,
                reason="explicit_parameter",
            )

        entry = self.latest()

        if entry is None:

            return ContextResolution(
                resolved=False,
                reason="missing_or_expired_context",
            )

        return ContextResolution(
            resolved=True,
            intent=entry.intent,
            command=entry.command,
            reason="resolved_recent_command",
        )
