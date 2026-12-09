
from unittest.mock import Mock
from types import SimpleNamespace

import numpy as np
import pytest

from aurix.audio.stream import AudioStream, AudioChunk
from aurix.core.exceptions import AudioStreamError


@pytest.fixture
def stream():

    return AudioStream(
        stream_factory=Mock()
    )


def test_default_sample_rate(stream):
    assert stream.sample_rate == 16000


def test_chunk_size(stream):
    assert stream.chunk_size == 1280


def test_invalid_sample_rate():
    with pytest.raises(ValueError):
        AudioStream(sample_rate=0)


def test_invalid_chunk_duration():
    with pytest.raises(ValueError):
        AudioStream(chunk_ms=0)


def test_invalid_queue_capacity():
    with pytest.raises(ValueError):
        AudioStream(queue_size=0)


def test_initial_state(stream):
    assert not stream.is_running


def test_start_stream(stream):

    stream.start()

    assert stream.is_running

    stream.stop()


def test_stop_stream(stream):

    stream.start()
    stream.stop()

    assert not stream.is_running


def test_read_inactive_stream(stream):

    with pytest.raises(AudioStreamError):
        stream.read()


def test_read_timeout(stream):

    with stream:
        assert stream.read(timeout=0.01) is None


def test_audio_callback(stream):

    with stream:

        samples = np.zeros(
            (1280, 1),
            dtype=np.int16
        )

        stream._audio_callback(
            samples,
            1280,
            None,
            SimpleNamespace(input_overflow=False)
        )

        chunk = stream.read(timeout=0.1)

        assert isinstance(chunk, AudioChunk)
        assert chunk.frame_count == 1280
        assert chunk.duration == pytest.approx(0.08)
        assert chunk.size_bytes == 2560
        assert not chunk.samples.flags.writeable


def test_queue_overflow():

    stream = AudioStream(
        queue_size=2,
        stream_factory=Mock()
    )

    with stream:

        for _ in range(3):

            stream._audio_callback(
                np.zeros((1280, 1), dtype=np.int16),
                1280,
                None,
                SimpleNamespace(input_overflow=False)
            )

        stats = stream.get_statistics()

        assert stats.dropped_chunks == 1
        assert stats.queued_chunks == 2

        assert stream.read().sequence == 2
