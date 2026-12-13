
"""Integration tests for AURIX conversation context lifecycle."""

from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import Mock, MagicMock

import pytest

import aurix.core.assistant as assistant_module
import aurix.conversation.controller as controller_module

from aurix.core.assistant import Aurix
from aurix.conversation.controller import ConversationController
from aurix.conversation.states import ConversationState


def make_result(text="", silent=False):
    """Create a simulated speech recognition result."""

    return SimpleNamespace(
        text=text,
        is_silent=silent,
        has_text=bool(text.strip()),
        language="en",
        real_time_factor=0.2,
    )


@pytest.fixture
def environment(monkeypatch):
    """Create a real assistant with simulated hardware."""

    monkeypatch.setattr(
        assistant_module,
        "config",
        replace(
            assistant_module.config,
            conversation_context_enabled=True,
            speech_recovery_enabled=False,
            ml_intent_enabled=False,
        ),
    )

    monkeypatch.setattr(
        controller_module,
        "config",
        replace(
            controller_module.config,
            speech_recovery_enabled=False,
            conversation_followup=True,
            conversation_max_turns=5,
            conversation_timeout=30,
        ),
    )

    assistant = Aurix()

    battery = Mock(
        return_value="80% | Discharging"
    )

    monkeypatch.setattr(
        assistant.monitor,
        "get_battery",
        battery,
    )

    voice = Mock()

    voice.normalize_text.side_effect = (
        lambda text: text.lower().strip()
    )

    response = Mock()

    controller = ConversationController(
        assistant=assistant,
        voice=voice,
        response=response,
        detector=Mock(),
        stream_factory=MagicMock(),
        clock=Mock(return_value=0.0),
    )

    controller._active = True

    controller.machine.transition(
        ConversationState.STANDBY
    )

    return SimpleNamespace(
        assistant=assistant,
        controller=controller,
        voice=voice,
        response=response,
        battery=battery,
        context=assistant.intelligence.context,
    )


def seed_context(env):
    """Record context through actual command execution."""

    env.assistant.process_command("battery")

    assert env.context.size == 1

    entry = env.context.latest()

    assert entry is not None
    assert entry.command == "battery"


def assert_context_cleared(env):
    """Verify both stored context and follow-up behavior."""

    assert env.context.size == 0
    assert env.context.latest() is None

    answer = env.assistant.process_command(
        "check it again"
    )

    assert "not sure" in answer.lower()


def spoken_responses(env):
    """Return text passed to the response controller."""

    return [
        call.args[0]
        for call in env.response.respond.call_args_list
        if call.args
    ]


# -------------------------------------------------
# Session entry isolation
# -------------------------------------------------


def test_terminal_context_not_inherited(environment):

    env = environment

    seed_context(env)

    env.voice.listen.side_effect = [
        make_result("check it again"),
        make_result("go to sleep"),
    ]

    env.controller.handle_conversation()

    assert any(
        "not sure" in text.lower()
        for text in spoken_responses(env)
    )

    env.battery.assert_called_once()

    assert_context_cleared(env)


# -------------------------------------------------
# Normal conversation termination
# -------------------------------------------------


@pytest.mark.parametrize(
    "termination",
    [
        "goodbye",
        "go to sleep",
        "standby",
        "thank you",
        "stop listening",
    ],
)
def test_context_cleared_after_termination(
    environment,
    termination,
):

    env = environment

    env.voice.listen.side_effect = [
        make_result("battery status"),
        make_result(termination),
    ]

    env.controller.handle_conversation()

    env.battery.assert_called_once()

    assert_context_cleared(env)

    assert env.controller.state == (
        ConversationState.STANDBY
    )


def test_context_cleared_after_silence(environment):

    env = environment

    env.voice.listen.side_effect = [
        make_result("battery"),
        make_result(silent=True),
    ]

    env.controller.handle_conversation()

    env.battery.assert_called_once()

    assert_context_cleared(env)


def test_context_cleared_after_maximum_turns(
    environment,
    monkeypatch,
):

    env = environment

    monkeypatch.setattr(
        controller_module,
        "config",
        replace(
            controller_module.config,
            conversation_max_turns=1,
        ),
    )

    env.voice.listen.return_value = (
        make_result("battery")
    )

    env.controller.handle_conversation()

    env.voice.listen.assert_called_once()
    env.battery.assert_called_once()

    assert_context_cleared(env)


