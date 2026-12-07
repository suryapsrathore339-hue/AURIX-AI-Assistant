from math import gcd

import numpy as np
from scipy.signal import resample_poly

from aurix.audio.processor import AudioProcessor
from aurix.audio.recorder import AudioRecording


class AudioResampler:

    @staticmethod
    def get_resampling_factors(
        original_rate: int,
        target_rate: int
    ) -> tuple[int, int]:

        if original_rate <= 0 or target_rate <= 0:
            raise ValueError(
                "Sample rates must be positive."
            )

        divisor = gcd(original_rate, target_rate)

        up = target_rate // divisor
        down = original_rate // divisor

        return up, down

    @staticmethod
    def resample(
        samples: np.ndarray,
        original_rate: int,
        target_rate: int = 16000
    ) -> np.ndarray:

        audio = AudioProcessor.validate_audio(samples)

        up, down = AudioResampler.get_resampling_factors(
            original_rate,
            target_rate
        )

        if original_rate == target_rate:
            return audio.copy()

        resampled = resample_poly(
            audio,
            up=up,
            down=down
        )

        return np.asarray(
            resampled,
            dtype=np.float32
        )

    @staticmethod
    def resample_recording(
        recording: AudioRecording,
        target_rate: int = 16000
    ) -> AudioRecording:

        if recording.channels != 1:
            raise ValueError(
                "Only mono audio is supported."
            )

        samples = AudioResampler.resample(
            recording.samples,
            recording.sample_rate,
            target_rate
        )

        samples.setflags(write=False)

        return AudioRecording(
            samples=samples,
            sample_rate=target_rate,
            channels=1
        )