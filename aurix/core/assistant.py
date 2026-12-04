from aurix.config import config
from aurix.core.command import Command, CommandCategory
from aurix.core.router import CommandRegistry

from aurix.personality.responses import Personality
from aurix.automation.system import SystemMonitor

from aurix.handlers.personality import register_personality_commands
from aurix.handlers.system import register_system_commands
from aurix.handlers.utility import register_utility_commands
from aurix.core.exceptions import (
    CommandExecutionError,
    InvalidCommandError
)

class Aurix:

    def __init__(self):
        self.personality = Personality()
        self.monitor = SystemMonitor()
        self.registry = CommandRegistry()

        self._register_commands()

    def _register_commands(self):

        register_personality_commands(
            self.registry,
            self.personality
        )

        register_system_commands(
            self.registry,
            self.monitor
        )

        register_utility_commands(self.registry)

        self.registry.register(
            Command(
                name="help",
                handler=self.get_help,
                category=CommandCategory.ASSISTANT,
                description="Display available commands",
                aliases=("commands", "show commands"),
                intent="get_help"
            )
        )

        self.registry.register(
            Command(
                name="version",
                handler=self.get_version,
                category=CommandCategory.ASSISTANT,
                description="Display AURIX version",
                aliases=("aurix version",),
                intent="get_version"
            )
        )

    def get_version(self):
        return f"AURIX version {config.version}"

    def get_help(self):

        lines = ["Available commands:"]

        for category in CommandCategory:

            commands = self.registry.get_by_category(category)

            if not commands:
                continue

            lines.append(f"\n{category.value.upper()}")

            for command in commands:
                lines.append(
                    f"  {command.name} - {command.description}"
                )

        lines.append("\nexit - Close AURIX")

        return "\n".join(lines)

    def process_command(self, command: str) -> str:

        try:
            command = self.registry.normalize(command)

            if not command:
                return "Sir, please enter a command."

            if len(command) > 500:
                return (
                    "Sir, that command is too long. "
                    "Please keep it concise."
                )

            response = self.registry.execute(command)

            if response is None:
                return self.personality.unknown_command()

            return response

        except InvalidCommandError:

            return "Sir, the command format is invalid."

        except CommandExecutionError:

            return (
            "Something went wrong while executing "
            "that command, Sir. "
            "My systems are still operational."
            )