import numpy as np
import pytest

from unittest.mock import Mock

from aurix.audio.recorder import AudioRecording

from aurix.speech.recognizer import (
    SpeechRecognitionEngine
)

from aurix.core.exceptions import (
    SpeechModelLoadError,
    TranscriptionError
)


@pytest.fixture
def model():

    mock_model = Mock()

    mock_model.transcribe.return_value = {
        "text": "Battery status.",
        "language": "en"
    }

    return mock_model


@pytest.fixture
def loader(model):

    return Mock(return_value=model)


@pytest.fixture
def engine(loader):

    return SpeechRecognitionEngine(
        model_loader=loader
    )


@pytest.fixture
def active_recording():

    t = np.arange(16000) / 16000

    audio = (
        0.5 * np.sin(2 * np.pi * 440 * t)
    ).astype(np.float32)

    return AudioRecording(
        samples=audio,
        sample_rate=16000
    )


@pytest.fixture
def silent_recording():

    return AudioRecording(
        samples=np.zeros(16000, dtype=np.float32),
        sample_rate=16000
    )


def test_lazy_loading(engine):

    assert not engine.is_loaded


def test_model_loading(engine, loader):

    engine.load_model()

    assert engine.is_loaded

    loader.assert_called_once()


def test_model_loaded_only_once(engine, loader):

    engine.load_model()

    engine.load_model()

    loader.assert_called_once()


def test_silence_does_not_load_model(
    engine, loader, silent_recording
):

    result = engine.transcribe(silent_recording)

    assert result.is_silent

    assert not result.has_text

    assert not engine.is_loaded

    loader.assert_not_called()


def test_successful_transcription(
    engine, active_recording
):

    result = engine.transcribe(active_recording)

    assert result.text == "Battery status."

    assert result.language == "en"

    assert result.has_text

    assert not result.is_silent


def test_explicit_language(
    engine, model, active_recording
):

    engine.transcribe(
        active_recording,
        language="hi"
    )

    arguments = model.transcribe.call_args.kwargs

    assert arguments["language"] == "hi"


def test_fp32_inference(
    engine, model, active_recording
):

    engine.transcribe(active_recording)

    arguments = model.transcribe.call_args.kwargs

    assert arguments["fp16"] is False


def test_model_loading_failure():

    loader = Mock(
        side_effect=RuntimeError("Model unavailable")
    )

    engine = SpeechRecognitionEngine(
        model_loader=loader
    )

    with pytest.raises(SpeechModelLoadError):

        engine.load_model()

    assert not engine.is_loaded


def test_transcription_failure(
    engine, model, active_recording
):

    model.transcribe.side_effect = RuntimeError(
        "Inference failed"
    )

    with pytest.raises(TranscriptionError):

        engine.transcribe(active_recording)


def test_inference_metrics(
    engine, active_recording
):

    result = engine.transcribe(active_recording)

    assert result.audio_duration == pytest.approx(1.0)

    assert result.inference_time >= 0

    assert result.real_time_factor >= 0