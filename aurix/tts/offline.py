from time import perf_counter

from aurix.config import config
from aurix.tts.base import TTSBackend
from aurix.tts.models import SpeechResult

from aurix.core.exceptions import SpeechSynthesisError
from aurix.core.logger import get_logger


logger = get_logger("tts.offline")


class OfflineTTS(TTSBackend):

    def __init__(self, engine_factory=None):

        self._engine = None
        self._engine_factory = engine_factory

    @property
    def is_initialized(self) -> bool:

        return self._engine is not None

    def initialize(self):

        if self.is_initialized:
            return self._engine

        try:

            if self._engine_factory is None:

                import pyttsx3

                engine = pyttsx3.init("sapi5")

            else:

                engine = self._engine_factory()

            engine.setProperty(
                "rate",
                config.tts_offline_rate
            )

            engine.setProperty(
                "volume",
                config.tts_offline_volume
            )

            self._engine = engine

            logger.info(
                "Offline TTS initialized."
            )

            return self._engine

        except Exception as error:

            logger.error(
                "Offline initialization failed: %s",
                type(error).__name__
            )

            raise SpeechSynthesisError(
                "Unable to initialize offline TTS."
            ) from error

    @staticmethod
    def is_female_voice(voice) -> bool:

        gender = str(
            getattr(voice, "gender", "")
        ).lower()

        name = str(
            getattr(voice, "name", "")
        ).lower()

        female_names = (
            "zira",
            "hazel",
            "heera",
            "kalpana",
            "female"
        )

        return (
            gender == "female"
            or any(
                item in name
                for item in female_names
            )
        )

    @staticmethod
    def matches_language(
        voice,
        language: str
    ) -> bool:

        language = language.lower().split("-")[0]

        languages = getattr(
            voice,
            "languages",
            []
        ) or []

        for item in languages:

            if isinstance(item, bytes):

                item = item.decode(
                    "utf-8",
                    errors="ignore"
                )

            item = str(item).lower().strip(
                "\x00\x01\x02\x03\x04\x05"
            )

            if item.split("-")[0] == language:
                return True

        return False

    def select_voice(
        self,
        language: str = "en"
    ):

        engine = self.initialize()

        voices = engine.getProperty("voices")

        if not voices:

            raise SpeechSynthesisError(
                "No offline voices are available."
            )

        preferred = config.tts_offline_voice.strip()

        if preferred:

            for voice in voices:

                if preferred.lower() in {
                    voice.id.lower(),
                    voice.name.lower()
                }:

                    return voice

            raise SpeechSynthesisError(
                "Configured offline voice not found."
            )

        matching = [
            voice for voice in voices
            if self.matches_language(
                voice,
                language
            )
        ]

        candidates = matching or voices

        if config.tts_prefer_female:

            for voice in candidates:

                if self.is_female_voice(voice):

                    return voice

        return candidates[0]

    @staticmethod
    def validate_text(text: str) -> str:

        if not isinstance(text, str):

            raise SpeechSynthesisError(
                "Speech input must be a string."
            )

        text = text.strip()

        if not text:

            raise SpeechSynthesisError(
                "Speech input cannot be empty."
            )

        if len(text) > config.tts_max_text_length:

            raise SpeechSynthesisError(
                "Speech input exceeds maximum length."
            )

        return text

    def speak(
        self,
        text: str,
        language: str = "en"
    ) -> SpeechResult:

        text = self.validate_text(text)

        engine = self.initialize()

        try:

            voice = self.select_voice(language)

            engine.setProperty(
                "voice",
                voice.id
            )

            start = perf_counter()

            engine.say(text)

            engine.runAndWait()

            elapsed = perf_counter() - start

            logger.info(
                "Offline TTS completed | Voice: %s | "
                "Duration: %.3fs",
                voice.name,
                elapsed
            )

            return SpeechResult(
                backend="pyttsx3",
                voice=voice.name,
                language=language,
                synthesis_time=0.0,
                playback_time=elapsed,
                audio_size=0
            )

        except Exception as error:

            logger.error(
                "Offline speech failed: %s",
                type(error).__name__
            )

            self.close()

            raise SpeechSynthesisError(
                "Offline speech synthesis failed."
            ) from error

    def close(self) -> None:

        if self._engine is not None:

            try:

                self._engine.stop()

            except Exception:

                logger.warning(
                    "Offline TTS cleanup failed."
                )

            finally:

                self._engine = None