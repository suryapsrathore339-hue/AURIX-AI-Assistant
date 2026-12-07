import numpy as np
import pytest

from aurix.audio.resampler import AudioResampler
from aurix.audio.recorder import AudioRecording


def test_downsampling_factors():

    assert AudioResampler.get_resampling_factors(
        48000, 16000
    ) == (1, 3)


def test_upsampling_factors():

    assert AudioResampler.get_resampling_factors(
        8000, 16000
    ) == (2, 1)


def test_fractional_resampling_factors():

    assert AudioResampler.get_resampling_factors(
        44100, 16000
    ) == (160, 441)


def test_invalid_sample_rate():

    with pytest.raises(ValueError):

        AudioResampler.get_resampling_factors(
            0, 16000
        )


def test_downsampling_length():

    audio = np.ones(48000, dtype=np.float32)

    result = AudioResampler.resample(
        audio, 48000, 16000
    )

    assert len(result) == 16000


def test_upsampling_length():

    audio = np.ones(8000, dtype=np.float32)

    result = AudioResampler.resample(
        audio, 8000, 16000
    )

    assert len(result) == 16000


def test_same_sample_rate():

    audio = np.ones(16000, dtype=np.float32)

    result = AudioResampler.resample(
        audio, 16000, 16000
    )

    assert np.array_equal(audio, result)

    assert result is not audio


def test_output_dtype():

    audio = np.ones(48000, dtype=np.float32)

    result = AudioResampler.resample(
        audio, 48000, 16000
    )

    assert result.dtype == np.float32


def test_recording_duration_preserved():

    recording = AudioRecording(
        samples=np.ones(48000, dtype=np.float32),
        sample_rate=48000
    )

    result = AudioResampler.resample_recording(
        recording
    )

    assert result.duration == pytest.approx(
        recording.duration
    )


def test_recording_is_read_only():

    recording = AudioRecording(
        samples=np.ones(48000, dtype=np.float32),
        sample_rate=48000
    )

    result = AudioResampler.resample_recording(
        recording
    )

    assert not result.samples.flags.writeable