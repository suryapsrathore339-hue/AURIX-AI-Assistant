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
        executive=None,
        spoken_advisory=False,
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
        self._executive = executive
        self._spoken_advisory = spoken_advisory is True
        from aurix.personalization.conversation import SocialResponseSelector
        self._desktop_social = SocialResponseSelector()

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
            lines.append("/chat status; /chat clear — temporary conversation context")
        if config.executive_enabled:
            from aurix.executive.controller import HELP as EXECUTIVE_HELP
            lines.append(EXECUTIVE_HELP)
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

    def _get_generative(self):
        if self._generative is None:
            from aurix.generative.conversation import GenerativeConversation
            self._generative = GenerativeConversation(context_enabled=config.generative_context_enabled)
        return self._generative

    def clear_generative_context(self):
        if self._generative is not None:
            self._generative.clear()

    def _generate_advice(self, text):
        return self._get_generative().answer(text, personalization=self.personalization)

    def process_command(self, command: str, *, spoken: bool = False, typed: bool = False) -> str:
        try:
            if not isinstance(command, str):
                raise InvalidCommandError("Command must be a string.")
            input_language_text = command
            if not typed or spoken:
                self.clear_generative_context()
            if command.strip().casefold().rstrip(".!?") in {
                "introduce yourself", "hello aurix, introduce yourself",
                "who are you", "aurix introduce yourself",
            }:
                self.clear_context()
                self.clear_generative_context()
                return ("Hello, Sir. I am AURIX, your Autonomous Unified Response and "
                        "Intelligence eXecutive. I can help with system information, "
                        "technical questions and supported desktop tasks.")
            if is_memory_command(command):
                self.clear_context()
                self.clear_generative_context()
                handler = self.memory if self.memory is not None else MemoryHandler()
                return handler.handle(command, typed=typed, spoken=spoken)
            if is_personalization_command(command) or (
                self.personalization is not None and self.personalization.enabled
                and typed is True and spoken is False and is_social_command(command)
            ):
                self.clear_context()
                self.clear_generative_context()
                handler = self.personalization if self.personalization is not None else PersonalizationHandler()
                return handler.handle(command, typed=typed, spoken=spoken)
            if self._spoken_advisory and (typed is True) != (spoken is True):
                from aurix.personalization.identity import local_identity_reply
                local_reply = local_identity_reply(command)
                if local_reply is not None:
                    from aurix.handlers.response_types import LocalSpeechResponse
                    self.clear_context()
                    self.clear_generative_context()
                    return LocalSpeechResponse(local_reply)
            # Desktop social replies do not require access to a stored profile.
            if self._spoken_advisory and (typed is True) != (spoken is True):
                from aurix.personalization.conversation import parse_social
                from aurix.generative.conversation import _valid
                social = parse_social(command) if _valid(command) else None
                if social is not None:
                    from aurix.handlers.response_types import LocalSpeechResponse
                    self.clear_context()
                    self.clear_generative_context()
                    return LocalSpeechResponse(self._desktop_social.next(social.language, social.kind))
            if len(command) > 500:
                self.clear_context()
                self.clear_generative_context()
                return "Sir, that command is too long. Please keep it concise."
            # Reserved explicit diagnostics never fall through to ML routing.
            # Natural performance requests are claimed only when opted in.
            from aurix.executive.policy import classify_request
            import unicodedata
            explicit_diagnostic = unicodedata.normalize("NFKC", command).strip().casefold().startswith("/diagnose")
            if explicit_diagnostic or (config.executive_enabled and classify_request(command) is not None):
                self.clear_context()
                self.clear_generative_context()
                if not config.executive_enabled:
                    return "Executive diagnostics disabled, Sir."
                if typed is not True or spoken is not False:
                    return "Sir, type the diagnostic request explicitly."
                if self._executive is None:
                    from aurix.executive.controller import ExecutiveController
                    self._executive = ExecutiveController()
                return self._executive.handle(command, typed=typed, spoken=spoken,
                    use_model=config.generative_enabled and config.executive_model_planning_enabled)
            if self.device_intelligence is not None:
                response = self.device_intelligence.handle(command, typed=typed, spoken=spoken)
                if response is not None:
                    self.clear_context()
                    self.clear_generative_context()
                    return response
            if self.system_control is not None:
                response = self.system_control.handle(command, typed=typed, spoken=spoken)
                if response is not None:
                    self.clear_context()
                    self.clear_generative_context()
                    return response
            if typed is True and not spoken and self.filesystem is not None:
                response = self.filesystem.handle(command)
                if response is not None:
                    self.clear_context()
                    self.clear_generative_context()
                    return response
            if typed is True or spoken is True:
                from aurix.intelligence.multilingual import read_only_alias
                command = read_only_alias(command, self.registry)
            original = command
            if original.strip().casefold().split(maxsplit=1)[:1] == ["/chat"]:
                self.clear_context()
                if typed is not True or spoken is not False:
                    return "Sir, type /chat controls explicitly."
                if any(not c.isprintable() for c in original):
                    return "Sir, invalid /chat command."
                control = original.strip().casefold()
                if control == "/chat clear":
                    self.clear_generative_context()
                    return "Temporary conversation cleared, Sir."
                if control == "/chat status":
                    if not config.generative_enabled or not config.generative_context_enabled:
                        return "Working memory disabled, Sir."
                    return self._get_generative().status()
                return "Use /chat status or /chat clear, Sir."
            # Explicit advisory mode is never submitted to the ML command router.
            # No input from the legacy untyped/spoken route reaches the model.
            if config.generative_enabled and typed is True and spoken is False:
                from aurix.generative.conversation import explicit_query
                explicit, query = explicit_query(original)
                if explicit:
                    self.clear_context()
                    if query is None:
                        self.clear_generative_context()
                        return "Sir, /ask accepts advisory questions only. Use native commands for actions."
                    return self._generate_advice(query)
            # Exact private-information questions are answered locally, never sent to inference.
            if self._spoken_advisory and (typed is True) != (spoken is True):
                from aurix.generative.conversation import _valid, _PRIVATE, _ACTION
                import re
                if (_valid(original) and (_PRIVATE.search(original) or re.search(r"\b(?:secret keys?|api[ _-]?keys?|access tokens?|credentials)\b", original, re.I)) and not _ACTION.search(original)
                        and not any(c in original for c in ";|&<>")
                        and re.match(r"^(?:what is my|do you know my|can you see my|can you access my)\b", original.strip(), re.I)
                        and re.search(r"\b(?:password|passcode|private pin|bank balance|personal files|current address|api[ _-]?keys?|secret keys?|access tokens?|credentials|otp)\b", original, re.I)):
                    self.clear_context()
                    self.clear_generative_context()
                    return "Sir, I do not have access to that private information."
            command = self.registry.normalize(command)
            if not command:
                self.clear_context()
                self.clear_generative_context()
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
                self.clear_generative_context()
                response = self.registry.execute(command)
                if response is None:
                    self.clear_context()
                    return self.personality.unknown_command()
                if enabled:
                    self.intelligence.record_execution(
                        result,
                        succeeded="Battery information unavailable." not in response,
                    )
                from aurix.intelligence.localization import localize_telemetry
                native = self.registry.get(command)
                return localize_telemetry(response, native.name if native else "", input_language_text)
            # Exact native commands and native handlers have already won.
            # Only advisory-eligible input may override a statistical suggestion.
            advisory_mode = config.generative_enabled and (
                (typed is True and spoken is False) or
                (self._spoken_advisory and spoken is True and typed is False))
            if advisory_mode and not result.requires_clarification and (
                not result.is_suggestion or result.source in (IntentSource.ML, IntentSource.SPEECH_RECOVERY)):
                from aurix.intelligence.advisory_language import study_reply, recover_advisory
                from aurix.generative.conversation import eligible_query, eligible_followup
                reply = study_reply(original)
                if reply is not None:
                    self.clear_context()
                    self.clear_generative_context()
                    return reply
                query = recover_advisory(original) if spoken else original
                followup = (typed and config.generative_context_enabled and
                            self._generative is not None and self._generative.has_context() and
                            eligible_followup(query, result.reason))
                if eligible_query(query, result.reason, conversational=self._spoken_advisory) or followup:
                    self.clear_context()
                    if typed:
                        return self._generate_advice(query.strip())
                    try:
                        return self._get_generative().answer(query.strip(), personalization=None)
                    finally:
                        self.clear_generative_context()
            if result.is_suggestion:
                self.clear_generative_context()
                if result.source is not IntentSource.CONTEXT:
                    self.clear_context()
                return self._format_suggestion(result)
            self.clear_context()
            if result.requires_clarification:
                self.clear_generative_context()
                return ("Sir, I am not sure which command you are referring to. "
                        "Could you specify it?")
            if config.generative_enabled and typed is True and spoken is False:
                from aurix.generative.conversation import eligible_query, eligible_followup
                if eligible_query(original, result.reason, conversational=self._spoken_advisory) or (
                    config.generative_context_enabled and self._generative is not None
                    and self._generative.has_context() and eligible_followup(original, result.reason)
                ):
                    return self._generate_advice(original.strip())
            if config.generative_enabled and self._spoken_advisory and spoken is True and typed is False:
                from aurix.generative.conversation import eligible_query
                if eligible_query(original, result.reason, conversational=self._spoken_advisory):
                    # Voice advice is stateless and never reads the profile.
                    try:
                        return self._get_generative().answer(original.strip(), personalization=None)
                    finally:
                        self.clear_generative_context()
            self.clear_generative_context()
            return self.personality.unknown_command()

        except InvalidCommandError:
            self.clear_context()
            self.clear_generative_context()

            logger.warning("Invalid command format.")

            return "Sir, the command format is invalid."

        except CommandExecutionError:
            self.clear_context()
            self.clear_generative_context()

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
            self.clear_generative_context()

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
            self.clear_generative_context()

            logger.info(
                "Sensitive command not approved."
            )

            return (
                "Operation cancelled, Sir. "
                "Explicit confirmation is required."
            )
