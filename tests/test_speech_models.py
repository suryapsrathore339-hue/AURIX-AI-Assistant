import pytest

from dataclasses import FrozenInstanceError

from aurix.speech.models import TranscriptionResult


def test_real_time_factor():

    result = TranscriptionResult(
        text="Hello",
        language="en",
        audio_duration=5,
        inference_time=2
    )

    assert result.real_time_factor == pytest.approx(0.4)


def test_has_text():

    result = TranscriptionResult(
        text="Battery status",
        language="en",
        audio_duration=5,
        inference_time=2
    )

    assert result.has_text


def test_empty_text():

    result = TranscriptionResult(
        text="   ",
        language=None,
        audio_duration=5,
        inference_time=0,
        is_silent=True
    )

    assert not result.has_text


def test_realtime_status():

    result = TranscriptionResult(
        text="Hello",
        language="en",
        audio_duration=5,
        inference_time=6
    )

    assert not result.is_realtime


def test_result_is_immutable():

    result = TranscriptionResult(
        text="Hello",
        language="en",
        audio_duration=5,
        inference_time=2
    )

    with pytest.raises(FrozenInstanceError):

        result.text = "Modified"