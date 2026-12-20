from rich.console import Console
from rich.text import Text

from aurix.config import config
from aurix.handlers.memory import MemoryResponse
from aurix.handlers.response_types import LocalSpeechResponse
from aurix.tts.manager import TTSManager
from aurix.tts.models import SpeechResult
from aurix.core.logger import get_logger


logger = get_logger("tts.controller")


class ResponseController:

    def __init__(
        self,
        console: Console,
        tts: TTSManager | None = None
    ):

        self.console = console

        self.tts = (
            tts
            if tts is not None
            else TTSManager()
        )

    def respond(
        self,
        message: str,
        speak: bool = True,
        sensitive: bool = True,
        language: str | None = None
    ) -> SpeechResult | None:

        output = Text()

        output.append(
            f"{config.assistant_name} > ",
            style="bold cyan"
        )

        output.append(message)

        self.console.print(output)

        # Enforce application provenance even if a caller forgets the flags.
        if isinstance(message, MemoryResponse):
            return None
        if isinstance(message, LocalSpeechResponse):
            sensitive = True

        if not speak:

            return None

        try:

            return self.tts.speak(
                text=message,
                language=language,
                sensitive=sensitive
            )

        except Exception as error:

            logger.warning(
                "Voice response failed: %s",
                type(error).__name__
            )

            return None

    def close(self) -> None:

        self.tts.close()
