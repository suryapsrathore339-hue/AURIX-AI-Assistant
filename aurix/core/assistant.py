from aurix.config import config
from aurix.core.command import Command, CommandCategory
from aurix.core.router import CommandRegistry

from aurix.personality.responses import Personality
from aurix.automation.system import SystemMonitor

from aurix.handlers.personality import register_personality_commands
from aurix.handlers.system import register_system_commands
from aurix.handlers.utility import register_utility_commands
from aurix.handlers.memory import MemoryHandler, is_memory_command
from aurix.handlers.personalization import PersonalizationHandler, is_personalization_command, is_social_command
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

from aurix.intelligence.hybrid import HybridIntelligenceRouter
from aurix.intelligence.structured_intent import IntentSource

logger = get_logger("assistant")

class Aurix:

    
    def __init__(
        self,
        security: SecurityManager | None = None,
        intent_classifier=None,
        desktop_enabled: bool = False,
        filesystem=None,
        system_control=None,
        device_intelligence=None,
        memory=None,
        personalization=None,
        generative=None,
    ):
        self.personality = Personality()
        self.monitor = SystemMonitor()
        self.registry = CommandRegistry(security=security)

        self._intent_classifier = intent_classifier
        self.filesystem = filesystem
        self.system_control = system_control
        self.device_intelligence = device_intelligence
        self.memory = memory
        self.personalization = personalization
        self._generative = generative

        self._register_commands()
        if desktop_enabled:
            from aurix.handlers.desktop import register_desktop_commands
            register_desktop_commands(self.registry)
        self.intelligence = HybridIntelligenceRouter(
            registry=self.registry, predictor=self._predict_intent
        )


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

        if self.filesystem is not None:
            from aurix.handlers.filesystem import HELP
            lines.append(HELP)
        if self.system_control is not None:
            from aurix.handlers.system_control import HELP
            lines.append(HELP)
        if self.device_intelligence is not None:
            from aurix.handlers.device_intelligence import HELP
            lines.append(HELP)
        if self.memory is not None:
            from aurix.handlers.memory import HELP
            lines.append(HELP)
        if self.personalization is not None:
            from aurix.handlers.personalization import HELP
            lines.append(HELP)
        if config.generative_enabled:
            from aurix.generative.conversation import HELP as GENERATIVE_HELP
            lines.append(GENERATIVE_HELP)
        lines.append("\nexit - Close AURIX")

        return "\n".join(lines)
    
    def _predict_intent(self, text):
        if self._intent_classifier is None:
            from aurix.intelligence.two_stage import TwoStageIntentClassifier
            self._intent_classifier = TwoStageIntentClassifier()
        return self._intent_classifier.predict(text)

    def clear_context(self):
        self.intelligence.clear_context()

    def _format_suggestion(self, result):
        suggestion = result.command
        if result.source is IntentSource.SPEECH_RECOVERY:
            return (f"Did you mean {suggestion}, Sir? "
                    f"Please say or type {suggestion}.")
        if result.source is IntentSource.CONTEXT:
            return (f"Sir, were you referring to '{suggestion}'? "
                    f"Please say or type '{suggestion}' to check it again.")
        return (f"Sir, I may have misunderstood your request. "
                f"Did you mean '{suggestion}'? "
                f"Please say or type '{suggestion}' if that is what you intended.")

    def _generate_advice(self, text):
        if self._generative is None:
            from aurix.generative.conversation import GenerativeConversation
            self._generative = GenerativeConversation()
        return self._generative.answer(text, personalization=self.personalization)

    def process_command(self, command: str, *, spoken: bool = False, typed: bool = False) -> str:
        try:
            if not isinstance(command, str):
                raise InvalidCommandError("Command must be a string.")
            if is_memory_command(command):
                self.clear_context()
                handler = self.memory if self.memory is not None else MemoryHandler()
                return handler.handle(command, typed=typed, spoken=spoken)
            if is_personalization_command(command) or (
                self.personalization is not None and self.personalization.enabled
                and typed is True and spoken is False and is_social_command(command)
            ):
                self.clear_context()
                handler = self.personalization if self.personalization is not None else PersonalizationHandler()
                return handler.handle(command, typed=typed, spoken=spoken)
            if len(command) > 500:
                self.clear_context()
                return "Sir, that command is too long. Please keep it concise."
            if self.device_intelligence is not None:
                response = self.device_intelligence.handle(command, typed=typed, spoken=spoken)
                if response is not None:
                    self.clear_context()
                    return response
            if self.system_control is not None:
                response = self.system_control.handle(command, typed=typed, spoken=spoken)
                if response is not None:
                    self.clear_context()
                    return response
            if typed is True and not spoken and self.filesystem is not None:
                response = self.filesystem.handle(command)
                if response is not None:
                    self.clear_context()
                    return response
            original = command
            # Explicit advisory mode is never submitted to the ML command router.
            # No input from the legacy untyped/spoken route reaches the model.
            if config.generative_enabled and typed is True and spoken is False:
                from aurix.generative.conversation import explicit_query
                explicit, query = explicit_query(original)
                if explicit:
                    self.clear_context()
                    if query is None:
                        return "Sir, /ask accepts advisory questions only. Use native commands for actions."
                    return self._generate_advice(query)
            command = self.registry.normalize(command)
            if not command:
                self.clear_context()
                return "Sir, please enter a command."
            enabled = config.conversation_context_enabled
            if not enabled:
                self.clear_context()
            result = self.intelligence.route(
                command, spoken=spoken,
                speech_recovery_enabled=config.speech_recovery_enabled,
                context_enabled=enabled, ml_enabled=config.ml_intent_enabled,
            )
            if result.is_matched:
                response = self.registry.execute(command)
                if response is None:
                    self.clear_context()
                    return self.personality.unknown_command()
                if enabled:
                    self.intelligence.record_execution(
                        result,
                        succeeded="Battery information unavailable." not in response,
                    )
                return response
            if result.is_suggestion:
                if result.source is not IntentSource.CONTEXT:
                    self.clear_context()
                return self._format_suggestion(result)
            self.clear_context()
            if result.requires_clarification:
                return ("Sir, I am not sure which command you are referring to. "
                        "Could you specify it?")
            if config.generative_enabled and typed is True and spoken is False:
                from aurix.generative.conversation import eligible_query
                if eligible_query(original, result.reason):
                    return self._generate_advice(original.strip())
            return self.personality.unknown_command()

        except InvalidCommandError:
            self.clear_context()

            logger.warning("Invalid command format.")

            return "Sir, the command format is invalid."

        except CommandExecutionError:
            self.clear_context()

            logger.warning(
            "Command execution failure handled."
            )

            return (
            "Something went wrong while executing "
            "that command, Sir. "
            "My systems are still operational."
            )

        except PermissionDeniedError:
            self.clear_context()

            logger.warning(
                "Restricted command blocked."
            )

            return (
                "Access denied, Sir. "
                "That operation is restricted "
                "by my security protocols."
           )

        except ConfirmationRequiredError:
            self.clear_context()

            logger.info(
                "Sensitive command not approved."
            )

            return (
                "Operation cancelled, Sir. "
                "Explicit confirmation is required."
            )
