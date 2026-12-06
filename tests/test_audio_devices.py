from unittest.mock import patch

import pytest
import sounddevice as sd

from aurix.audio.devices import (
    AudioDevice,
    AudioDeviceManager
)
from aurix.core.exceptions import AudioDeviceError


@pytest.fixture
def fake_devices():

    return [
        {
            "name": "Test Microphone",
            "max_input_channels": 2,
            "max_output_channels": 0,
            "default_samplerate": 48000
        },
        {
            "name": "Test Speaker",
            "max_input_channels": 0,
            "max_output_channels": 2,
            "default_samplerate": 44100
        }
    ]


def test_input_support():

    device = AudioDevice(
        0, "Microphone", 2, 0, 48000
    )

    assert device.supports_input is True
    assert device.supports_output is False


def test_output_support():

    device = AudioDevice(
        1, "Speaker", 0, 2, 44100
    )

    assert device.supports_output is True
    assert device.supports_input is False


def test_list_devices(fake_devices):

    with patch(
        "aurix.audio.devices.sd.query_devices",
        return_value=fake_devices
    ):

        devices = AudioDeviceManager().list_devices()

        assert len(devices) == 2


def test_list_input_devices(fake_devices):

    with patch(
        "aurix.audio.devices.sd.query_devices",
        return_value=fake_devices
    ):

        devices = (
            AudioDeviceManager().list_input_devices()
        )

        assert len(devices) == 1
        assert devices[0].name == "Test Microphone"


def test_list_output_devices(fake_devices):

    with patch(
        "aurix.audio.devices.sd.query_devices",
        return_value=fake_devices
    ):

        devices = (
            AudioDeviceManager().list_output_devices()
        )

        assert len(devices) == 1
        assert devices[0].name == "Test Speaker"


def test_device_detection_failure():

    with patch(
        "aurix.audio.devices.sd.query_devices",
        side_effect=RuntimeError("Device error")
    ):

        with pytest.raises(AudioDeviceError):

            AudioDeviceManager().list_devices()


def test_supported_sample_rate():

    with patch(
        "aurix.audio.devices.sd.check_input_settings"
    ):

        assert AudioDeviceManager().supports_sample_rate(
            0, 16000
        ) is True


def test_unsupported_sample_rate():

    with patch(
        "aurix.audio.devices.sd.check_input_settings",
        side_effect=sd.PortAudioError("Unsupported")
    ):

        assert AudioDeviceManager().supports_sample_rate(
            0, 16000
        ) is False