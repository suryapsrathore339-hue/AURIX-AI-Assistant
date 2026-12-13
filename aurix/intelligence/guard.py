
"""Deterministic linguistic guards for AURIX intent routing."""

import re
from dataclasses import dataclass

from aurix.intelligence.text_utils import normalize_text


@dataclass(frozen=True)
class GuardResult:
    allowed: bool
    reason: str = ""


NEGATION_PATTERN = re.compile(
    r"(?<!\w)(?:"
    r"do not|don't|dont|never|not|"
    r"stop checking|"
    r"mat|nahi|nahin|"
    r"मत|नहीं|नही"
    r")(?!\w)"
)


UNSUPPORTED_ACTION_PATTERN = re.compile(
    r"(?<!\w)(?:"
    r"delete|remove|shutdown|shut down|"
    r"restart|reboot|format|uninstall|"
    r"open|launch|install|"
    r"send|download|upload|"
    r"band karo|hatao|kholo|bhejo|"
    r"हटाओ|बंद करो|खोलो|भेजो"
    r")(?!\w)"
)


EDUCATIONAL_PATTERN = re.compile(
    r"(?<!\w)(?:"
    r"explain|define|meaning of|"
    r"write an article|write an essay|"
    r"learning about|"
    r"concept of|concept samjhao|"
    r"article likho|"
    r"समझाओ|लेख लिखो|सिद्धांत"
    r")(?!\w)"
)


PROBLEM_PATTERN = re.compile(
    r"(?<!\w)(?:"
    r"damaged|broken|faulty|"
    r"not working|malfunctioning|"
    r"kharab|toot gaya|"
    r"खराब|टूट गया"
    r")(?!\w)"
)


SYSTEM_TOPICS = {
    "system.cpu": (
        "cpu",
        "processor",
        "सीपीयू",
        "प्रोसेसर",
    ),

    "system.ram": (
        "ram",
        "memory",
        "रैम",
        "मेमोरी",
    ),

    "system.battery": (
        "battery",
        "बैटरी",
    ),

    "system.disk": (
        "disk",
        "storage",
        "डिस्क",
        "स्टोरेज",
    ),

    "system.uptime": (
        "uptime",
        "running time",
        "अपटाइम",
    ),
}


def contains_phrase(text: str, phrase: str) -> bool:
    """Match a phrase without splitting Hindi combining marks."""

    pattern = (
        r"(?<!\w)"
        + re.escape(phrase)
        + r"(?!\w)"
    )

    return re.search(pattern, text) is not None


def detect_system_topics(text: str) -> set[str]:
    """Identify distinct system topics in a command."""

    detected = set()

    for intent, phrases in SYSTEM_TOPICS.items():

        if any(
            contains_phrase(text, phrase)
            for phrase in phrases
        ):
            detected.add(intent)

    return detected


def inspect_command(text: str) -> GuardResult:
    """Reject suspicious or unsupported command structures."""

    if not isinstance(text, str):
        return GuardResult(False, "invalid_input")

    if len(text) > 500:
        return GuardResult(False, "input_too_long")

    normalized = normalize_text(text)

    if not normalized:
        return GuardResult(False, "empty_input")

    if NEGATION_PATTERN.search(normalized):
        return GuardResult(False, "negated_request")

    if UNSUPPORTED_ACTION_PATTERN.search(normalized):
        return GuardResult(False, "unsupported_action")

    if EDUCATIONAL_PATTERN.search(normalized):
        return GuardResult(False, "educational_request")

    if PROBLEM_PATTERN.search(normalized):
        return GuardResult(False, "problem_statement")

    topics = detect_system_topics(normalized)

    if len(topics) > 1:
        return GuardResult(False, "multiple_system_intents")

    return GuardResult(True, "passed")


# Extended contextual rejection rules.

COMMERCIAL_PATTERN = re.compile(
    r"(?<!\w)(?:"
    r"price|cost|pricing|expensive|"
    r"purchase|buy|buying|"
    r"how much does .+ cost|"
    r"rate kya|keemat|kimat|kharcha|"
    r"kharidna|kharidni|"
    r"दाम|कीमत|मूल्य|खर्च|"
    r"कितने की|कितनी की|खरीदना|खरीदनी"
    r")(?!\w)"
)

EXPLANATION_PATTERN = re.compile(
    r"(?<!\w)(?:"
    r"how does .+ work|"
    r"how do .+ work|"
    r"how .+ works|"
    r"kaise kaam karta hai|"
    r"kaise kaam karti hai|"
    r"kaise kaam karte hain|"
    r"कैसे काम करता है|"
    r"कैसे काम करती है|"
    r"कैसे काम करते हैं"
    r")(?!\w)"
)

WEATHER_PATTERN = re.compile(
    r"(?<!\w)(?:"
    r"weather|rain|rainfall|forecast|"
    r"baarish|barish|mausam|"
    r"बारिश|वर्षा|मौसम"
    r")(?!\w)"
)


def inspect_context(text: str) -> GuardResult:
    """Apply additional contextual rejection rules."""

    result = inspect_command(text)

    if not result.allowed:
        return result

    normalized = normalize_text(text)

    if COMMERCIAL_PATTERN.search(normalized):
        return GuardResult(
            False,
            "commercial_request",
        )

    if EXPLANATION_PATTERN.search(normalized):
        return GuardResult(
            False,
            "explanation_request",
        )

    if WEATHER_PATTERN.search(normalized):
        return GuardResult(
            False,
            "weather_request",
        )

    return GuardResult(True, "passed")
