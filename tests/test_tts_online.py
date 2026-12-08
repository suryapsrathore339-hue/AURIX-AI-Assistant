import pytest

from pathlib import Path
from unittest.mock import Mock

from aurix.config import config
from aurix.tts.online import OnlineTTS

from aurix.core.exceptions import (
    SpeechSynthesisError
)


def test_select_english_voice():

    assert (
        OnlineTTS.select_voice("en")
        == config.tts_english_voice
    )


def test_select_hindi_voice():

    assert (
        OnlineTTS.select_voice("hi")
        == config.tts_hindi_voice
    )


def test_validate_text():

    assert (
        OnlineTTS.validate_text("  Hello Sir  ")
        == "Hello Sir"
    )


def test_reject_empty_text():

    with pytest.raises(SpeechSynthesisError):

        OnlineTTS.validate_text("   ")


def test_reject_non_string():

    with pytest.raises(SpeechSynthesisError):

        OnlineTTS.validate_text(123)


def test_reject_long_text():

    text = "a" * (
        config.tts_max_text_length + 1
    )

    with pytest.raises(SpeechSynthesisError):

        OnlineTTS.validate_text(text)


def test_successful_speech(monkeypatch):

    player = Mock()

    player.play.return_value = 2.0

    engine = OnlineTTS(player=player)

    async def fake_synthesize(
        text,
        settings,
        output
    ):

        Path(output).write_bytes(
            b"mock audio data"
        )

    monkeypatch.setattr(
        engine,
        "synthesize",
        fake_synthesize
    )

    result = engine.speak("Hello Sir")

    assert result.backend == "edge-tts"

    assert result.playback_time == 2.0

    assert result.audio_size > 0

    player.play.assert_called_once()

    audio_path = player.play.call_args.args[0]

    assert not audio_path.exists()


def test_missing_generated_audio(monkeypatch):

    engine = OnlineTTS(player=Mock())

    async def fake_synthesize(
        text,
        settings,
        output
    ):

        pass

    monkeypatch.setattr(
        engine,
        "synthesize",
        fake_synthesize
    )

    with pytest.raises(SpeechSynthesisError):

        engine.speak("Hello Sir")