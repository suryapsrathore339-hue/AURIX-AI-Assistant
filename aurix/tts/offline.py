from time import perf_counter

from aurix.config import config
from aurix.tts.base import TTSBackend
from aurix.tts.language import normalize_hinglish
from aurix.tts.models import SpeechResult
from aurix.core.logger import get_logger

from aurix.core.exceptions import (
    SpeechSynthesisError,
    VoiceConfigurationError
)


logger = get_logger("tts.offline")


class OfflineTTS(TTSBackend):

    def __init__(self, engine_factory=None):

        self._engine = None
        self._engine_factory = engine_factory

    @property
    def is_initialized(self) -> bool:

        return self._engine is not None

    @staticmethod
    def convert_rate(rate: int) -> int:

        sapi_rate = round((rate - 175) / 20)

        return max(-10, min(10, sapi_rate))

    @staticmethod
    def convert_volume(volume: float) -> int:

        return max(0, min(100, round(volume * 100)))

    def initialize(self) -> None:

        if self.is_initialized:
            return

        try:

            if self._engine_factory is not None:

                self._engine = self._engine_factory()

            else:

                import win32com.client

                self._engine = win32com.client.Dispatch(
                    "SAPI.SpVoice"
                )

            self._engine.Rate = self.convert_rate(
                config.tts_offline_rate
            )

            self._engine.Volume = self.convert_volume(
                config.tts_offline_volume
            )

            logger.info(
                "Native Windows SAPI5 initialized."
            )

        except Exception as error:

            self._engine = None

            raise SpeechSynthesisError(
                "Unable to initialize Windows SAPI5."
            ) from error

    def get_available_voices(self) -> list:

        self.initialize()

        voices = self._engine.GetVoices()

        return [
            voices.Item(index)
            for index in range(voices.Count)
        ]

    @staticmethod
    def language_ids(voice):
        try:
            result = []
            for code in str(voice.GetAttribute("Language")).split(";"):
                try:
                    result.append(int(code.strip(), 16))
                except ValueError:
                    continue
            return tuple(result)
        except Exception:
            return ()

    @staticmethod
    def matches_language(voice, language: str) -> bool:
        requested = language.lower().strip()
        primary = 0x39 if requested.startswith("hi") else 0x09
        return any(code & 0x3FF == primary for code in OfflineTTS.language_ids(voice))

    @staticmethod
    def is_female_voice(voice) -> bool:

        try:

            gender = str(
                voice.GetAttribute("Gender")
            ).lower()

            if gender == "female":
                return True

        except Exception:
            pass

        description = voice.GetDescription().lower()

        female_names = (
            "zira",
            "hazel",
            "heera",
            "kalpana",
            "female"
        )

        return any(
            name in description
            for name in female_names
        )

    def select_voice(self, language: str = "en"):

        voices = self.get_available_voices()

        if not voices:

            raise VoiceConfigurationError(
                "No offline speech voices are available."
            )

        preferred = config.tts_offline_voice.strip().lower()

        if preferred:

            for voice in voices:

                description = voice.GetDescription().lower()

                voice_id = str(voice.Id).lower()

                if preferred in description or preferred == voice_id:

                    return voice

        matching = [
            voice
            for voice in voices
            if self.matches_language(voice, language)
        ]

        candidates = matching or voices

        if config.tts_prefer_female:
            female = [voice for voice in candidates if self.is_female_voice(voice)]
            if female:
                candidates = female

        # Prefer Indian locale within the compatible gender/language set.
        indian = 0x0439 if language.lower().strip().startswith("hi") else 0x4009
        for voice in candidates:
            if indian in self.language_ids(voice):
                return voice

        return candidates[0]

    def validate_text(self, text: str) -> str:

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

        try:

            self.initialize()

            mixed = language.lower().strip() == "hinglish"
            selected_language = "hi" if mixed else language
            voice = self.select_voice(selected_language)
            if mixed:
                if self.matches_language(voice, "hi"):
                    candidate = normalize_hinglish(text)
                    if len(candidate) <= config.tts_max_text_length:
                        text = candidate
                        language = "hi"
                    else:
                        language = "hinglish"
                else:
                    # Without Hindi support, preserve Roman pronunciation input.
                    language = "en" if self.matches_language(voice, "en") else "hinglish"

            self._engine.Voice = voice

            voice_name = voice.GetDescription()

            start = perf_counter()

            # Synchronous playback, treating input as plain text.
            self._engine.Speak(text, 16)

            elapsed = perf_counter() - start

            logger.info(
                "Native SAPI5 completed | Voice: %s | Duration: %.3fs",
                voice_name,
                elapsed
            )

            return SpeechResult(
                backend="sapi5",
                voice=voice_name,
                language=language,
                synthesis_time=0.0,
                playback_time=elapsed,
                audio_size=0
            )

        except Exception as error:

            self.close()

            logger.warning(
                "Native SAPI5 speech failed: %s",
                type(error).__name__
            )

            raise SpeechSynthesisError(
                "Offline speech synthesis failed."
            ) from error

    def close(self) -> None:

        self._engine = None
