from types import SimpleNamespace
from unittest.mock import Mock
import pytest
from aurix.core.assistant import Aurix
from aurix.intelligence.hybrid import HybridIntelligenceRouter
from aurix.intelligence.suggestions import INTENT_COMMAND_MAP
from aurix.intelligence.structured_intent import IntentSource

@pytest.fixture
def router():
    return HybridIntelligenceRouter(Aurix().registry,
        predictor=Mock(return_value=SimpleNamespace(intent="system.battery", accepted=True)),
        speech_recoverer=Mock(return_value="battery"))

@pytest.mark.parametrize("command", list(INTENT_COMMAND_MAP.values()))
def test_exact_priority(router, command):
    result = router.route(command, spoken=True, speech_recovery_enabled=True, context_enabled=True, ml_enabled=True)
    assert result.is_matched and result.command == command
    router._predictor.assert_not_called()
    router._speech_recoverer.assert_not_called()

@pytest.mark.parametrize("text", [None, 42, [], {}, "", "   ", "x"*501])
def test_invalid(router, text):
    assert router.route(text, ml_enabled=True).is_rejected
    router._predictor.assert_not_called()

@pytest.mark.parametrize("text", ["delete it", "don't check battery", "buy RAM", "explain CPU"])
def test_guard(router, text):
    assert router.route(text, spoken=True, speech_recovery_enabled=True, context_enabled=True, ml_enabled=True).is_rejected
    router._predictor.assert_not_called()
    router._speech_recoverer.assert_not_called()

@pytest.mark.parametrize("value", [None, False, 1, "true", [], {}])
def test_invalid_acceptance(router, value):
    router._predictor.return_value.accepted = value
    assert router.route("how much battery remains", ml_enabled=True).is_rejected

@pytest.mark.parametrize("value", [None, [], {}, "shutdown", "battery status", 1])
def test_invalid_recovery(router, value):
    router._speech_recoverer.return_value = value
    assert router.route("bat tree", spoken=True, speech_recovery_enabled=True).is_rejected

@pytest.mark.parametrize("intent", ["unknown", "system.delete", "", None, [], {}])
def test_invalid_intent(router, intent):
    router._predictor.return_value.intent = intent
    assert router.route("how much battery remains", ml_enabled=True).is_rejected

@pytest.mark.parametrize("field,value", [("scope_probability", 2), ("scope_probability", -1), ("margin", -1), ("decision_score", float("nan")), ("margin", float("inf")), ("decision_score", True)])
def test_invalid_metadata(router, field, value):
    setattr(router._predictor.return_value, field, value)
    assert router.route("how much battery remains", ml_enabled=True).is_rejected

@pytest.mark.parametrize("phrase", ["again", "check it again", "dobara check karo", "दोबारा चेक करो"])
@pytest.mark.parametrize("recorded", [True, False])
def test_context_priority(router, phrase, recorded):
    if recorded:
        assert router.record_execution(router.route("battery"), succeeded=True)
    result = router.route(phrase, spoken=True, context_enabled=True, speech_recovery_enabled=True, ml_enabled=True)
    assert result.source is IntentSource.CONTEXT
    assert result.is_suggestion if recorded else result.requires_clarification
    router._predictor.assert_not_called()
    router._speech_recoverer.assert_not_called()
