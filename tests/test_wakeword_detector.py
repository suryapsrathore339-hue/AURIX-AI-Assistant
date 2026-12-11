from unittest.mock import Mock

import numpy as np
import pytest

from aurix.audio.stream import AudioChunk
from aurix.wakeword.detector import WakeWordDetector

from aurix.core.exceptions import (
    WakeWordDetectionError,
    WakeWordModelError
)


def make_chunk(sequence=1):

    return AudioChunk(
        samples=np.zeros(1280, dtype=np.int16),
        sample_rate=16000,
        timestamp=0.0,
        sequence=sequence
    )


@pytest.fixture
def detector():

    model = Mock()

    model.predict.return_value = {
        "hey_jarvis": 0.85
    }

    return WakeWordDetector(
        model_name="hey_jarvis",
        threshold=0.60,
        confirmation_frames=1,
        cooldown=2.0,
        model_factory=Mock(return_value=model),
        clock=Mock(return_value=10.0)
    )


def test_initial_model_state(detector):
    assert not detector.is_loaded


def test_model_loading(detector):

    detector.load_model()

    assert detector.is_loaded


def test_invalid_threshold():

    with pytest.raises(ValueError):
        WakeWordDetector(threshold=1.5)


def test_invalid_cooldown():

    with pytest.raises(ValueError):
        WakeWordDetector(cooldown=-1)


def test_successful_detection(detector):

    result = detector.predict(make_chunk())

    assert result.detected
    assert result.score == pytest.approx(0.85)


def test_low_score(detector):

    model = detector.load_model()

    model.predict.return_value = {
        "hey_jarvis": 0.20
    }

    result = detector.predict(make_chunk())

    assert not result.detected


def test_cooldown(detector):

    first = detector.predict(make_chunk(1))
    second = detector.predict(make_chunk(2))

    assert first.detected
    assert not second.detected
    assert second.cooldown_active


def test_cooldown_expiry(detector):

    detector.predict(make_chunk(1))

    detector._clock.return_value = 13.0

    result = detector.predict(make_chunk(2))

    assert result.detected


def test_discontinuity(detector):

    detector.predict(make_chunk(1))

    result = detector.predict(make_chunk(5))

    assert result.discontinuity

    detector._model.reset.assert_called_once()


def test_invalid_audio_chunk(detector):

    chunk = AudioChunk(
        samples=np.zeros(100, dtype=np.int16),
        sample_rate=16000,
        timestamp=0.0,
        sequence=1
    )

    with pytest.raises(WakeWordDetectionError):
        detector.predict(chunk)


def test_model_loading_failure():

    detector = WakeWordDetector(
        model_factory=Mock(
            side_effect=RuntimeError("Model unavailable")
        )
    )

    with pytest.raises(WakeWordModelError):
        detector.load_model()


def test_detector_statistics(detector):

    detector.predict(make_chunk(1))
    detector.predict(make_chunk(2))

    stats = detector.get_statistics()

    assert stats.processed_chunks == 2
    assert stats.total_detections == 1
    assert stats.suppressed_detections == 1
    assert stats.average_inference_time >= 0
