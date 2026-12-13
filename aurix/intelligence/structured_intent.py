
from __future__ import annotations

import math

from dataclasses import dataclass
from enum import Enum

from aurix.intelligence.entities import (
    Entity,
    EntityType,
)


class IntentSource(str, Enum):
    DETERMINISTIC = "deterministic"
    SPEECH_RECOVERY = "speech_recovery"
    ML = "ml"
    CONTEXT = "context"
    UNKNOWN = "unknown"


class IntentDisposition(str, Enum):
    MATCHED = "matched"
    SUGGESTION = "suggestion"
    CLARIFICATION = "clarification"
    REJECTED = "rejected"


@dataclass(frozen=True, slots=True)
class StructuredIntent:

    text: str
    intent: str

    source: IntentSource
    disposition: IntentDisposition

    entities: tuple[Entity, ...] = ()

    command: str | None = None
    reason: str = ""

    scope_probability: float | None = None
    decision_score: float | None = None
    margin: float | None = None

    context_used: bool = False

    def __post_init__(self) -> None:

        if not isinstance(self.text, str):
            raise TypeError("Text must be a string")

        if len(self.text) > 500:
            raise ValueError("Input exceeds maximum length")

        if (
            not isinstance(self.intent, str)
            or not self.intent.strip()
        ):
            raise ValueError("Intent must not be empty")

        if not isinstance(self.source, IntentSource):
            raise TypeError("Invalid intent source")

        if not isinstance(
            self.disposition, IntentDisposition
        ):
            raise TypeError("Invalid intent disposition")

        if not isinstance(self.entities, tuple):
            raise TypeError("Entities must be a tuple")

        if not all(
            isinstance(entity, Entity)
            for entity in self.entities
        ):
            raise TypeError("Invalid entity object")

        if not isinstance(self.reason, str):
            raise TypeError("Reason must be a string")

        if type(self.context_used) is not bool:
            raise TypeError("Invalid context flag")

        if self.command is not None:
            if (
                not isinstance(self.command, str)
                or not self.command.strip()
            ):
                raise ValueError("Invalid command")

        if self.disposition in (
            IntentDisposition.MATCHED,
            IntentDisposition.SUGGESTION,
        ):
            if self.command is None:
                raise ValueError(
                    "A matched or suggested intent "
                    "requires a command"
                )

            if self.intent == "unknown":
                raise ValueError(
                    "Unknown intent cannot have a match"
                )

            if self.source is IntentSource.UNKNOWN:
                raise ValueError(
                    "Unknown source cannot provide a match"
                )

        if (
            self.disposition is IntentDisposition.MATCHED
            and self.source is not IntentSource.DETERMINISTIC
        ):
            raise ValueError(
                "Only deterministic requests may be matched"
            )

        if self.disposition in (
            IntentDisposition.REJECTED,
            IntentDisposition.CLARIFICATION,
        ):
            if self.command is not None:
                raise ValueError(
                    "Unresolved intents cannot contain commands"
                )

        if self.scope_probability is not None:

            self._validate_number(
                self.scope_probability,
                "scope_probability",
            )

            if not 0 <= self.scope_probability <= 1:
                raise ValueError(
                    "Scope probability must be within [0, 1]"
                )

        if self.decision_score is not None:
            self._validate_number(
                self.decision_score,
                "decision_score",
            )

        if self.margin is not None:

            self._validate_number(
                self.margin,
                "margin",
            )

            if self.margin < 0:
                raise ValueError(
                    "Margin cannot be negative"
                )

    @staticmethod
    def _validate_number(
        value: float,
        name: str,
    ) -> None:

        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
        ):
            raise ValueError(
                f"{name} must be a finite number"
            )

    @property
    def is_matched(self) -> bool:
        return (
            self.disposition
            is IntentDisposition.MATCHED
        )

    @property
    def is_suggestion(self) -> bool:
        return (
            self.disposition
            is IntentDisposition.SUGGESTION
        )

    @property
    def requires_clarification(self) -> bool:
        return (
            self.disposition
            is IntentDisposition.CLARIFICATION
        )

    @property
    def is_rejected(self) -> bool:
        return (
            self.disposition
            is IntentDisposition.REJECTED
        )

    def get_entities(
        self,
        entity_type: EntityType,
    ) -> tuple[Entity, ...]:

        return tuple(
            entity
            for entity in self.entities
            if entity.type is entity_type
        )

    def get_entity_values(
        self,
        entity_type: EntityType,
    ) -> tuple[str | int | float, ...]:

        return tuple(
            entity.value
            for entity in self.get_entities(entity_type)
        )

    def has_entity(
        self,
        entity_type: EntityType,
    ) -> bool:

        return any(
            entity.type is entity_type
            for entity in self.entities
        )

    def to_dict(self) -> dict:

        return {
            "text": self.text,
            "intent": self.intent,
            "source": self.source.value,
            "disposition": self.disposition.value,
            "command": self.command,
            "reason": self.reason,
            "scope_probability": self.scope_probability,
            "decision_score": self.decision_score,
            "margin": self.margin,
            "context_used": self.context_used,
            "entities": [
                {
                    "type": entity.type.value,
                    "value": entity.value,
                    "text": entity.text,
                    "start": entity.start,
                    "end": entity.end,
                }
                for entity in self.entities
            ],
        }
