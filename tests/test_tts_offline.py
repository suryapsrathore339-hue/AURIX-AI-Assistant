
from unittest.mock import Mock

import pytest

from aurix.tts.offline import OfflineTTS
from aurix.core.exceptions import SpeechSynthesisError


@pytest.fixture
def engine():

    voice = Mock()

    voice.GetDescription.return_value = (
        "Microsoft Zira Desktop"
    )

    voice.Id = "zira"

    voice.GetAttribute.side_effect = (
        lambda name: {
            "Gender": "Female",
            "Language": "409"
        }[name]
    )

    voices = Mock()
    voices.Count = 1
    voices.Item.return_value = voice

    engine = Mock()
    engine.GetVoices.return_value = voices

    return engine


@pytest.fixture
def backend(engine):

    return OfflineTTS(
        engine_factory=Mock(return_value=engine)
    )


def test_initial_state(backend):

    assert not backend.is_initialized


def test_initialization(backend):

    backend.initialize()

    assert backend.is_initialized


def test_voice_selection(backend):

    voice = backend.select_voice("en")

    assert "Zira" in voice.GetDescription()


def test_successful_speech(backend, engine):

    result = backend.speak("Hello Sir.")

    assert result.backend == "sapi5"
    assert result.playback_time >= 0
    assert "Zira" in result.voice

    engine.Speak.assert_called_once_with(
        "Hello Sir.", 16
    )


def test_empty_text(backend):

    with pytest.raises(SpeechSynthesisError):
        backend.speak("")


def test_synthesis_failure(backend, engine):

    engine.Speak.side_effect = RuntimeError(
        "Speech failed"
    )

    with pytest.raises(SpeechSynthesisError):
        backend.speak("Hello Sir.")

    assert not backend.is_initialized


def test_close(backend):

    backend.initialize()
    backend.close()

    assert not backend.is_initialized


def test_repeated_speech(backend, engine):

    messages = [
        "First response.",
        "Second response.",
        "Third response."
    ]

    for message in messages:
        result = backend.speak(message)
        assert result.backend == "sapi5"

    assert engine.Speak.call_count == 3


def test_rate_conversion():

    assert OfflineTTS.convert_rate(175) == 0
    assert OfflineTTS.convert_rate(215) == 2
    assert OfflineTTS.convert_rate(135) == -2


def test_volume_conversion():

    assert OfflineTTS.convert_volume(1.0) == 100
    assert OfflineTTS.convert_volume(0.5) == 50
    assert OfflineTTS.convert_volume(0.0) == 0
