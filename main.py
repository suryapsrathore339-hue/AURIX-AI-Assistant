from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from aurix.config import config

from aurix.core.assistant import Aurix
from aurix.core.command import Command
from aurix.core.logger import setup_logging
from aurix.core.security import SecurityManager

from aurix.core.exceptions import (
    AudioError,
    SpeechRecognitionError
)

from aurix.speech.controller import VoiceController

from aurix.tts.manager import TTSManager
from aurix.tts.controller import ResponseController


console = Console()


def confirm_action(command: Command) -> bool:

    console.print(
        f"\nConfirmation required: {command.description}",
        markup=False
    )

    answer = console.input(
        "Type YES to continue: "
    )

    return answer.strip() == "YES"


def handle_tts_command(
    user_input: str,
    manager: TTSManager,
    response: ResponseController
) -> bool:

    command = user_input.lower().strip()

    if command == "/tts on":

        manager.enable()

        response.respond(
            "Voice output enabled.",
            sensitive=False
        )

        return True

    if command == "/tts off":

        manager.disable()

        response.respond(
            "Voice output disabled.",
            speak=False
        )

        return True

    if command == "/tts online":

        console.print(
            "Online speech synthesis sends "
            "permitted response text to an "
            "external service."
        )

        answer = console.input(
            "Type YES to enable online synthesis: "
        )

        if answer.strip() == "YES":

            manager.set_online_mode(True)

            response.respond(
                "Online voice synthesis enabled.",
                sensitive=False
            )

        else:

            response.respond(
                "Online voice activation cancelled.",
                speak=False
            )

        return True

    if command == "/tts offline":

        manager.set_online_mode(False)

        response.respond(
            "Offline voice mode activated."
        )

        return True

    if command == "/tts status":

        console.print(
            "\nText-to-Speech Configuration",
            style="bold cyan"
        )

        console.print(
            f"Voice enabled: {manager.enabled}"
        )

        console.print(
            f"Online permitted: "
            f"{manager.online_enabled}"
        )

        console.print(
            f"Fallback enabled: "
            f"{manager.fallback_enabled}"
        )

        if manager.last_result is not None:

            result = manager.last_result

            console.print(
                f"Last backend: {result.backend}"
            )

            console.print(
                f"Last voice: {result.voice}"
            )

            console.print(
                f"Last duration: "
                f"{result.total_time:.3f}s"
            )

        else:

            console.print(
                "No recent speech result."
            )

        return True

    if command == "/tts test":

        response.respond(
            "All voice systems are operational, Sir. "
            "At least the important ones.",
            sensitive=False
        )

        return True

    if command.startswith("/tts"):

        console.print(
            "Available TTS commands:\n"
            "/tts on\n"
            "/tts off\n"
            "/tts online\n"
            "/tts offline\n"
            "/tts status\n"
            "/tts test"
        )

        return True

    return False


def main():

    setup_logging()

    security = SecurityManager(
        confirmation_callback=confirm_action
    )

    assistant = Aurix(
        security=security
    )

    voice = VoiceController()

    tts = TTSManager()

    response = ResponseController(
        console=console,
        tts=tts
    )

    console.print(
        Panel.fit(
            f"[bold cyan]{config.assistant_name}[/]\n"
            f"Version: {config.version}\n"
            "Text and Voice Interface\n"
            "Security: Enabled\n\n"
            "/voice       - Speak a command\n"
            "/tts on      - Enable speech\n"
            "/tts off     - Disable speech\n"
            "/tts online  - Neural voice\n"
            "/tts offline - Local voice\n"
            "/tts status  - Voice settings\n"
            "/tts test    - Test voice\n"
            "help         - Available commands\n"
            "exit         - Close AURIX",
            border_style="cyan"
        )
    )

    try:

        response.respond(
            assistant.personality.greet(),
            sensitive=False
        )

        while True:

            raw_input = console.input(
                "\n[bold green]You > [/]"
            )

            if len(raw_input) > 500:

                response.respond(
                    "Input exceeds the maximum length.",
                    speak=False
                )

                continue

            user_input = raw_input.strip()

            if not user_input:

                continue

            if user_input.lower() in {
                "exit", "quit", "bye"
            }:

                response.respond(
                    assistant.personality.goodbye(),
                    sensitive=False
                )

                break

            if handle_tts_command(
                user_input,
                tts,
                response
            ):

                continue

            if user_input.lower() == "/voice":

                console.print(
                    f"Listening for "
                    f"{config.audio_duration:g} seconds...",
                    style="yellow"
                )

                try:

                    result = voice.listen()

                    if (
                        result.is_silent
                        or not result.has_text
                    ):

                        response.respond(
                            "I did not hear anything clearly.",
                            sensitive=False
                        )

                        continue

                    console.print(
                        Text(
                            f"Recognized: {result.text}"
                        )
                    )

                    console.print(
                        Text(
                            f"Language: {result.language} | "
                            f"RTF: {result.real_time_factor:.3f}"
                        )
                    )

                    user_input = voice.normalize_text(
                        result.text
                    )

                    if not user_input:

                        continue

                except (
                    AudioError,
                    SpeechRecognitionError,
                    ValueError
                ) as error:

                    console.print(
                        Text(
                            f"Voice input error: {error}",
                            style="red"
                        )
                    )

                    continue

            answer = assistant.process_command(
                user_input
            )

            response.respond(
                answer,
                sensitive=True
            )

    except (KeyboardInterrupt, EOFError):

        console.print(
            "\nAURIX going offline.",
            style="yellow"
        )

    finally:

        response.close()


if __name__ == "__main__":

    main()