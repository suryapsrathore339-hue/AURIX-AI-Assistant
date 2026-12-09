
from dataclasses import dataclass
from queue import Queue, Empty, Full
from time import monotonic
from threading import Lock

import numpy as np
import sounddevice as sd

from aurix.config import config
from aurix.core.exceptions import AudioStreamError
from aurix.core.logger import get_logger


logger = get_logger("audio.stream")


@dataclass(frozen=True)
class AudioChunk:

    samples: np.ndarray
    sample_rate: int
    timestamp: float
    sequence: int

    @property
    def frame_count(self) -> int:

        return len(self.samples)

    @property
    def duration(self) -> float:

        return self.frame_count / self.sample_rate

    @property
    def size_bytes(self) -> int:

        return self.samples.nbytes


@dataclass(frozen=True)
class StreamStatistics:

    received_chunks: int
    dropped_chunks: int
    overflow_events: int
    queued_chunks: int
    is_running: bool


class AudioStream:

    def __init__(
        self,
        sample_rate: int = config.wake_sample_rate,
        chunk_ms: int = config.wake_chunk_ms,
        queue_size: int = config.wake_queue_size,
        device_index: int | None = None,
        stream_factory=None
    ):

        if sample_rate <= 0:
            raise ValueError("Invalid sample rate.")

        if chunk_ms <= 0:
            raise ValueError("Invalid chunk duration.")

        if queue_size <= 0:
            raise ValueError("Invalid queue capacity.")

        self.sample_rate = sample_rate
        self.chunk_ms = chunk_ms

        self.chunk_size = int(
            sample_rate * chunk_ms / 1000
        )

        if self.chunk_size < 1:
            raise ValueError("Invalid chunk size.")

        self.device_index = device_index

        self._queue = Queue(maxsize=queue_size)
        self._lock = Lock()

        self._stream = None
        self._stream_factory = (
            stream_factory
            if stream_factory is not None
            else sd.InputStream
        )

        self._running = False

        self._received_chunks = 0
        self._dropped_chunks = 0
        self._overflow_events = 0

    @property
    def is_running(self) -> bool:

        return self._running

    def _audio_callback(
        self,
        indata,
        frames,
        time_info,
        status
    ):

        if not self._running:
            return

        samples = np.asarray(
            indata,
            dtype=np.int16
        ).reshape(-1).copy()

        samples.setflags(write=False)

        with self._lock:

            self._received_chunks += 1

            if getattr(
                status,
                "input_overflow",
                False
            ):
                self._overflow_events += 1

                # Mark an audio discontinuity.
                self._received_chunks += 1

            chunk = AudioChunk(
                samples=samples,
                sample_rate=self.sample_rate,
                timestamp=monotonic(),
                sequence=self._received_chunks
            )

            try:

                self._queue.put_nowait(chunk)

            except Full:

                try:

                    self._queue.get_nowait()
                    self._dropped_chunks += 1

                except Empty:

                    pass

                try:

                    self._queue.put_nowait(chunk)

                except Full:

                    self._dropped_chunks += 1

    def start(self) -> None:

        if self.is_running:
            return

        self.clear()

        with self._lock:

            self._received_chunks = 0
            self._dropped_chunks = 0
            self._overflow_events = 0

        try:

            self._stream = self._stream_factory(
                samplerate=self.sample_rate,
                channels=1,
                dtype="int16",
                blocksize=self.chunk_size,
                device=self.device_index,
                callback=self._audio_callback
            )

            self._running = True

            self._stream.start()

            logger.info("Audio stream started.")

        except Exception as error:

            self._running = False

            if self._stream is not None:

                try:
                    self._stream.close()
                except Exception:
                    pass

            self._stream = None
            self.clear()

            raise AudioStreamError(
                "Unable to start audio stream."
            ) from error

    def read(
        self,
        timeout: float = 1.0
    ) -> AudioChunk | None:

        if timeout < 0:
            raise ValueError("Invalid timeout.")

        if not self.is_running:

            raise AudioStreamError(
                "Audio stream is not running."
            )

        try:

            return self._queue.get(
                timeout=timeout
            )

        except Empty:

            return None

    def clear(self) -> None:

        while True:

            try:

                self._queue.get_nowait()

            except Empty:

                break

    def get_statistics(self) -> StreamStatistics:

        with self._lock:

            return StreamStatistics(
                received_chunks=self._received_chunks,
                dropped_chunks=self._dropped_chunks,
                overflow_events=self._overflow_events,
                queued_chunks=self._queue.qsize(),
                is_running=self.is_running
            )

    def stop(self) -> None:

        self._running = False

        stream = self._stream
        self._stream = None

        if stream is not None:

            try:

                stream.stop()

            except Exception:

                logger.warning(
                    "Audio stream stop failed."
                )

            finally:

                try:

                    stream.close()

                except Exception:

                    logger.warning(
                        "Audio stream close failed."
                    )

        self.clear()

        logger.info("Audio stream stopped.")

    def __enter__(self):

        self.start()

        return self

    def __exit__(
        self,
        exc_type,
        exc_value,
        traceback
    ):

        self.stop()

        return False
