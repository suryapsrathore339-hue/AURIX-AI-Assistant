import pytest

from unittest.mock import Mock

from aurix.tts.manager import TTSManager
from aurix.tts.models import SpeechResult

from aurix.core.exceptions import (
    SpeechSynthesisError
)


@pytest.fixture
def online():

    backend = Mock()

    backend.speak.return_value = SpeechResult(
        backend="edge-tts",
        voice="Neerja",
        language="en",
        synthesis_time=1.0,
        playback_time=2.0,
        audio_size=1000
    )

    return backend


@pytest.fixture
def offline():

    backend = Mock()

    backend.speak.return_value = SpeechResult(
        backend="pyttsx3",
        voice="Zira",
        language="en",
        synthesis_time=0.0,
        playback_time=2.0,
        audio_size=0
    )

    return backend


@pytest.fixture
def manager(online, offline):

    return TTSManager(
        online=online,
        offline=offline,
        enabled=True,
        online_enabled=True,
        fallback_enabled=True
    )


def test_online_backend_selected(
    manager,
    online,
    offline
):

    result = manager.speak("Hello Sir")

    assert result.backend == "edge-tts"

    online.speak.assert_called_once()

    offline.speak.assert_not_called()


def test_offline_mode(
    manager,
    online,
    offline
):

    manager.set_online_mode(False)

    result = manager.speak("Hello Sir")

    assert result.backend == "pyttsx3"

    online.speak.assert_not_called()

    offline.speak.assert_called_once()


def test_sensitive_response(
    manager,
    online,
    offline
):

    result = manager.speak(
        "Private system information",
        sensitive=True
    )

    assert result.backend == "pyttsx3"

    online.speak.assert_not_called()

    offline.speak.assert_called_once()


def test_online_failure_fallback(
    manager,
    online,
    offline
):

    online.speak.side_effect = (
        SpeechSynthesisError("Network failure")
    )

    result = manager.speak("Hello Sir")

    assert result.backend == "pyttsx3"

    offline.speak.assert_called_once()


def test_fallback_disabled(
    manager,
    online,
    offline
):

    manager.fallback_enabled = False

    online.speak.side_effect = (
        SpeechSynthesisError("Network failure")
    )

    assert manager.speak("Hello Sir") is None

    offline.speak.assert_not_called()


def test_both_backends_fail(
    manager,
    online,
    offline
):

    online.speak.side_effect = (
        SpeechSynthesisError("Online failure")
    )

    offline.speak.side_effect = (
        SpeechSynthesisError("Offline failure")
    )

    assert manager.speak("Hello Sir") is None


def test_disabled_speech(
    manager,
    online,
    offline
):

    manager.disable()

    assert manager.speak("Hello Sir") is None

    online.speak.assert_not_called()

    offline.speak.assert_not_called()


def test_invalid_input(
    manager,
    online,
    offline
):

    assert manager.speak("") is None

    assert manager.speak("   ") is None

    assert manager.speak(None) is None

    online.speak.assert_not_called()

    offline.speak.assert_not_called()


def test_language_detection():

    assert (
        TTSManager.detect_language("Hello Sir")
        == "en"
    )

    assert (
        TTSManager.detect_language("नमस्कार सर")
        == "hi"
    )


def test_close_backends(
    manager,
    online,
    offline
):

    manager.close()

    online.close.assert_called_once()

    offline.close.assert_called_once()