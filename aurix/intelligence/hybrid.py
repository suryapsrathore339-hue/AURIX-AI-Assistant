"""Unified suggestion-only intelligence routing for AURIX."""
from __future__ import annotations
from collections.abc import Callable
from types import MappingProxyType
from aurix.core.command import PermissionLevel
from aurix.core.logger import get_logger
from aurix.intelligence.context import ContextManager, FOLLOW_UP_PHRASES
from aurix.intelligence.entities import EntityExtractor
from aurix.intelligence.structured_intent import StructuredIntent, IntentSource, IntentDisposition
from aurix.intelligence.suggestions import INTENT_COMMAND_MAP, suggest_command

logger = get_logger("intelligence.hybrid")
COMMAND_INTENT_MAP = MappingProxyType({v: k for k, v in INTENT_COMMAND_MAP.items()})

class HybridIntelligenceRouter:
    def __init__(self, registry, context: ContextManager | None = None,
                 extractor: EntityExtractor | None = None,
                 predictor: Callable | None = None,
                 speech_recoverer: Callable | None = None):
        self.registry = registry
        self.context = context if context is not None else ContextManager()
        self.extractor = extractor if extractor is not None else EntityExtractor()
        self._predictor = predictor
        self._speech_recoverer = speech_recoverer

    def _is_safe_suggestion(self, name):
        if not isinstance(name, str) or name not in COMMAND_INTENT_MAP:
            return False
        command = self.registry.get(name)
        return (command is not None and command.name == name
                and command.permission is PermissionLevel.READ_ONLY)

    def _reject(self, text, reason, entities=()):
        return StructuredIntent(text=text, intent="unknown", source=IntentSource.UNKNOWN,
                                disposition=IntentDisposition.REJECTED, entities=entities, reason=reason)

    def _suggest(self, text, command, source, entities, reason, **metadata):
        return StructuredIntent(text=text, intent=COMMAND_INTENT_MAP[command], source=source,
                                disposition=IntentDisposition.SUGGESTION, command=command,
                                entities=entities, reason=reason, **metadata)

    def route(self, text, *, spoken=False, speech_recovery_enabled=False,
              context_enabled=False, ml_enabled=False):
        if not isinstance(text, str):
            return self._reject("", "invalid_input")
        if len(text) > 500:
            return self._reject("", "input_too_long")
        normalized = self.registry.normalize(text)
        if not normalized:
            return self._reject(text, "empty_input")
        entities = self.extractor.extract(text)
        registered = self.registry.get(normalized)
        if registered is not None:
            return StructuredIntent(text=text, intent=COMMAND_INTENT_MAP.get(
                registered.name, registered.intent or f"command.{registered.name}"),
                source=IntentSource.DETERMINISTIC, disposition=IntentDisposition.MATCHED,
                command=registered.name, entities=entities, reason="registered_command")
        if speech_recovery_enabled or context_enabled or ml_enabled:
            from aurix.intelligence.guard import inspect_context
            guard = inspect_context(text)
            if not guard.allowed:
                return self._reject(text, guard.reason, entities)
        is_follow_up = context_enabled and self.context.normalize_follow_up(text) in FOLLOW_UP_PHRASES
        if is_follow_up:
            resolution = self.context.resolve(self._reject(text, "context_candidate", entities))
            if resolution.resolved and self._is_safe_suggestion(resolution.command):
                return self._suggest(text, resolution.command, IntentSource.CONTEXT,
                                     entities, resolution.reason, context_used=True)
            return StructuredIntent(text=text, intent="unknown", source=IntentSource.CONTEXT,
                                    disposition=IntentDisposition.CLARIFICATION, entities=entities,
                                    reason=resolution.reason if not resolution.resolved else "context_command_unavailable")
        if spoken and speech_recovery_enabled:
            try:
                recoverer = self._speech_recoverer
                if recoverer is None:
                    from aurix.speech.recovery import recover_command
                    recoverer = recover_command
                suggestion = recoverer(normalized)
                if self._is_safe_suggestion(suggestion):
                    return self._suggest(text, suggestion, IntentSource.SPEECH_RECOVERY, entities, "speech_recovery")
            except Exception:
                logger.warning("Speech recovery unavailable.", exc_info=True)
        if ml_enabled and self._predictor is not None:
            try:
                prediction = self._predictor(normalized)
                if prediction.accepted is True:
                    suggestion = suggest_command(prediction, self.registry)
                    if self._is_safe_suggestion(suggestion):
                        return self._suggest(text, suggestion, IntentSource.ML, entities, "ml_prediction",
                            scope_probability=getattr(prediction, "scope_probability", None),
                            decision_score=getattr(prediction, "decision_score", None),
                            margin=getattr(prediction, "margin", None))
            except Exception:
                logger.warning("ML routing unavailable.", exc_info=True)
        return self._reject(text, "unrecognized_request", entities)

    def record_execution(self, result, *, succeeded):
        if (not isinstance(result, StructuredIntent) or not result.is_matched
                or not self._is_safe_suggestion(result.command)):
            self.context.clear()
            return False
        return self.context.record(result, execution_succeeded=succeeded)

    def clear_context(self):
        self.context.clear()