# -------------------------------------------------
# Exceptional conversation termination
# -------------------------------------------------


def test_context_cleared_after_listening_error(
    environment,
):

    env = environment

    def listen(*args, **kwargs):

        if env.voice.listen.call_count == 1:
            return make_result("battery")

        assert env.context.size == 1

        raise RuntimeError("Simulated microphone error")

    env.voice.listen.side_effect = listen

    with pytest.raises(
        RuntimeError,
        match="Simulated microphone error",
    ):
        env.controller.handle_conversation()

    env.battery.assert_called_once()

    assert_context_cleared(env)


def test_context_cleared_after_response_error(
    environment,
):

    env = environment

    env.voice.listen.return_value = (
        make_result("battery")
    )

    def respond(text, **kwargs):

        if text.startswith("Battery status:"):

            assert env.context.size == 1

            raise RuntimeError(
                "Simulated response error"
            )

    env.response.respond.side_effect = respond

    with pytest.raises(
        RuntimeError,
        match="Simulated response error",
    ):
        env.controller.handle_conversation()

    env.battery.assert_called_once()

    assert_context_cleared(env)


def test_context_cleared_after_processing_error(
    environment,
    monkeypatch,
):

    env = environment

    original = env.assistant.process_command

    def process(command, **kwargs):

        if command == "simulate error":

            assert env.context.size == 1

            raise RuntimeError(
                "Simulated processing error"
            )

        return original(command, **kwargs)

    monkeypatch.setattr(
        env.assistant,
        "process_command",
        process,
    )

    env.voice.listen.side_effect = [
        make_result("battery"),
        make_result("simulate error"),
    ]

    with pytest.raises(
        RuntimeError,
        match="Simulated processing error",
    ):
        env.controller.handle_conversation()

    assert_context_cleared(env)


# -------------------------------------------------
# Independent wake-word sessions
# -------------------------------------------------


def test_independent_sessions(environment):

    env = environment

    env.voice.listen.side_effect = [
        make_result("battery"),
        make_result("check it again"),
        make_result("go to sleep"),
    ]

    env.controller.handle_conversation()

    assert any(
        "referring to 'battery'" in text
        for text in spoken_responses(env)
    )

    assert env.context.size == 0

    env.response.respond.reset_mock()

    env.voice.listen.side_effect = [
        make_result("check it again"),
        make_result("go to sleep"),
    ]

    env.controller.handle_conversation()

    assert any(
        "not sure" in text.lower()
        for text in spoken_responses(env)
    )

    env.battery.assert_called_once()

    assert_context_cleared(env)


# -------------------------------------------------
# Context expiration
# -------------------------------------------------


@pytest.mark.parametrize(
    "elapsed,expected_available",
    [
        (119.999, True),
        (120.0, False),
        (121.0, False),
    ],
)
def test_context_expiration_boundary(
    environment,
    monkeypatch,
    elapsed,
    expected_available,
):

    env = environment

    clock = Mock(return_value=0.0)

    monkeypatch.setattr(
        env.context,
        "_clock",
        clock,
    )

    seed_context(env)

    clock.return_value = elapsed

    answer = env.assistant.process_command(
        "check it again"
    )

    if expected_available:

        assert "referring to 'battery'" in answer

        assert env.context.size == 1

    else:

        assert "not sure" in answer.lower()

        assert env.context.size == 0

    env.battery.assert_called_once()


# -------------------------------------------------
# Unavailable sensor information
# -------------------------------------------------


def test_unavailable_battery_invalidates_context(
    environment,
):

    env = environment

    seed_context(env)

    env.battery.return_value = (
        "Battery information unavailable."
    )

    answer = env.assistant.process_command(
        "battery"
    )

    assert "unavailable" in answer.lower()

    assert env.battery.call_count == 2

    assert_context_cleared(env)


# -------------------------------------------------
# Contextual execution safety
# -------------------------------------------------


def test_context_suggestion_never_executes_handler(
    environment,
):

    env = environment

    seed_context(env)

    for phrase in (
        "check it again",
        "again",
        "show it again",
    ):

        answer = env.assistant.process_command(
            phrase
        )

        assert "referring to 'battery'" in answer

        env.battery.assert_called_once()

    # Only a separate explicit command may execute.

    env.assistant.process_command("battery")

    assert env.battery.call_count == 2
