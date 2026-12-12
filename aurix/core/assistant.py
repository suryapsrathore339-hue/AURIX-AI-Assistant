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
from aurix.core.logger import get_logger
from aurix.core.exceptions import (
    PermissionDeniedError,
    ConfirmationRequiredError
)
from aurix.core.security import SecurityManager

logger = get_logger("assistant")

class Aurix:

    
    def __init__(
        self,
        security: SecurityManager | None = None,
        intent_classifier=None,
    ):
        self.personality = Personality()
        self.monitor = SystemMonitor()
        self.registry = CommandRegistry(security=security)

        self._intent_classifier = intent_classifier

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
    
    def _get_ml_suggestion(self, text: str) -> str | None:

        if not config.ml_intent_enabled:
            return None
  
        try:

            from aurix.intelligence.suggestions import (
                suggest_command,
            )

            if self._intent_classifier is None:

                from aurix.intelligence.two_stage import (
                    TwoStageIntentClassifier,
                )

                self._intent_classifier = (
                    TwoStageIntentClassifier()
                )

            prediction = self._intent_classifier.predict(
                text
            )

            suggestion = suggest_command(
                prediction,
                self.registry,
            )

            if suggestion is not None:

                logger.info(
                    "Experimental ML suggestion: %s",
                    suggestion,
                )

            return suggestion

        except Exception:

            logger.warning(
                "ML suggestion unavailable.",
                exc_info=True,
            )

            return None

    def process_command(self, command: str, *, spoken: bool = False) -> str:

        try:

            if not isinstance(command, str):

                raise InvalidCommandError(
                    "Command must be a string."
              )

            if len(command) > 500:

                logger.warning(
                    "Command rejected: input length exceeded."
                )

                return (
                    "Sir, that command is too long. "
                    "Please keep it concise."
                )

            command = self.registry.normalize(command)

            if not command:

                logger.debug("Empty command received.")

                return "Sir, please enter a command."

            response = self.registry.execute(command)

            
            if response is None:

                # Priority 2: Existing speech recovery.
                if spoken and config.speech_recovery_enabled:

                    from aurix.speech.recovery import recover_command

                    suggestion = recover_command(command)

                    if suggestion is not None:
                        return (
                            f"Did you mean {suggestion}, Sir? "
                            f"Please say or type {suggestion}."
                        )

                # Priority 3: Experimental ML intent suggestions.
                suggestion = self._get_ml_suggestion(command)

                if suggestion is not None:
                    return (
                        f"Sir, I may have misunderstood your request. "
                        f"Did you mean '{suggestion}'? "
                        f"Please say or type '{suggestion}' "
                        f"if that is what you intended."
                    )

                return self.personality.unknown_command()

            return response

        except InvalidCommandError:

            logger.warning("Invalid command format.")

            return "Sir, the command format is invalid."

        except CommandExecutionError:

            logger.warning(
            "Command execution failure handled."
            )

            return (
            "Something went wrong while executing "
            "that command, Sir. "
            "My systems are still operational."
            )

        except PermissionDeniedError:

            logger.warning(
                "Restricted command blocked."
            )

            return (
                "Access denied, Sir. "
                "That operation is restricted "
                "by my security protocols."
           )

        except ConfirmationRequiredError:

            logger.info(
                "Sensitive command not approved."
            )

            return (
                "Operation cancelled, Sir. "
                "Explicit confirmation is required."
            )
