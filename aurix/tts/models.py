from dataclasses import dataclass

from aurix.config import config
from aurix.core.exceptions import VoiceConfigurationError


@dataclass(frozen=True)
class VoiceSettings:

    voice: str = config.tts_english_voice

    rate: int = config.tts_rate

    pitch: int = config.tts_pitch

    volume: int = config.tts_volume

    def __post_init__(self):

        if not self.voice.strip():
            raise VoiceConfigurationError(
                "Voice cannot be empty."
            )

        if not -50 <= self.rate <= 50:
            raise VoiceConfigurationError(
                "Invalid speech rate."
            )

        if not -50 <= self.pitch <= 50:
            raise VoiceConfigurationError(
                "Invalid speech pitch."
            )

        if not -100 <= self.volume <= 50:
            raise VoiceConfigurationError(
                "Invalid speech volume."
            )

    @property
    def formatted_rate(self) -> str:

        return f"{self.rate:+d}%"

    @property
    def formatted_pitch(self) -> str:

        return f"{self.pitch:+d}Hz"

    @property
    def formatted_volume(self) -> str:

        return f"{self.volume:+d}%"


@dataclass(frozen=True)
class SpeechResult:

    backend: str

    voice: str

    language: str

    synthesis_time: float

    playback_time: float

    audio_size: int

    @property
    def total_time(self) -> float:

        return self.synthesis_time + self.playback_time