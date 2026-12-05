from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from aurix.config import config
from aurix.core.assistant import Aurix
from aurix.core.logger import setup_logging
from aurix.core.command import Command
from aurix.core.security import SecurityManager


def main():

    # Initialise logging

    logger = setup_logging()

    logger.info("AURIX application started.")

    console = Console()

    # Confirmation callback for sensitive operations

    def confirm_action(command: Command) -> bool:

        console.print(
            f"\nSensitive operation: {command.name}",
            style="bold yellow",
            markup=False
        )

        console.print(
            command.description,
            markup=False
        )

        answer = console.input(
            "Type YES to approve this operation: "
        )

        return answer.strip() == "YES"

    # Initialise security manager

    security = SecurityManager(
        allowed_actions=frozenset(),
        confirmation_callback=confirm_action
    )

    # Initialise assistant

    assistant = Aurix(security=security)

    console.clear()

    # Startup banner

    banner = (
        "[bold cyan]A U R I X[/bold cyan]\n\n"
        "Autonomous Unified Response and "
        "Intelligence eXecutive\n\n"
        f"Version: {config.version}\n"
        "Architecture: Hybrid\n"
        "Security: Enabled\n"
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

    # Main conversation loop

    while True:

        try:

            # Preserve raw input for length validation

            command = console.input(
                "\n[bold green]You:[/bold green] "
            )

            # Ignore valid empty inputs

            if not command.strip() and len(command) <= 500:

                continue

            # Handle exit commands

            if (
                len(command) <= 500
                and command.strip().lower()
                in {"exit", "quit", "bye"}
            ):

                logger.info(
                    "Application shutdown requested."
                )

                console.print(
                    assistant.personality.goodbye(),
                    style="cyan"
                )

                break

            # Process command through assistant

            response = assistant.process_command(command)

            # Display response safely

            output = Text()

            output.append(
                "AURIX: ",
                style="bold cyan"
            )

            output.append(response)

            console.print(output)

        except (KeyboardInterrupt, EOFError):

            logger.info(
                "Application interrupted by user."
            )

            console.print(
                "\nAURIX shutting down.",
                style="yellow"
            )

            break

    logger.info("AURIX application stopped.")


if __name__ == "__main__":

    main()