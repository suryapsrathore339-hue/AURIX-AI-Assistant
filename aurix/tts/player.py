from pathlib import Path
from time import perf_counter

from aurix.core.exceptions import AudioPlaybackError
from aurix.core.logger import get_logger


logger = get_logger("tts.player")


class AudioPlayer:

    def play(self, path: Path) -> float:

        path = Path(path)

        if not path.is_file():
            raise AudioPlaybackError(
                "Audio file does not exist."
            )

        try:

            import pygame

            start = perf_counter()

            pygame.mixer.init()

            try:

                pygame.mixer.music.load(str(path))

                pygame.mixer.music.play()

                clock = pygame.time.Clock()

                while pygame.mixer.music.get_busy():

                    clock.tick(20)

            finally:

                try:
                    pygame.mixer.music.stop()
                    pygame.mixer.music.unload()

                finally:
                    pygame.mixer.quit()

            elapsed = perf_counter() - start

            logger.info(
                "Audio playback completed."
            )

            return elapsed

        except Exception as error:

            logger.error(
                "Audio playback failed: %s",
                type(error).__name__
            )

            raise AudioPlaybackError(
                "Unable to play generated speech."
            ) from error