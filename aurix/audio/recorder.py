from dataclasses import dataclass
import math

import numpy as np
import sounddevice as sd

from aurix.config import config
from aurix.audio.devices import AudioDeviceManager
from aurix.core.exceptions import (
    AudioDeviceError,
    AudioRecordingError
)
from aurix.core.logger import get_logger


logger = get_logger("audio.recorder")


@dataclass(frozen=True)
class AudioRecording:

    samples: np.ndarray
    sample_rate: int
    channels: int = 1

    @property
    def frame_count(self) -> int:

        return len(self.samples)

    @property
    def duration(self) -> float:

        return self.frame_count / self.sample_rate

    @property
    def size_bytes(self) -> int:

        return self.samples.nbytes


class AudioRecorder:

    def __init__(
        self,
        sample_rate: int = config.audio_sample_rate,
        device_index: int | None = None
    ):

        if sample_rate <= 0:
            raise ValueError(
                "Sample rate must be positive."
            )

        self.sample_rate = sample_rate
        self.device_index = device_index
        self.channels = 1

        self.device_manager = AudioDeviceManager()

    def resolve_device(self) -> int:

        if self.device_index is not None:
            return self.device_index

        microphone = (
            self.device_manager.get_default_input_device()
        )

        return microphone.index

    def record(
        self,
        duration: float = config.audio_duration
    ) -> AudioRecording:

        if not math.isfinite(duration) or not 0 < duration <= 60:

            raise ValueError(
                "Recording duration must be greater than "
                "0 and at most 60 seconds."
            )

        device = self.resolve_device()

        supported = (
            self.device_manager.supports_sample_rate(
                device,
                self.sample_rate,
                self.channels
            )
        )

        if not supported:

            raise AudioDeviceError(
                "The selected microphone does not "
                "support the requested audio settings."
            )

        frames = int(
            duration * self.sample_rate
        )

        if frames < 1:
            raise ValueError(
                "Recording must contain at least one frame."
            )

        try:

            logger.info(
                "Recording started | Rate: %s | Duration: %s",
                self.sample_rate,
                duration
            )

            audio = sd.rec(
                frames=frames,
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype="float32",
                device=device,
                blocking=True
            )

            samples = np.asarray(
                audio,
                dtype=np.float32
            ).reshape(-1).copy()

            if len(samples) != frames:
                raise AudioRecordingError(
                    "Unexpected number of audio samples."
                )

            samples.setflags(write=False)

            recording = AudioRecording(
                samples=samples,
                sample_rate=self.sample_rate,
                channels=self.channels
            )

            logger.info(
                "Recording completed | Frames: %s",
                recording.frame_count
            )

            return recording

        except AudioRecordingError:

            raise

        except Exception as error:

            logger.error(
                "Audio recording failed: %s",
                type(error).__name__
            )

            raise AudioRecordingError(
                "Unable to record microphone audio."
            ) from error