from aurix.config import config
from aurix.handlers.memory import MemoryResponse
from aurix.handlers.response_types import LocalSpeechResponse

from aurix.tts.base import TTSBackend
from aurix.tts.language import detect_language, normalize_hinglish
from aurix.tts.models import SpeechResult
from aurix.tts.online import OnlineTTS
from aurix.tts.winrt import WinRTTTS

from aurix.core.exceptions import TTSError
from aurix.core.logger import get_logger


logger = get_logger("tts.manager")


class TTSManager:

    def __init__(
        self,
        online: TTSBackend | None = None,
        offline: TTSBackend | None = None,
        enabled: bool = config.tts_enabled,
        online_enabled: bool = config.tts_online_enabled,
        fallback_enabled: bool = config.tts_fallback_enabled
    ):

        self.online = (
            online
            if online is not None
            else OnlineTTS()
        )

        self.offline = (
            offline
            if offline is not None
            else WinRTTTS(persistent=True)
        )

        self.enabled = enabled

        self.online_enabled = online_enabled

        self.fallback_enabled = fallback_enabled

        self.last_result = None

    def enable(self) -> None:

        self.enabled = True

    def disable(self) -> None:

        self.enabled = False

    def set_online_mode(
        self,
        enabled: bool
    ) -> None:

        self.online_enabled = enabled

    @staticmethod
    def detect_language(text: str) -> str:

        return detect_language(text)

    def speak(
        self,
        text: str,
        language: str | None = None,
        sensitive: bool = False
    ) -> SpeechResult | None:

        self.last_result = None

        if not self.enabled:

            return None

        if not isinstance(text, str):

            return None

        # Inspect provenance before strip() converts a str subclass to str.
        if isinstance(text, MemoryResponse):
            return None
        if isinstance(text, LocalSpeechResponse):
            sensitive = True

        text = text.strip()

        if not text:

            return None

        if len(text) > config.tts_max_text_length:

            logger.warning(
                "Speech input exceeds length limit."
            )

            return None

        language = (
            language
            or self.detect_language(text)
        )

        if isinstance(language, str) and language.lower().strip() in {"hinglish", "hi-en"}:
            language = "hinglish"

        use_online = (
            self.online_enabled
            and not sensitive
        )

        if use_online:

            try:

                online_text = normalize_hinglish(text) if language == "hinglish" else text
                online_language = "hi" if language == "hinglish" else language
                if len(online_text) > config.tts_max_text_length:
                    online_text, online_language = text, "en"
                self.last_result = self.online.speak(online_text, online_language)

                return self.last_result

            except TTSError as error:

                logger.warning(
                    "Online TTS failed: %s",
                    type(error).__name__
                )

                if not self.fallback_enabled:

                    return None

        try:

            self.last_result = self.offline.speak(
                text,
                language
            )

            return self.last_result

        except TTSError as error:

            logger.warning(
                "Offline TTS failed: %s",
                type(error).__name__
            )

            return None

    def close(self) -> None:

        for backend in (
            self.online,
            self.offline
        ):

            close_method = getattr(
                backend,
                "close",
                None
            )

            if callable(close_method):

                close_method()
