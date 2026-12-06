from dataclasses import dataclass

import numpy as np

from aurix.audio.processor import AudioProcessor


@dataclass(frozen=True)
class SilenceResult:

    total_frames: int
    silent_frames: int
    active_frames: int
    silence_ratio: float
    is_silent: bool


class SilenceDetector:

    def __init__(
        self,
        threshold: float = 0.01,
        frame_duration_ms: int = 30
    ):

        if not 0 < threshold <= 1:
            raise ValueError(
                "Invalid silence threshold."
            )

        if frame_duration_ms <= 0:
            raise ValueError(
                "Frame duration must be positive."
            )

        self.threshold = threshold
        self.frame_duration_ms = frame_duration_ms

    def is_silent(
        self,
        samples: np.ndarray
    ) -> bool:

        rms = AudioProcessor.rms_amplitude(samples)

        return rms < self.threshold

    def frame_size(
        self,
        sample_rate: int
    ) -> int:

        if sample_rate <= 0:
            raise ValueError(
                "Sample rate must be positive."
            )

        return max(
            1,
            int(
                sample_rate
                * self.frame_duration_ms
                / 1000
            )
        )

    def analyse(
        self,
        samples: np.ndarray,
        sample_rate: int
    ) -> SilenceResult:

        audio = AudioProcessor.validate_audio(samples)

        size = self.frame_size(sample_rate)

        total_frames = 0
        silent_frames = 0

        for start in range(0, len(audio), size):

            frame = audio[start:start + size]

            total_frames += 1

            if self.is_silent(frame):
                silent_frames += 1

        active_frames = total_frames - silent_frames

        return SilenceResult(
            total_frames=total_frames,
            silent_frames=silent_frames,
            active_frames=active_frames,
            silence_ratio=silent_frames / total_frames,
            is_silent=active_frames == 0
        )

    def trim_silence(
        self,
        samples: np.ndarray,
        sample_rate: int
    ) -> np.ndarray:

        audio = AudioProcessor.validate_audio(samples)

        size = self.frame_size(sample_rate)

        active_regions = []

        for start in range(0, len(audio), size):

            frame = audio[start:start + size]

            if not self.is_silent(frame):

                active_regions.append(
                    (start, min(start + size, len(audio)))
                )

        if not active_regions:

            return np.array([], dtype=np.float32)

        first = active_regions[0][0]
        last = active_regions[-1][1]

        return audio[first:last].copy()