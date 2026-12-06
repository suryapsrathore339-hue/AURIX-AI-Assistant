from dataclasses import dataclass

import sounddevice as sd

from aurix.core.exceptions import AudioDeviceError
from aurix.core.logger import get_logger


logger = get_logger("audio.devices")


@dataclass(frozen=True)
class AudioDevice:

    index: int
    name: str
    input_channels: int
    output_channels: int
    default_sample_rate: float

    @property
    def supports_input(self) -> bool:

        return self.input_channels > 0

    @property
    def supports_output(self) -> bool:

        return self.output_channels > 0


class AudioDeviceManager:

    def list_devices(self) -> list[AudioDevice]:

        try:

            devices = sd.query_devices()

            return [
                AudioDevice(
                    index=index,
                    name=device["name"],
                    input_channels=device[
                        "max_input_channels"
                    ],
                    output_channels=device[
                        "max_output_channels"
                    ],
                    default_sample_rate=device[
                        "default_samplerate"
                    ]
                )
                for index, device in enumerate(devices)
            ]

        except Exception as error:

            logger.error(
                "Audio device detection failed: %s",
                type(error).__name__
            )

            raise AudioDeviceError(
                "Unable to detect audio devices."
            ) from error

    def list_input_devices(self) -> list[AudioDevice]:

        return [
            device
            for device in self.list_devices()
            if device.supports_input
        ]

    def list_output_devices(self) -> list[AudioDevice]:

        return [
            device
            for device in self.list_devices()
            if device.supports_output
        ]

    def get_default_input_device(self) -> AudioDevice:

        try:

            index = int(sd.default.device[0])

            if index < 0:

                raise AudioDeviceError(
                    "No default microphone available."
                )

            device = sd.query_devices(index, "input")

            return AudioDevice(
                index=index,
                name=device["name"],
                input_channels=device[
                    "max_input_channels"
                ],
                output_channels=device[
                    "max_output_channels"
                ],
                default_sample_rate=device[
                    "default_samplerate"
                ]
            )

        except AudioDeviceError:

            raise

        except Exception as error:

            logger.error(
                "Default microphone detection failed: %s",
                type(error).__name__
            )

            raise AudioDeviceError(
                "Unable to access default microphone."
            ) from error

    def supports_sample_rate(
        self,
        device_index: int,
        sample_rate: int,
        channels: int = 1
    ) -> bool:

        try:

            sd.check_input_settings(
                device=device_index,
                channels=channels,
                samplerate=sample_rate,
                dtype="float32"
            )

            return True

        except (sd.PortAudioError, ValueError):

            return False