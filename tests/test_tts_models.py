import pytest

from dataclasses import FrozenInstanceError

from aurix.tts.models import (
    VoiceSettings,
    SpeechResult
)

from aurix.core.exceptions import (
    VoiceConfigurationError
)


def test_default_voice():

    settings = VoiceSettings()

    assert settings.voice == "en-IN-NeerjaNeural"


def test_formatted_rate():

    settings = VoiceSettings(rate=-10)

    assert settings.formatted_rate == "-10%"


def test_formatted_pitch():

    settings = VoiceSettings(pitch=5)

    assert settings.formatted_pitch == "+5Hz"


def test_formatted_volume():

    settings = VoiceSettings(volume=0)

    assert settings.formatted_volume == "+0%"


def test_invalid_voice_settings():

    invalid_settings = [
        {"voice": ""},
        {"rate": 100},
        {"pitch": 100},
        {"volume": -150}
    ]

    for kwargs in invalid_settings:

        with pytest.raises(VoiceConfigurationError):

            VoiceSettings(**kwargs)


def test_frozen_voice_settings():

    settings = VoiceSettings()

    with pytest.raises(FrozenInstanceError):

        settings.rate = 10


def test_speech_result_total_time():

    result = SpeechResult(
        backend="edge-tts",
        voice="Neerja",
        language="en",
        synthesis_time=1.5,
        playback_time=3.5,
        audio_size=10000
    )

    assert result.total_time == 5.0