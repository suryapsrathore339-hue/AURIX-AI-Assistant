from aurix.core.command import Command, CommandCategory

from aurix.core.exceptions import (
    CommandExecutionError,
    InvalidCommandError,
    PermissionDeniedError,
    ConfirmationRequiredError
)

from aurix.core.security import (
    SecurityManager,
    SecurityDecision
)

from aurix.core.logger import get_logger


logger = get_logger("router")


class CommandRegistry:

    def __init__(
        self,
        security: SecurityManager | None = None
    ):

        self._commands: dict[str, Command] = {}

        self._aliases: dict[str, str] = {}

        self._security = (
            security if security is not None
            else SecurityManager()
        )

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

            raise ValueError(
                "Command names cannot be empty."
            )

        if not callable(command.handler):

            raise TypeError(
                "Handler must be callable."
            )

        if len(names) != len(set(names)):

            raise ValueError(
                "Duplicate command aliases."
            )

        for key in names:

            if key in self._commands or key in self._aliases:

                raise ValueError(
                    f"'{key}' is already registered."
                )

        self._commands[name] = command

        for alias in aliases:

            self._aliases[alias] = name

        logger.debug(
            "Command registered: %s",
            name
        )

    def get(self, name: str) -> Command | None:

        name = self.normalize(name)

        canonical = self._aliases.get(name, name)

        return self._commands.get(canonical)

    def execute(self, name: str) -> str | None:

        command = self.get(name)

        if command is None:

            logger.debug(
                "Unrecognised command received."
            )

            return None

        # Evaluate command permissions

        decision = self._security.evaluate(command)

        # Block restricted or non-allowlisted commands

        if decision == SecurityDecision.DENY:

            raise PermissionDeniedError(
                "Command execution is restricted."
            )

        # Request approval for sensitive commands

        if decision == SecurityDecision.CONFIRM:

            if not self._security.confirm(command):

                raise ConfirmationRequiredError(
                    "Command was not explicitly approved."
                )

        elif decision != SecurityDecision.ALLOW:

            raise PermissionDeniedError(
                "Unknown security decision."
            )

        # Execute the authorised command

        try:

            logger.info(
                "Executing command: %s",
                command.name
            )

            response = command.handler()

            if not isinstance(response, str):

                raise TypeError(
                    "Command handler must return a string."
                )

            logger.info(
                "Command completed: %s",
                command.name
            )

            return response

        except Exception as error:

            logger.error(
                "Command failed: %s | Error type: %s",
                command.name,
                type(error).__name__
            )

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
                self.normalize(alias),
                None
            )

        del self._commands[canonical]

        logger.debug(
            "Command unregistered: %s",
            canonical
        )

        return True