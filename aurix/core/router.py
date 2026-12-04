from aurix.core.command import Command, CommandCategory
from aurix.core.exceptions import (
    CommandExecutionError,
    InvalidCommandError
)

class CommandRegistry:

    def __init__(self):
        self._commands: dict[str, Command] = {}
        self._aliases: dict[str, str] = {}

    @staticmethod
    def normalize(name: str) -> str:

        if not isinstance(name, str):
            raise InvalidCommandError(
                "Command must be a string."
            )

        return " ".join(name.lower().split())
    def register(self, command: Command) -> None:

        name = self.normalize(command.name)

        aliases = [
            self.normalize(alias)
            for alias in command.aliases
        ]

        names = [name] + aliases

        if not all(names):
            raise ValueError("Command names cannot be empty.")

        if not callable(command.handler):
            raise TypeError("Handler must be callable.")

        if len(names) != len(set(names)):
            raise ValueError("Duplicate command aliases.")

        for key in names:
            if key in self._commands or key in self._aliases:
                raise ValueError(
                    f"'{key}' is already registered."
                )

        self._commands[name] = command

        for alias in aliases:
            self._aliases[alias] = name

    def get(self, name: str) -> Command | None:

        name = self.normalize(name)

        canonical = self._aliases.get(name, name)

        return self._commands.get(canonical)
    def execute(self, name: str) -> str | None:

        command = self.get(name)

        if command is None:
            return None

        try:
            response = command.handler()

            if not isinstance(response, str):
                raise TypeError(
                    "Command handler must return a string."
                )

            return response

        except Exception as error:

            raise CommandExecutionError(
                f"Command '{command.name}' failed."
            ) from error

    def exists(self, name: str) -> bool:
        return self.get(name) is not None

    def count(self) -> int:
        return len(self._commands)

    def list_commands(self) -> list[str]:
        return sorted(self._commands)

    def get_by_category(
        self,
        category: CommandCategory
    ) -> list[Command]:

        return [
            command
            for command in self._commands.values()
            if command.category == category
        ]

    def unregister(self, name: str) -> bool:

        name = self.normalize(name)
        canonical = self._aliases.get(name, name)

        command = self._commands.get(canonical)

        if command is None:
            return False

        for alias in command.aliases:
            self._aliases.pop(
                self.normalize(alias), None
            )

        del self._commands[canonical]

        return True