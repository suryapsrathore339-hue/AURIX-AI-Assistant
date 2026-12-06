from unittest.mock import patch

import numpy as np
import pytest

from aurix.audio.recorder import (
    AudioRecording,
    AudioRecorder
)

from aurix.core.exceptions import (
    AudioDeviceError,
    AudioRecordingError
)


@pytest.fixture
def recorder():

    return AudioRecorder(
        sample_rate=16000,
        device_index=0
    )


def test_recording_frame_count():

    recording = AudioRecording(
        np.zeros(16000, dtype=np.float32),
        16000
    )

    assert recording.frame_count == 16000


def test_recording_duration():

    recording = AudioRecording(
        np.zeros(32000, dtype=np.float32),
        16000
    )

    assert recording.duration == 2.0


def test_recording_memory_size():

    recording = AudioRecording(
        np.zeros(16000, dtype=np.float32),
        16000
    )

    assert recording.size_bytes == 64000


def test_invalid_sample_rate():

    with pytest.raises(ValueError):

        AudioRecorder(sample_rate=0)


def test_invalid_duration(recorder):

    with pytest.raises(ValueError):

        recorder.record(-1)


def test_successful_recording(recorder):

    fake_audio = np.zeros(
        (16000, 1),
        dtype=np.float32
    )

    with patch.object(
        recorder.device_manager,
        "supports_sample_rate",
        return_value=True
    ):

        with patch(
            "aurix.audio.recorder.sd.rec",
            return_value=fake_audio
        ) as mock_record:

            recording = recorder.record(1)

            assert recording.frame_count == 16000
            assert recording.samples.ndim == 1
            assert recording.samples.dtype == np.float32
            assert not recording.samples.flags.writeable

            mock_record.assert_called_once_with(
                frames=16000,
                samplerate=16000,
                channels=1,
                dtype="float32",
                device=0,
                blocking=True
            )


def test_unsupported_recording_settings(recorder):

    with patch.object(
        recorder.device_manager,
        "supports_sample_rate",
        return_value=False
    ):

        with pytest.raises(AudioDeviceError):

            recorder.record(1)


def test_recording_failure(recorder):

    with patch.object(
        recorder.device_manager,
        "supports_sample_rate",
        return_value=True
    ):

        with patch(
            "aurix.audio.recorder.sd.rec",
            side_effect=RuntimeError("Recording failed")
        ):

            with pytest.raises(AudioRecordingError):

                recorder.record(1)