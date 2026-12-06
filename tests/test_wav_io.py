import wave

import numpy as np
import pytest

from aurix.audio.recorder import AudioRecording
from aurix.audio.wav_io import WavFileManager
from aurix.core.exceptions import AudioError


@pytest.fixture
def recording():

    samples = np.array(
        [-1.0, -0.5, 0.0, 0.5, 1.0],
        dtype=np.float32
    )

    return AudioRecording(
        samples=samples,
        sample_rate=16000
    )


def test_float32_to_int16(recording):

    pcm = WavFileManager.float32_to_int16(
        recording.samples
    )

    expected = np.array(
        [-32768, -16384, 0, 16384, 32767],
        dtype=np.int16
    )

    np.testing.assert_array_equal(
        pcm,
        expected
    )


def test_int16_to_float32():

    pcm = np.array(
        [-32768, 0, 16384],
        dtype=np.int16
    )

    result = WavFileManager.int16_to_float32(pcm)

    np.testing.assert_allclose(
        result,
        [-1.0, 0.0, 0.5]
    )


def test_save_wav(tmp_path, recording):

    path = tmp_path / "test.wav"

    WavFileManager.save(recording, path)

    assert path.exists()


def test_wav_metadata(tmp_path, recording):

    path = tmp_path / "test.wav"

    WavFileManager.save(recording, path)

    with wave.open(str(path), "rb") as file:

        assert file.getnchannels() == 1
        assert file.getsampwidth() == 2
        assert file.getframerate() == 16000
        assert file.getnframes() == 5


def test_wav_round_trip(tmp_path, recording):

    path = tmp_path / "test.wav"

    WavFileManager.save(recording, path)

    loaded = WavFileManager.load(path)

    assert loaded.sample_rate == 16000

    np.testing.assert_allclose(
        loaded.samples,
        recording.samples,
        atol=1 / 32768,
        rtol=0
    )


def test_invalid_file_extension(tmp_path, recording):

    with pytest.raises(ValueError):

        WavFileManager.save(
            recording,
            tmp_path / "test.mp3"
        )


def test_prevent_overwrite(tmp_path, recording):

    path = tmp_path / "test.wav"

    WavFileManager.save(recording, path)

    original_data = path.read_bytes()

    with pytest.raises(AudioError):

        WavFileManager.save(recording, path)

    assert path.read_bytes() == original_data


def test_missing_wav_file(tmp_path):

    with pytest.raises(AudioError):

        WavFileManager.load(
            tmp_path / "missing.wav"
        )