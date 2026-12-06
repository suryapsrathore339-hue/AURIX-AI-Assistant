import numpy as np
import pytest

from aurix.audio.silence import SilenceDetector


@pytest.fixture
def detector():

    return SilenceDetector(
        threshold=0.01,
        frame_duration_ms=30
    )


def test_silent_audio(detector):

    audio = np.zeros(480, dtype=np.float32)

    assert detector.is_silent(audio) is True


def test_active_audio(detector):

    audio = np.full(480, 0.1, dtype=np.float32)

    assert detector.is_silent(audio) is False


def test_frame_size(detector):

    assert detector.frame_size(16000) == 480


def test_invalid_threshold():

    with pytest.raises(ValueError):

        SilenceDetector(threshold=-0.1)


def test_invalid_sample_rate(detector):

    with pytest.raises(ValueError):

        detector.frame_size(0)


def test_silence_analysis(detector):

    audio = np.concatenate([
        np.zeros(480),
        np.full(480, 0.1),
        np.zeros(480)
    ]).astype(np.float32)

    result = detector.analyse(audio, 16000)

    assert result.total_frames == 3
    assert result.silent_frames == 2
    assert result.active_frames == 1
    assert result.silence_ratio == pytest.approx(2 / 3)
    assert result.is_silent is False


def test_trim_silence(detector):

    audio = np.concatenate([
        np.zeros(480),
        np.full(480, 0.1),
        np.zeros(480),
        np.full(480, 0.1),
        np.zeros(480)
    ]).astype(np.float32)

    result = detector.trim_silence(
        audio,
        16000
    )

    assert len(result) == 1440

    # Internal silence must remain.
    assert np.all(result[480:960] == 0)


def test_trim_completely_silent_audio(detector):

    audio = np.zeros(16000, dtype=np.float32)

    result = detector.trim_silence(
        audio,
        16000
    )

    assert result.size == 0