
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

import aurix.core.assistant as assistant_module

from aurix.core.assistant import Aurix
from aurix.core.command import (
    Command,
    CommandCategory,
    PermissionLevel,
)
from aurix.intelligence.suggestions import (
    INTENT_COMMAND_MAP,
    suggest_command,
)


def prediction(intent="system.battery", accepted=True):
    return SimpleNamespace(
        intent=intent,
        accepted=accepted,
    )


@pytest.fixture
def enabled_config(monkeypatch):
    monkeypatch.setattr(
        assistant_module,
        "config",
        replace(
            assistant_module.config,
            ml_intent_enabled=True,
            speech_recovery_enabled=False,
        ),
    )


@pytest.fixture
def classifier():
    model = Mock()
    model.predict.return_value = prediction()
    return model


def test_ml_disabled(monkeypatch, classifier):
    monkeypatch.setattr(
        assistant_module,
        "config",
        replace(
            assistant_module.config,
            ml_intent_enabled=False,
            speech_recovery_enabled=False,
        ),
    )

    assistant = Aurix(intent_classifier=classifier)
    assistant.process_command("How much battery remains")

    classifier.predict.assert_not_called()


def test_deterministic_priority(
    enabled_config, classifier
):
    assistant = Aurix(intent_classifier=classifier)

    response = assistant.process_command("version")

    assert response.startswith("AURIX version")
    classifier.predict.assert_not_called()


def test_lazy_initialization(enabled_config):
    assistant = Aurix()

    assert assistant._intent_classifier is None

    assistant.process_command("version")

    assert assistant._intent_classifier is None


def test_ml_suggestion(enabled_config, classifier):
    assistant = Aurix(intent_classifier=classifier)

    response = assistant.process_command(
        "How much battery remains"
    )

    assert "Did you mean 'battery'?" in response
    classifier.predict.assert_called_once()


def test_ml_never_executes_handler(
    enabled_config, classifier, monkeypatch
):
    assistant = Aurix(intent_classifier=classifier)

    handler = Mock(return_value="Battery result")

    monkeypatch.setattr(
        assistant.monitor,
        "get_battery",
        handler,
    )

    response = assistant.process_command(
        "How much battery remains"
    )

    assert "Did you mean 'battery'?" in response
    handler.assert_not_called()

    # Separate explicit canonical request.
    assistant.process_command("battery")

    handler.assert_called_once()


def test_rejected_prediction(
    enabled_config, classifier
):
    classifier.predict.return_value = prediction(
        accepted=False
    )

    assistant = Aurix(intent_classifier=classifier)

    response = assistant.process_command(
        "Unsupported request"
    )

    assert "Did you mean" not in response


@pytest.mark.parametrize(
    "intent",
    [
        "unknown",
        "system.delete",
        "automation.shutdown",
        "os.system",
        "delete all files",
        "",
    ],
)
def test_unmapped_intent(intent):
    assistant = Aurix()

    assert suggest_command(
        prediction(intent),
        assistant.registry,
    ) is None


def test_missing_registered_command():
    assistant = Aurix()

    assistant.registry.unregister("battery")

    assert suggest_command(
        prediction(),
        assistant.registry,
    ) is None


@pytest.mark.parametrize(
    "permission",
    [
        PermissionLevel.STANDARD,
        PermissionLevel.SENSITIVE,
        PermissionLevel.RESTRICTED,
    ],
)
def test_non_read_only_suggestion_blocked(permission):
    assistant = Aurix()

    assistant.registry.unregister("battery")

    handler = Mock(return_value="Executed")

    assistant.registry.register(
        Command(
            name="battery",
            handler=handler,
            category=CommandCategory.SYSTEM,
            description="Permission test",
            permission=permission,
        )
    )

    assert suggest_command(
        prediction(),
        assistant.registry,
    ) is None

    handler.assert_not_called()


def test_classifier_failure(
    enabled_config, classifier
):
    classifier.predict.side_effect = RuntimeError(
        "Model unavailable"
    )

    assistant = Aurix(intent_classifier=classifier)

    response = assistant.process_command(
        "Check something"
    )

    assert isinstance(response, str)
    assert "Did you mean" not in response


def test_malformed_prediction(
    enabled_config, classifier
):
    classifier.predict.return_value = None

    assistant = Aurix(intent_classifier=classifier)

    response = assistant.process_command(
        "Check something"
    )

    assert isinstance(response, str)
    assert "Did you mean" not in response


def test_speech_recovery_priority(
    enabled_config, classifier, monkeypatch
):
    monkeypatch.setattr(
        assistant_module,
        "config",
        replace(
            assistant_module.config,
            speech_recovery_enabled=True,
        ),
    )

    monkeypatch.setattr(
        "aurix.speech.recovery.recover_command",
        Mock(return_value="battery"),
    )

    assistant = Aurix(intent_classifier=classifier)

    response = assistant.process_command(
        "battree status",
        spoken=True,
    )

    assert "Did you mean battery" in response
    classifier.predict.assert_not_called()


@pytest.mark.parametrize(
    "intent,command_name",
    list(INTENT_COMMAND_MAP.items()),
)
def test_all_intent_mappings(intent, command_name):
    assistant = Aurix()

    assert suggest_command(
        prediction(intent),
        assistant.registry,
    ) == command_name

    command = assistant.registry.get(command_name)

    assert command is not None
    assert command.permission == PermissionLevel.READ_ONLY
