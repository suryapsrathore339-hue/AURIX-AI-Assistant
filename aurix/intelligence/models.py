
"""Data models for AURIX intent intelligence."""

from dataclasses import dataclass


@dataclass(frozen=True)
class IntentPrediction:
    text: str
    intent: str = "unknown"
    decision_score: float = 0.0
    margin: float = 0.0
    accepted: bool = False
    reason: str = ""
    inference_time: float = 0.0
    candidate_intent: str = "unknown"
    second_intent: str = "unknown"
    scope_probability: float = 0.0
    
    @property
    def latency_ms(self) -> float:
        return self.inference_time * 1000

    @property
    def is_unknown(self) -> bool:
        return self.intent == "unknown"
