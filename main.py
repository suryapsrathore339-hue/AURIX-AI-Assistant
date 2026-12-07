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


console = Console()


def confirm_action(command: Command) -> bool:

    console.print(
        "Sensitive operation requested.",
        style="bold yellow"
    )

    console.print(
        command.description,
        markup=False
    )

    answer = console.input(
        "Type YES to approve this operation: "
    )

    return answer.strip() == "YES"


def main():

    setup_logging()

    security = SecurityManager(
        allowed_actions=set(),
        confirmation_callback=confirm_action
    )

    assistant = Aurix(security=security)

    voice = VoiceController()

    console.print(
        Panel(
            Text(
                f"{config.assistant_name}\n"
                f"Version: {config.version}\n"
                "Text and Voice Interface\n"
                "Security: Enabled\n\n"
                "Type /voice to speak\n"
                "Type help to view commands\n"
                "Type exit to quit"
            ),
            title="AURIX",
            border_style="cyan"
        )
    )

    console.print(
        Text(
            assistant.personality.greet(),
            style="cyan"
        )
    )

    while True:

        try:

            user_input = console.input(
                "[bold green]You > [/bold green]"
            )

            if len(user_input) <= 500:

                user_input = user_input.strip()

                if not user_input:
                    continue

                if user_input.lower() in {
                    "exit", "quit", "bye"
                }:

                    console.print(
                        Text(
                            assistant.personality.goodbye(),
                            style="cyan"
                        )
                    )

                    break

            if user_input.lower() == "/voice":

                console.print(
                    "Listening for 5 seconds...",
                    style="yellow"
                )

                try:

                    result = voice.listen()

                    if result.is_silent:

                        console.print(
                            "No significant audio detected.",
                            style="yellow"
                        )

                        continue

                    if not result.has_text:

                        console.print(
                            "Unable to recognize speech.",
                            style="yellow"
                        )

                        continue

                    console.print(
                        Text(
                            f"Recognized: {result.text}",
                            style="magenta"
                        )
                    )

                    console.print(
                        Text(
                            f"Language: {result.language} | "
                            f"RTF: {result.real_time_factor:.3f}",
                            style="dim"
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
                            f"Voice error: {error}",
                            style="red"
                        )
                    )

                    continue

            response = assistant.process_command(
                user_input
            )

            console.print(
                Text(
                    f"AURIX > {response}",
                    style="cyan"
                )
            )

        except (KeyboardInterrupt, EOFError):

            console.print(
                "\nAURIX going offline.",
                style="cyan"
            )

            break


if __name__ == "__main__":
    main()