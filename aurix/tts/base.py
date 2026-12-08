from abc import ABC, abstractmethod

from aurix.tts.models import SpeechResult


class TTSBackend(ABC):

    @abstractmethod
    def speak(
        self,
        text: str,
        language: str = "en"
    ) -> SpeechResult:

        """Convert text into audible speech."""

        pass