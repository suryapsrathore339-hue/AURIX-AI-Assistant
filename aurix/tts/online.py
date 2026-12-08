import asyncio
import tempfile

from pathlib import Path
from time import perf_counter

from aurix.config import config

from aurix.tts.base import TTSBackend
from aurix.tts.models import VoiceSettings, SpeechResult
from aurix.tts.player import AudioPlayer

from aurix.core.exceptions import SpeechSynthesisError
from aurix.core.logger import get_logger


logger = get_logger("tts.online")


class OnlineTTS(TTSBackend):

    def __init__(
        self,
        player: AudioPlayer | None = None
    ):

        self.player = (
            player
            if player is not None
            else AudioPlayer()
        )

    @staticmethod
    def select_voice(language: str) -> str:

        language = language.lower().strip()

        if language in {"hi", "hi-in", "hindi"}:

            return config.tts_hindi_voice

        return config.tts_english_voice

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

    async def synthesize(
        self,
        text: str,
        settings: VoiceSettings,
        output: Path
    ) -> None:

        try:

            import edge_tts

            communicate = edge_tts.Communicate(
                text=text,
                voice=settings.voice,
                rate=settings.formatted_rate,
                pitch=settings.formatted_pitch,
                volume=settings.formatted_volume
            )

            await asyncio.wait_for(
                communicate.save(str(output)),
                timeout=config.tts_timeout
            )

        except Exception as error:

            logger.error(
                "Speech synthesis failed: %s",
                type(error).__name__
            )

            raise SpeechSynthesisError(
                "Online speech synthesis failed."
            ) from error

    def speak(
        self,
        text: str,
        language: str = "en"
    ) -> SpeechResult:

        text = self.validate_text(text)

        voice = self.select_voice(language)

        settings = VoiceSettings(voice=voice)

        with tempfile.TemporaryDirectory() as directory:

            output = Path(directory) / "speech.mp3"

            start = perf_counter()

            asyncio.run(
                self.synthesize(
                    text,
                    settings,
                    output
                )
            )

            synthesis_time = perf_counter() - start

            if not output.is_file() or output.stat().st_size == 0:

                raise SpeechSynthesisError(
                    "Generated audio is empty or missing."
                )

            audio_size = output.stat().st_size

            playback_time = self.player.play(output)

            result = SpeechResult(
                backend="edge-tts",
                voice=voice,
                language=language,
                synthesis_time=synthesis_time,
                playback_time=playback_time,
                audio_size=audio_size
            )

            logger.info(
                "Online TTS completed | Voice: %s | "
                "Synthesis: %.3fs | Playback: %.3fs",
                voice,
                synthesis_time,
                playback_time
            )

            return result