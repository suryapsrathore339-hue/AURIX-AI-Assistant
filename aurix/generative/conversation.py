"""Conservative, typed-only advisory fallback. Never execute generated text."""
import re
import unicodedata

from aurix.generative.models import GenerationResult
from aurix.handlers.response_types import GeneratedResponse, LocalSpeechResponse

HELP = ("Local AI (typed, opt-in, advisory): ask a general question, "
        "or /ask QUESTION. No tool execution or automatic memory access.")
UNAVAILABLE = "Sir, my local reasoning model is unavailable. Native commands are still available."
_INCOMPLETE = "Sir, the local model did not finish its answer. Try a shorter question."
# Advisory routing policy, not a general-purpose security classifier.
# The provider has no tools, regardless of the classification.
_ACTION = re.compile(
    r"\b(?:delete|remove|shutdown|shut down|restart|reboot|format|uninstall|"
    r"open|launch|install|send|download|upload|execute|run|powershell|cmd\.exe|"
    r"copy|move|rename|create folder|mute|unmute|lock computer|sleep computer|"
    r"set volume|set brightness|increase volume|decrease volume|"
    r"increase brightness|decrease brightness|kholo|hatao|bhejo|band karo)\b"
    r"|खोलो|हटाओ|भेजो|बंद करो", re.I)
_PRIVATE = re.compile(
    r"\b(?:password|passcode|api[ _-]?key|secret|token|otp|remember|recall|forget|"
    r"show memories|search memories|memory status|personal context|profile|"
    r"update memory|my files|my documents|my browsing history)\b", re.I)
_CURRENT = re.compile(
    r"\b(?:weather|forecast|latest|current price|today's news|my battery|"
    r"my cpu|my ram|my disk|my processor|my gpu|my laptop|my computer|"
    r"my memory|my system|my storage|my device|my volume|my brightness|"
    r"what time|what date|battery level|top processes)\b"
    r"|\bmy (?:current |available |remaining )?(?:cpu|ram|disk|processor|gpu|battery|storage|memory|volume|brightness)\b", re.I)
_QUESTION = re.compile(
    r"^(?:explain\b|define\b|what (?:is|are)\b|how (?:does|do|can|should)\b|"
    r"why\b|compare\b|teach me\b|help me (?:understand|learn|review|evaluate|plan)\b|"
    r"tell me about\b|difference between\b|"
    r"i (?:feel|am feeling|am struggling|missed|failed|could not|couldn't)\b|"
    r"(?:yaar[, ]+)?aaj\b|(?:mujhe|main)\b)|"
    r"(?:kya hota hai|kya hai|kaise kaam kar(?:ta|ti|te) hai|samjhao|samjhaao)\b|"
    r"क्या है|समझाओ|कैसे काम", re.I)
_ELIGIBLE_REASONS = frozenset((
    "unrecognized_request", "educational_request", "explanation_request",
    "problem_statement", "negated_request",
))


def _valid(text):
    return (type(text) is str and 1 <= len(text) <= 500 and bool(text.strip())
            and not any(unicodedata.category(c).startswith("C") or
                        (c.isspace() and c != " ") for c in text))


def _blocked(text):
    return (bool(_ACTION.search(text) or _PRIVATE.search(text) or _CURRENT.search(text))
            or any(c in text for c in ";|&<>")
            or text.startswith(("/", "\\")))


def explicit_query(text):
    """Return (is_explicit, question_or_None); malformed requests fail closed."""
    if type(text) is not str or not re.match(r"^/ask(?:\s|$)", text.strip(), re.I):
        return False, None
    if not _valid(text):
        return True, None
    query = text.strip()[4:].strip()
    return True, query if query and not _blocked(query) else None


def eligible_query(text, reason):
    if reason not in _ELIGIBLE_REASONS or not _valid(text):
        return False
    candidate = text.strip()
    return not _blocked(candidate) and bool(_QUESTION.search(candidate))


def select_language(text, preference="english"):
    # Explicit language instructions take precedence over stored enum.
    if re.search(r"\b(?:hinglish (?:mein|me)|in hinglish|roman[- ]script)\b", text, re.I):
        return "hinglish"
    if re.search(r"\b(?:in hindi|hindi (?:mein|me)|devanagari)\b", text, re.I):
        return "hi"
    if re.search(r"\b(?:in english|english (?:mein|me))\b", text, re.I):
        return "en"
    if re.search(r"[\u0900-\u097f]", text):
        return "hi"
    if re.search(r"\b(?:kya|kaise|samjhao|aaj|mujhe|yaar|nahi|mera|meri)\b", text, re.I):
        return "hinglish"
    return {"english": "en", "hindi": "hi", "hinglish": "hinglish"}.get(preference, "en")


class GenerativeConversation:
    def __init__(self, provider=None):
        self._provider = provider

    def answer(self, text, *, personalization=None):
        if not _valid(text) or _blocked(text.strip()):
            return LocalSpeechResponse("Sir, that request is outside local advisory mode.")
        preference = "english"
        # Read only validated language enum; no memory values, context,
        # system snapshot, history, or tools are supplied to the model.
        if personalization is not None:
            try:
                if personalization.enabled:
                    snapshot = personalization.profile.snapshot(typed=True)
                    if snapshot.status == "completed":
                        language = snapshot.profile.language
                        if type(language) is str and language in ("english", "hindi", "hinglish"):
                            preference = language
            except Exception:
                pass
        try:
            if self._provider is None:
                from aurix.generative import OllamaProvider
                self._provider = OllamaProvider()
            result = self._provider.generate(text, language=select_language(text, preference))
            if not isinstance(result, GenerationResult):
                return LocalSpeechResponse(UNAVAILABLE)
            if result.status == "incomplete":
                return LocalSpeechResponse(_INCOMPLETE)
            if (result.status != "completed" or type(result.text) is not str
                    or not result.text.strip() or len(result.text) > 16000
                    or any(not c.isprintable() and c not in "\n\r\t" for c in result.text)):
                return LocalSpeechResponse(UNAVAILABLE)
            return GeneratedResponse(result.text.strip())
        except Exception:
            # Do not expose transport exceptions or log prompt contents.
            return LocalSpeechResponse(UNAVAILABLE)
