"""Immutable, nonclinical conversational signal estimates."""
from dataclasses import dataclass
from typing import Literal

Emotion = Literal["neutral", "happiness", "excitement", "frustration",
                  "disappointment", "sadness", "anxiety", "anger",
                  "confusion", "uncertainty"]
Evidence = Literal["none", "explicit", "situational", "ambiguous"]

@dataclass(frozen=True, slots=True)
class AffectResult:
    emotion: Emotion = "neutral"
    evidence: Evidence = "none"
    cues: tuple[str, ...] = ()
    possible_sarcasm: bool = False

    @property
    def uncertain(self) -> bool:
        return self.evidence in ("none", "situational", "ambiguous")
