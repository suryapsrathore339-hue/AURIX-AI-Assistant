from pathlib import Path
import wave

import numpy as np

from aurix.audio.processor import AudioProcessor
from aurix.audio.recorder import AudioRecording
from aurix.core.exceptions import AudioError


class WavFileManager:

    @staticmethod
    def float32_to_int16(
        samples: np.ndarray
    ) -> np.ndarray:

        audio = AudioProcessor.validate_audio(samples)

        audio = np.clip(audio, -1.0, 1.0)

        return np.clip(
            np.rint(audio * 32768),
            -32768,
            32767
        ).astype("<i2")

    @staticmethod
    def int16_to_float32(
        samples: np.ndarray
    ) -> np.ndarray:

        return (
            samples.astype(np.float32) / 32768
        )

    @staticmethod
    def save(
        recording: AudioRecording,
        path: str | Path
    ) -> Path:

        path = Path(path)

        if path.suffix.lower() != ".wav":
            raise ValueError(
                "File must have a .wav extension."
            )

        if recording.channels != 1:
            raise ValueError(
                "Only mono audio is supported."
            )

        if recording.sample_rate <= 0:
            raise ValueError(
                "Invalid sample rate."
            )

        pcm = WavFileManager.float32_to_int16(
            recording.samples
        )

        try:

            path.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            with path.open("xb") as file:

                with wave.open(file, "wb") as wav_file:

                    wav_file.setnchannels(1)
                    wav_file.setsampwidth(2)

                    wav_file.setframerate(
                        recording.sample_rate
                    )

                    wav_file.writeframes(
                        pcm.tobytes()
                    )

            return path

        except (OSError, wave.Error) as error:

            raise AudioError(
                "Unable to save WAV recording."
            ) from error

    @staticmethod
    def load(
        path: str | Path
    ) -> AudioRecording:

        path = Path(path)

        try:

            with wave.open(str(path), "rb") as wav_file:

                channels = wav_file.getnchannels()
                sample_width = wav_file.getsampwidth()
                sample_rate = wav_file.getframerate()

                if channels != 1:
                    raise AudioError(
                        "Only mono WAV files are supported."
                    )

                if sample_width != 2:
                    raise AudioError(
                        "Only 16-bit PCM is supported."
                    )

                frame_count = wav_file.getnframes()

                if not 0 < frame_count <= sample_rate * 60:
                    raise AudioError(
                        "Invalid or oversized WAV recording."
                    )

                raw_audio = wav_file.readframes(
                    frame_count
                )

                if len(raw_audio) != frame_count * 2:
                    raise AudioError(
                        "Incomplete WAV audio data."
                    )

            pcm = np.frombuffer(
                raw_audio,
                dtype="<i2"
            )

            samples = WavFileManager.int16_to_float32(
                pcm
            )

            samples.setflags(write=False)

            return AudioRecording(
                samples=samples,
                sample_rate=sample_rate,
                channels=channels
            )

        except (OSError, wave.Error, EOFError) as error:

            raise AudioError(
                "Unable to load WAV recording."
            ) from error