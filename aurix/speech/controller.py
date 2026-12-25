import re
import os

from aurix.config import config

from aurix.audio.devices import AudioDeviceManager
from aurix.audio.recorder import AudioRecorder

from aurix.speech.recognizer import (
    SpeechRecognitionEngine
)

from aurix.speech.models import (
    TranscriptionResult
)


class VoiceController:

    def __init__(
        self,
        recorder: AudioRecorder | None = None,
        recognizer: SpeechRecognitionEngine | None = None
    ):

        self._recorder = recorder

        self.recognizer = (
            recognizer
            if recognizer is not None
            else SpeechRecognitionEngine()
        )

    def get_recorder(self) -> AudioRecorder:

        if self._recorder is None:

            manager = AudioDeviceManager()

            preferred = os.getenv("AURIX_DESKTOP_MICROPHONE", "")
            if preferred:
                matches = [d for d in manager.list_input_devices() if d.name == preferred]
                if len(matches) != 1:
                    from aurix.core.exceptions import AudioDeviceError
                    raise AudioDeviceError("Selected microphone unavailable or ambiguous.")
                microphone = matches[0]
            else:
                microphone = manager.get_default_input_device()

            self._recorder = AudioRecorder(
                sample_rate=int(
                    microphone.default_sample_rate
                ),
                device_index=microphone.index
            )

        return self._recorder

    def listen(
        self,
        duration: float = config.audio_duration,
        language: str | None = None
    ) -> TranscriptionResult:

        recorder = self.get_recorder()

        recording = recorder.record(duration)

        return self.recognizer.transcribe(
            recording,
            language=language
        )

    @staticmethod
    def normalize_text(text: str) -> str:

        text = text.lower().strip()

        text = re.sub(
            r"[.,!?;:।]+",
            " ",
            text
        )

        text = " ".join(text.split())

        return text