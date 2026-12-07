import numpy as np
import pytest

from unittest.mock import Mock

from aurix.audio.recorder import AudioRecording
from aurix.speech.controller import VoiceController
from aurix.speech.models import TranscriptionResult

from aurix.core.exceptions import AudioRecordingError


@pytest.fixture
def recorder():

    mock_recorder = Mock()

    mock_recorder.record.return_value = AudioRecording(
        samples=np.ones(16000, dtype=np.float32),
        sample_rate=16000
    )

    return mock_recorder


@pytest.fixture
def recognizer():

    mock_recognizer = Mock()

    mock_recognizer.transcribe.return_value = (
        TranscriptionResult(
            text="Battery status.",
            language="en",
            audio_duration=1,
            inference_time=0.2
        )
    )

    return mock_recognizer


@pytest.fixture
def controller(recorder, recognizer):

    return VoiceController(
        recorder=recorder,
        recognizer=recognizer
    )


def test_normalize_case():

    assert VoiceController.normalize_text(
        "BATTERY STATUS"
    ) == "battery status"


def test_normalize_punctuation():

    assert VoiceController.normalize_text(
        "What is the time?"
    ) == "what is the time"


def test_normalize_whitespace():

    assert VoiceController.normalize_text(
        "  CPU    Usage  "
    ) == "cpu usage"


def test_normalize_hindi_punctuation():

    assert VoiceController.normalize_text(
        "नमस्ते।"
    ) == "नमस्ते"


def test_listen_success(
    controller, recorder, recognizer
):

    result = controller.listen(duration=1)

    recorder.record.assert_called_once_with(1)

    recognizer.transcribe.assert_called_once_with(
        recorder.record.return_value,
        language=None
    )

    assert result.text == "Battery status."


def test_listen_with_language(
    controller, recognizer
):

    controller.listen(
        duration=1,
        language="hi"
    )

    assert (
        recognizer.transcribe.call_args.kwargs["language"]
        == "hi"
    )


def test_recording_failure(
    controller, recorder, recognizer
):

    recorder.record.side_effect = AudioRecordingError(
        "Microphone unavailable"
    )

    with pytest.raises(AudioRecordingError):

        controller.listen(duration=1)

    recognizer.transcribe.assert_not_called()