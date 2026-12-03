from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from aurix.config import config
from aurix.core.assistant import Aurix


def main():

    console = Console()
    assistant = Aurix()

    console.clear()

    banner = (
        "[bold cyan]A U R I X[/bold cyan]\n\n"
        "Autonomous Unified Response and "
        "Intelligence eXecutive\n\n"
        f"Version: {config.version}\n"
        "Architecture: Hybrid\n"
        "Status: Operational"
    )

    console.print(
        Panel(
            banner,
            border_style="cyan",
            title="INITIALISING SYSTEM",
            subtitle="AURIX Intelligence Engine"
        )
    )

    console.print(
        assistant.personality.greet(),
        style="bold cyan"
    )

    while True:

        try:
            command = console.input(
                "\n[bold green]You:[/bold green] "
            ).strip()

            if not command:
                continue

            if command.lower() in {
                "exit", "quit", "bye"
            }:
                console.print(
                    assistant.personality.goodbye(),
                    style="cyan"
                )
                break

            response = assistant.process_command(command)

            output = Text()
            output.append("AURIX: ", style="bold cyan")
            output.append(response)

            console.print(output)

        except (KeyboardInterrupt, EOFError):

            console.print(
                "\nAURIX shutting down.",
                style="yellow"
            )
            break


if __name__ == "__main__":
    main()