from time import monotonic, perf_counter

import numpy as np

from aurix.config import config
from aurix.audio.stream import AudioChunk
from aurix.wakeword.models import (
    WakeWordResult,
    WakeWordStatistics
)
from aurix.core.exceptions import (
    WakeWordModelError,
    WakeWordDetectionError
)
from aurix.core.logger import get_logger


logger = get_logger("wakeword.detector")


class WakeWordDetector:

    def __init__(
        self,
        model_name: str = config.wake_model,
        threshold: float = config.wake_threshold,
        cooldown: float = config.wake_cooldown,
        model_factory=None,
        clock=None,
        confirmation_frames: int | None = None
    ):

        if not model_name.strip():
            raise ValueError("Model name cannot be empty.")

        if not 0.0 < threshold <= 1.0:
            raise ValueError("Invalid detection threshold.")

        if not 0.0 <= cooldown <= 60.0:
            raise ValueError("Invalid cooldown duration.")

        if confirmation_frames is None:
            confirmation_frames = config.wake_confirmation_frames

        if type(confirmation_frames) is not int or not 1 <= confirmation_frames <= 10:
            raise ValueError("Invalid confirmation frames.")

        self.confirmation_frames = confirmation_frames
        self._consecutive = 0
        self.model_name = model_name
        self.threshold = threshold
        self.cooldown = cooldown

        self._model = None
        self._model_factory = model_factory

        self._clock = (
            clock if clock is not None
            else monotonic
        )

        self._last_detection = float("-inf")
        self._previous_sequence = None

        self._processed_chunks = 0
        self._total_detections = 0
        self._suppressed_detections = 0
        self._discontinuities = 0
        self._total_inference_time = 0.0

    @property
    def is_loaded(self) -> bool:

        return self._model is not None

    def load_model(self):

        if self.is_loaded:
            return self._model

        try:

            if self._model_factory is None:

                from openwakeword.model import Model

                factory = Model

            else:

                factory = self._model_factory

            self._model = factory(
                wakeword_models=[self.model_name],
                inference_framework="onnx"
            )

            logger.info(
                "Wake word model loaded: %s",
                self.model_name
            )

            return self._model

        except Exception as error:

            self._model = None

            logger.error(
                "Wake word model loading failed: %s",
                type(error).__name__
            )

            raise WakeWordModelError(
                "Unable to initialize wake word model."
            ) from error

    @staticmethod
    def validate_chunk(chunk: AudioChunk) -> None:

        if not isinstance(chunk, AudioChunk):

            raise WakeWordDetectionError(
                "Invalid audio chunk."
            )

        if chunk.sample_rate != 16000:

            raise WakeWordDetectionError(
                "Wake word detection requires 16 kHz audio."
            )

        if chunk.samples.ndim != 1:

            raise WakeWordDetectionError(
                "Audio must be mono."
            )

        if chunk.samples.dtype != np.int16:

            raise WakeWordDetectionError(
                "Audio must use Int16 samples."
            )

        if chunk.frame_count != 1280:

            raise WakeWordDetectionError(
                "Audio chunk must contain 1280 samples."
            )

    def reset(self) -> None:

        self._consecutive = 0

        self._previous_sequence = None

        if self.is_loaded:

            try:

                self._model.reset()

            except Exception as error:

                raise WakeWordDetectionError(
                    "Unable to reset wake word model."
                ) from error

    def predict(
        self,
        chunk: AudioChunk
    ) -> WakeWordResult:

        try:
            self.validate_chunk(chunk)
        except WakeWordDetectionError:
            self._consecutive = 0
            self._previous_sequence = None
            self._model = None
            raise

        model = self.load_model()

        discontinuity = (
            self._previous_sequence is not None
            and chunk.sequence
            != self._previous_sequence + 1
        )

        if discontinuity:

            self.reset()

            self._discontinuities += 1

            logger.warning(
                "Audio discontinuity detected."
            )

        self._previous_sequence = chunk.sequence

        try:

            start = perf_counter()

            predictions = model.predict(
                chunk.samples
            )

            inference_time = (
                perf_counter() - start
            )

            if not predictions:

                raise ValueError(
                    "Model returned no predictions."
                )

            # Only one wake word model is configured.
            name, raw_score = max(
                predictions.items(),
                key=lambda item: float(item[1])
            )

            score = float(raw_score)

            if not np.isfinite(score):

                raise ValueError(
                    "Non-finite prediction score."
                )

            if not 0.0 <= score <= 1.0:

                raise ValueError(
                    "Prediction score outside valid range."
                )

        except Exception as error:

            self._previous_sequence = None

            self._consecutive = 0

            # Discard potentially inconsistent model state.
            self._model = None

            raise WakeWordDetectionError(
                "Wake word inference failed."
            ) from error

        current_time = self._clock()

        cooldown_active = (
            current_time - self._last_detection
            < self.cooldown
        )

        if cooldown_active or score < self.threshold:
            self._consecutive = 0
        else:
            self._consecutive += 1

        detected = self._consecutive >= self.confirmation_frames

        self._processed_chunks += 1

        self._total_inference_time += inference_time

        if detected:

            self._consecutive = 0

            self._last_detection = current_time
            self._total_detections += 1

            logger.info(
                "Wake word detected | Score: %.3f",
                score
            )

        elif cooldown_active and score >= self.threshold:

            self._suppressed_detections += 1

        return WakeWordResult(
            model_name=name,
            score=score,
            detected=detected,
            timestamp=current_time,
            inference_time=inference_time,
            cooldown_active=cooldown_active,
            discontinuity=discontinuity
        )

    def get_statistics(self) -> WakeWordStatistics:

        average = (
            self._total_inference_time
            / self._processed_chunks
            if self._processed_chunks > 0
            else 0.0
        )

        return WakeWordStatistics(
            processed_chunks=self._processed_chunks,
            total_detections=self._total_detections,
            suppressed_detections=(
                self._suppressed_detections
            ),
            discontinuities=self._discontinuities,
            average_inference_time=average
        )

    def close(self) -> None:

        try:

            self.reset()

        finally:

            self._model = None
