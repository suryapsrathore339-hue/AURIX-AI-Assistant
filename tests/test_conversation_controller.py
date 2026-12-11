
from unittest.mock import Mock, MagicMock
from types import SimpleNamespace

import pytest

from aurix.conversation.controller import (
    ConversationController
)

from aurix.conversation.states import (
    ConversationState
)


def make_result(text="", silent=False):

    return SimpleNamespace(
        text=text,
        is_silent=silent,
        has_text=bool(text.strip()),
        language="en",
        real_time_factor=0.2
    )


@pytest.fixture
def controller():

    assistant = Mock()

    assistant.process_command.return_value = (
        "Battery level: 80%"
    )

    voice = Mock()

    voice.normalize_text.side_effect = (
        lambda text: text.lower().strip()
    )

    return ConversationController(
        assistant=assistant,
        voice=voice,
        response=Mock(),
        detector=Mock(),
        stream_factory=MagicMock(),
        clock=Mock(return_value=0.0)
    )


def prepare_conversation(controller):

    controller._active = True

    controller.machine.transition(
        ConversationState.STANDBY
    )


def test_initial_state(controller):

    assert controller.state == ConversationState.IDLE
    assert not controller.is_active


def test_stop(controller):

    controller._active = True
    controller.stop()

    assert not controller.is_active


def test_close(controller):

    controller.close()

    assert controller.state == ConversationState.STOPPED

    controller.detector.close.assert_called_once()


def test_silent_audio(controller):

    prepare_conversation(controller)

    controller.voice.listen.return_value = (
        make_result(silent=True)
    )

    controller.handle_conversation()

    controller.assistant.process_command.assert_not_called()

    assert controller.state == ConversationState.STANDBY


def test_battery_command(controller):

    prepare_conversation(controller)

    controller.voice.listen.side_effect = [
        make_result("battery status"),
        make_result("go to sleep")
    ]

    controller.handle_conversation()

    from aurix.config import config

    expected_kwargs = (
        {"spoken": True}
        if config.speech_recovery_enabled
        else {}
    )

    controller.assistant.process_command.assert_called_once_with(
        "battery status",
        **expected_kwargs
    )

    controller.response.respond.assert_any_call(
        "Battery level: 80%",
        sensitive=True
    )


def test_stop_listening_command(controller):

    prepare_conversation(controller)

    controller.voice.listen.return_value = (
        make_result("stop listening")
    )

    controller.handle_conversation()

    assert not controller.is_active

    controller.assistant.process_command.assert_not_called()


def test_wake_word_detection(controller):

    controller._active = True

    stream = (
        controller._stream_factory
        .return_value
        .__enter__
        .return_value
    )

    stream.read.return_value = Mock()

    controller.detector.predict.return_value = (
        SimpleNamespace(
            detected=True,
            score=0.90
        )
    )

    assert controller.wait_for_wake_word(10)

    controller._stream_factory.return_value.__exit__.assert_called_once()


def test_model_failure_recovery(controller):

    controller.detector.load_model.side_effect = (
        RuntimeError("Model unavailable")
    )

    controller.run()

    assert controller.state == ConversationState.IDLE
    assert not controller.is_active
