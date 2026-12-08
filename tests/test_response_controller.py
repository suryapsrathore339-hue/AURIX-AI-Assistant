from unittest.mock import Mock

from aurix.tts.controller import ResponseController

from aurix.core.exceptions import (
    SpeechSynthesisError
)


def test_print_response():

    console = Mock()

    tts = Mock()

    controller = ResponseController(
        console=console,
        tts=tts
    )

    controller.respond("Hello Sir")

    console.print.assert_called_once()

    output = console.print.call_args.args[0]

    assert "Hello Sir" in output.plain


def test_speak_response():

    console = Mock()

    tts = Mock()

    controller = ResponseController(
        console=console,
        tts=tts
    )

    controller.respond("Hello Sir")

    tts.speak.assert_called_once_with(
        text="Hello Sir",
        language=None,
        sensitive=True
    )


def test_text_only_response():

    console = Mock()

    tts = Mock()

    controller = ResponseController(
        console=console,
        tts=tts
    )

    controller.respond(
        "Hello Sir",
        speak=False
    )

    console.print.assert_called_once()

    tts.speak.assert_not_called()


def test_speech_failure_preserves_text():

    console = Mock()

    tts = Mock()

    tts.speak.side_effect = (
        SpeechSynthesisError("Speech failed")
    )

    controller = ResponseController(
        console=console,
        tts=tts
    )

    result = controller.respond("Hello Sir")

    assert result is None

    console.print.assert_called_once()


def test_close_controller():

    controller = ResponseController(
        console=Mock(),
        tts=Mock()
    )

    controller.close()

    controller.tts.close.assert_called_once()