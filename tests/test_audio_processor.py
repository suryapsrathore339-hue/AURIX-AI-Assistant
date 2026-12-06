import numpy as np
import pytest

from aurix.audio.processor import AudioProcessor


@pytest.fixture
def processor():

    return AudioProcessor()


@pytest.fixture
def audio():

    return np.array(
        [0.2, -0.4, 0.6, -0.8],
        dtype=np.float32
    )


def test_peak(processor, audio):

    assert processor.peak_amplitude(
        audio
    ) == pytest.approx(0.8)


def test_rms(processor, audio):

    assert processor.rms_amplitude(
        audio
    ) == pytest.approx(np.sqrt(0.3))


def test_mean(processor, audio):

    assert processor.mean_amplitude(
        audio
    ) == pytest.approx(-0.1)


def test_dbfs(processor):

    audio = np.full(100, 0.1, dtype=np.float32)

    assert processor.calculate_dbfs(
        audio
    ) == pytest.approx(-20)


def test_zero_dbfs(processor):

    audio = np.zeros(100, dtype=np.float32)

    assert processor.calculate_dbfs(
        audio
    ) == float("-inf")


def test_normalisation(processor, audio):

    result = processor.normalise(audio)

    assert np.max(
        np.abs(result)
    ) == pytest.approx(0.95)


def test_normalisation_of_silence(processor):

    audio = np.zeros(100, dtype=np.float32)

    result = processor.normalise(audio)

    assert np.all(result == 0)


def test_dc_offset_removal(processor, audio):

    result = processor.remove_dc_offset(audio)

    assert np.mean(result) == pytest.approx(
        0,
        abs=1e-7
    )


def test_clipping_ratio(processor):

    audio = np.array(
        [1.0, -1.0, 0.5, 0.0],
        dtype=np.float32
    )

    assert processor.clipping_ratio(
        audio
    ) == pytest.approx(0.5)


def test_empty_audio(processor):

    with pytest.raises(ValueError):

        processor.validate_audio(np.array([]))


def test_invalid_audio_dimensions(processor):

    with pytest.raises(ValueError):

        processor.validate_audio(np.zeros((10, 2)))


def test_non_finite_audio(processor):

    with pytest.raises(ValueError):

        processor.validate_audio(
            np.array([0.1, np.nan, np.inf])
        )