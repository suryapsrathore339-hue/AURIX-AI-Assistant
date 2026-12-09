
from dataclasses import dataclass


@dataclass(frozen=True)
class WakeWordResult:

    model_name: str
    score: float
    detected: bool
    timestamp: float
    inference_time: float
    cooldown_active: bool = False
    discontinuity: bool = False

    @property
    def confidence_percentage(self) -> float:

        return self.score * 100


@dataclass(frozen=True)
class WakeWordStatistics:

    processed_chunks: int
    total_detections: int
    suppressed_detections: int
    discontinuities: int
    average_inference_time: float
