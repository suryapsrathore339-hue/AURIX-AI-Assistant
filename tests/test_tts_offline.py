import pytest

from types import SimpleNamespace
from unittest.mock import Mock

from aurix.tts.offline import OfflineTTS

from aurix.core.exceptions import (
    SpeechSynthesisError
)


@pytest.fixture
def mock_engine():

    engine = Mock()

    engine.getProperty.return_value = [

        SimpleNamespace(
            id="david",
            name="Microsoft David",
            gender="male",
            languages=["en-US"]
        ),

        SimpleNamespace(
            id="zira",
            name="Microsoft Zira",
            gender="female",
            languages=["en-US"]
        ),

        SimpleNamespace(
            id="kalpana",
            name="Microsoft Kalpana",
            gender="female",
            languages=["hi-IN"]
        )
    ]

    return engine


def test_lazy_initialization(mock_engine):

    backend = OfflineTTS(
        engine_factory=lambda: mock_engine
    )

    assert backend.is_initialized is False


def test_initialize_engine(mock_engine):

    backend = OfflineTTS(
        engine_factory=lambda: mock_engine
    )

    backend.initialize()

    assert backend.is_initialized is True


def test_select_female_voice(mock_engine):

    backend = OfflineTTS(
        engine_factory=lambda: mock_engine
    )

    voice = backend.select_voice("en")

    assert voice.name == "Microsoft Zira"


def test_select_hindi_voice(mock_engine):

    backend = OfflineTTS(
        engine_factory=lambda: mock_engine
    )

    voice = backend.select_voice("hi")

    assert voice.name == "Microsoft Kalpana"


def test_successful_offline_speech(mock_engine):

    backend = OfflineTTS(
        engine_factory=lambda: mock_engine
    )

    result = backend.speak("Hello Sir")

    assert result.backend == "pyttsx3"

    mock_engine.say.assert_called_once_with(
        "Hello Sir"
    )

    mock_engine.runAndWait.assert_called_once()


def test_offline_failure(mock_engine):

    mock_engine.runAndWait.side_effect = (
        RuntimeError("Speech failed")
    )

    backend = OfflineTTS(
        engine_factory=lambda: mock_engine
    )

    with pytest.raises(SpeechSynthesisError):

        backend.speak("Hello Sir")

    assert backend.is_initialized is False


def test_close_engine(mock_engine):

    backend = OfflineTTS(
        engine_factory=lambda: mock_engine
    )

    backend.initialize()

    backend.close()

    mock_engine.stop.assert_called_once()

    assert backend.is_initialized is False