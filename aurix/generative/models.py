"""Bounded configuration and result types for local text generation."""
from dataclasses import dataclass
from math import isfinite

PRIMARY_MODEL = "qwen3.5:4b-q4_K_M"
SECONDARY_MODEL = "qwen3:4b-q4_K_M"
LOCAL_MODELS = frozenset((PRIMARY_MODEL, SECONDARY_MODEL))
LANGUAGES = frozenset(("en", "hinglish", "hi"))


@dataclass(frozen=True, slots=True)
class GenerationConfig:
    model: str = PRIMARY_MODEL
    num_ctx: int = 4096
    num_predict: int = 384
    temperature: float = 0.3
    timeout_seconds: float = 30.0
    keep_alive_minutes: int = 5

    def __post_init__(self):
        if type(self.keep_alive_minutes) is not int or not 0 <= self.keep_alive_minutes <= 15:
            raise ValueError("Model residency must be between 0 and 15 minutes")
        if type(self.model) is not str or self.model not in LOCAL_MODELS:
            raise ValueError("Unsupported local model")
        if type(self.num_ctx) is not int or not 2048 <= self.num_ctx <= 4096:
            raise ValueError("Context outside supported bounds")
        if type(self.num_predict) is not int or not 32 <= self.num_predict <= 512:
            raise ValueError("Output budget outside supported bounds")
        if (type(self.temperature) not in (int, float)
                or not isfinite(self.temperature)
                or not 0 <= self.temperature <= 1):
            raise ValueError("Invalid temperature")
        if (type(self.timeout_seconds) not in (int, float)
                or not isfinite(self.timeout_seconds)
                or not 1 <= self.timeout_seconds <= 120):
            raise ValueError("Invalid timeout")


@dataclass(frozen=True, slots=True)
class GenerationResult:
    status: str
    text: str = ""
    reason: str = ""
    model: str = ""
    latency_seconds: float = 0.0
    first_token_seconds: float | None = None
    output_tokens: int = 0
    tokens_per_second: float = 0.0
    stop_reason: str = ""
