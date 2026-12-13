from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import Mock
import pytest
import aurix.core.assistant as module
from aurix.core.assistant import Aurix
from aurix.core.command import Command, CommandCategory, PermissionLevel

@pytest.fixture
def assistant(monkeypatch):
    monkeypatch.setattr(module, "config", replace(module.config, conversation_context_enabled=True, ml_intent_enabled=True, speech_recovery_enabled=False))
    model = Mock()
    model.predict.return_value = SimpleNamespace(intent="system.battery", accepted=True)
    a = Aurix(intent_classifier=model)
    monkeypatch.setattr(a.monitor, "get_battery", Mock(return_value="67% | Discharging"))
    return a

@pytest.mark.parametrize("alias", ["battery", "battery status", "charge", "battery level", " BATTERY "])
def test_alias_recording(assistant, alias):
    assistant.process_command(alias)
    assert assistant.intelligence.context.latest().command == "battery"
    assistant.monitor.get_battery.assert_called_once()

@pytest.mark.parametrize("phrase", ["again", "check it again", "check again", "show it again", "dobara check karo", "दोबारा चेक करो"])
def test_followup_never_executes(assistant, phrase):
    assistant.process_command("battery")
    assert "'battery'" in assistant.process_command(phrase)
    assistant.monitor.get_battery.assert_called_once()
    assistant._intent_classifier.predict.assert_not_called()

@pytest.mark.parametrize("text", [None, 42, "", "   ", "x"*501, "delete it", "don't check battery", "buy RAM", "explain CPU", "version", "help", "time", "date", "hello", "who are you"])
def test_invalidation(assistant, text):
    assistant.process_command("battery")
    assistant.process_command(text)
    assert assistant.intelligence.context.size == 0

@pytest.mark.parametrize("permission", [PermissionLevel.STANDARD, PermissionLevel.SENSITIVE, PermissionLevel.RESTRICTED])
def test_permission_suggestion(assistant, permission):
    assistant.registry.unregister("battery")
    handler = Mock(return_value="executed")
    assistant.registry.register(Command(name="battery", handler=handler, category=CommandCategory.SYSTEM, description="test", permission=permission))
    assert "Did you mean" not in assistant.process_command("how much battery remains")
    handler.assert_not_called()

def test_unavailable_battery(assistant):
    assistant.process_command("battery")
    assistant.monitor.get_battery.return_value = "Battery information unavailable."
    assert "unavailable" in assistant.process_command("battery")
    assert assistant.intelligence.context.size == 0

def test_handler_failure(assistant):
    assistant.process_command("battery")
    assistant.monitor.get_battery.side_effect = RuntimeError("sensor failure")
    assistant.process_command("battery")
    assert assistant.intelligence.context.size == 0

def test_ml_never_executes(assistant):
    assistant.process_command("how much battery remains")
    assistant.monitor.get_battery.assert_not_called()
    assert assistant.intelligence.context.size == 0
