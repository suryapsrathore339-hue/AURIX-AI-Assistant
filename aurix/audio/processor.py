from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class AudioStatistics:

    peak: float
    rms: float
    mean: float
    dbfs: float
    clipping_ratio: float
    sample_count: int


class AudioProcessor:

    @staticmethod
    def validate_audio(
        samples: np.ndarray
    ) -> np.ndarray:

        audio = np.asarray(
            samples,
            dtype=np.float32
        )

        if audio.ndim != 1:
            raise ValueError(
                "Audio must be a one-dimensional array."
            )

        if audio.size == 0:
            raise ValueError(
                "Audio cannot be empty."
            )

        if not np.all(np.isfinite(audio)):
            raise ValueError(
                "Audio contains invalid numerical values."
            )

        return audio

    @staticmethod
    def peak_amplitude(
        samples: np.ndarray
    ) -> float:

        audio = AudioProcessor.validate_audio(samples)

        return float(
            np.max(np.abs(audio))
        )

    @staticmethod
    def rms_amplitude(
        samples: np.ndarray
    ) -> float:

        audio = AudioProcessor.validate_audio(samples)

        return float(
            np.sqrt(
                np.mean(
                    audio.astype(np.float64) ** 2
                )
            )
        )

    @staticmethod
    def mean_amplitude(
        samples: np.ndarray
    ) -> float:

        audio = AudioProcessor.validate_audio(samples)

        return float(
            np.mean(audio, dtype=np.float64)
        )

    @staticmethod
    def calculate_dbfs(
        samples: np.ndarray
    ) -> float:

        rms = AudioProcessor.rms_amplitude(samples)

        if rms == 0:
            return float("-inf")

        return float(
            20 * np.log10(rms)
        )

    @staticmethod
    def remove_dc_offset(
        samples: np.ndarray
    ) -> np.ndarray:

        audio = AudioProcessor.validate_audio(samples)

        return (
            audio - np.mean(audio)
        ).astype(np.float32)

    @staticmethod
    def normalise(
        samples: np.ndarray,
        target_peak: float = 0.95
    ) -> np.ndarray:

        if not 0 < target_peak <= 1:

            raise ValueError(
                "Target peak must be between 0 and 1."
            )

        audio = AudioProcessor.validate_audio(samples)

        peak = AudioProcessor.peak_amplitude(audio)

        if peak == 0:
            return audio.copy()

        normalised = (
            audio / peak
        ) * target_peak

        return normalised.astype(np.float32)

    @staticmethod
    def clipping_ratio(
        samples: np.ndarray,
        threshold: float = 0.999
    ) -> float:

        if not 0 < threshold <= 1:
            raise ValueError(
                "Clipping threshold must be between 0 and 1."
            )

        audio = AudioProcessor.validate_audio(samples)

        clipped = np.count_nonzero(
            np.abs(audio) >= threshold
        )

        return float(
            clipped / audio.size
        )

    @staticmethod
    def analyse(
        samples: np.ndarray
    ) -> AudioStatistics:

        audio = AudioProcessor.validate_audio(samples)

        return AudioStatistics(
            peak=AudioProcessor.peak_amplitude(audio),
            rms=AudioProcessor.rms_amplitude(audio),
            mean=AudioProcessor.mean_amplitude(audio),
            dbfs=AudioProcessor.calculate_dbfs(audio),
            clipping_ratio=AudioProcessor.clipping_ratio(audio),
            sample_count=audio.size
        )