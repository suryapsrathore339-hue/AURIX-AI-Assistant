from dataclasses import dataclass


@dataclass(frozen=True)
class TranscriptionResult:

    text: str
    language: str | None
    audio_duration: float
    inference_time: float
    is_silent: bool = False

    @property
    def real_time_factor(self) -> float:

        if self.audio_duration <= 0:
            return 0.0

        return self.inference_time / self.audio_duration

    @property
    def has_text(self) -> bool:

        return bool(self.text.strip())

    @property
    def is_realtime(self) -> bool:

        return self.real_time_factor <= 1.0