from time import perf_counter
import os
from typing import Callable, Any

from aurix.config import config

from aurix.audio.recorder import AudioRecording
from aurix.audio.processor import AudioProcessor
from aurix.audio.resampler import AudioResampler
from aurix.audio.silence import SilenceDetector

from aurix.speech.models import TranscriptionResult

from aurix.core.exceptions import (
    SpeechModelLoadError,
    TranscriptionError
)

from aurix.core.logger import get_logger


logger = get_logger("speech.recognizer")


class SpeechRecognitionEngine:

    def __init__(
        self,
        model_name: str | None = None,
        device: str = config.speech_device,
        threads: int = config.speech_threads,
        model_loader: Callable[..., Any] | None = None
    ):

        self.model_name = model_name or os.getenv("AURIX_SPEECH_MODEL", config.speech_model)
        self.device = device
        self.threads = threads

        self._model = None
        self._model_loader = model_loader

        self.processor = AudioProcessor()
        self.resampler = AudioResampler()
        self.detector = SilenceDetector()

    @property
    def is_loaded(self) -> bool:

        return self._model is not None

    def load_model(self) -> None:

        if self.is_loaded:
            return

        try:

            logger.info(
                "Loading speech model: %s",
                self.model_name
            )

            if self._model_loader is None:

                import torch
                import whisper

                torch.set_num_threads(self.threads)

                loader = whisper.load_model

            else:

                loader = self._model_loader

            self._model = loader(
                self.model_name,
                device=self.device
            )

            logger.info(
                "Speech model loaded successfully."
            )

        except Exception as error:

            logger.error(
                "Model loading failed: %s",
                type(error).__name__
            )

            raise SpeechModelLoadError(
                "Unable to load speech recognition model."
            ) from error

    def transcribe(
        self,
        recording: AudioRecording,
        language: str | None = None
    ) -> TranscriptionResult:

        processed = self.resampler.resample_recording(
            recording,
            target_rate=config.speech_sample_rate
        )

        audio = self.processor.remove_dc_offset(
            processed.samples
        )

        silence = self.detector.analyse(
            audio,
            processed.sample_rate
        )

        if silence.is_silent:

            return TranscriptionResult(
                text="",
                language=None,
                audio_duration=recording.duration,
                inference_time=0.0,
                is_silent=True
            )

        self.load_model()

        try:

            start = perf_counter()

            options = {"temperature": 0, "beam_size": 5}
            if config.speech_context_enabled and language in (None, "en"):
                options["initial_prompt"] = (
                    "English and Hindi conversation. CPU, GPU, RAM, battery, storage, machine learning."
                )
                options.update(temperature=0, beam_size=5)

            result = self._model.transcribe(
                audio,
                language=language,
                task="transcribe",
                fp16=False,
                condition_on_previous_text=False,
                **options
            )

            elapsed = perf_counter() - start

            transcription = TranscriptionResult(
                text=result["text"].strip(),
                language=result["language"],
                audio_duration=recording.duration,
                inference_time=elapsed,
                is_silent=False
            )

            logger.info(
                "Transcription completed | "
                "Language: %s | RTF: %.3f",
                transcription.language,
                transcription.real_time_factor
            )

            return transcription

        except Exception as error:

            logger.error(
                "Transcription failed: %s",
                type(error).__name__
            )

            raise TranscriptionError(
                "Unable to transcribe audio."
            ) from error
