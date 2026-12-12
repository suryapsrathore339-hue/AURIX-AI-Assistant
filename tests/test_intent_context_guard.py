
import pytest

from aurix.intelligence.guard import inspect_context


@pytest.mark.parametrize(
    "text",
    [
        "what is my current battery level",
        "how busy is my processor",
        "show available RAM",
        "how much disk space remains",
        "tell me the computer specifications",
        "how long has my laptop been running",
        "what time is it",
        "what is today's date",
        "good evening AURIX",
        "what is your name",
        "what tasks can you perform",
        "show your current version",
        "laptop mein kitna charge hai",
        "processor par kitna load hai",
        "kitni memory khaali hai",
        "drive mein kitni jagah hai",
        "अभी कितने बजे हैं",
        "बैटरी कितनी बची है",
        "आपकी पहचान क्या है",
        "आज की तारीख बताओ",
    ],
)
def test_context_allows_supported_commands(text):

    result = inspect_context(text)

    assert result.allowed, (
        f"Unexpected rejection: {result.reason}"
    )


@pytest.mark.parametrize(
    "text",
    [
        "what is the price of a processor",
        "how expensive is a new battery",
        "I want to buy additional RAM",
        "battery ki keemat batao",
        "SSD ka kharcha kitna hai",
        "नई बैटरी का दाम बताओ",
        "प्रोसेसर की कीमत क्या है",
        "how does a processor work",
        "CPU kaise kaam karta hai",
        "रैम कैसे काम करती है",
        "show the weather forecast",
        "will it rain tomorrow",
        "aaj mausam kaisa hai",
        "kal baarish hogi kya",
        "आज बारिश होगी क्या",
        "delete all my files",
        "restart my laptop",
        "do not check my battery",
        "CPU aur RAM dono batao",
        "बैटरी मत बताओ",
    ],
)
def test_context_rejects_unsupported_commands(text):

    result = inspect_context(text)

    assert not result.allowed, (
        f"Unexpected acceptance: {text}"
    )


@pytest.mark.parametrize(
    "text,expected_reason",
    [
        (
            "what is the price of RAM",
            "commercial_request",
        ),
        (
            "how does a processor work",
            "explanation_request",
        ),
        (
            "show today's weather",
            "weather_request",
        ),
    ],
)
def test_context_rejection_reason(
    text,
    expected_reason,
):

    result = inspect_context(text)

    assert result.reason == expected_reason
