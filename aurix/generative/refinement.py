"""Small, deterministic presentation and arithmetic aids for advisory mode.

Neither helper requests tools, performs actions or changes authorization.
The progress parser is intentionally narrow and does not infer arbitrary facts.
"""
import re
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP

_NUMBERS = dict(zip(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split(),
    range(21)
))
_NUMBER = r"(?:[0-9]{1,4}|" + "|".join(_NUMBERS) + r")"
_PROGRESS = re.compile(
    r"(?:i missed my target[.!]\s*)?i planned (?P<total>" + _NUMBER +
    r") tasks? and (?:finished|completed) (?P<done>" + _NUMBER + r")[.!]?", re.I
)
_PROGRESS_HG = re.compile(
    r"maine (?P<total>[0-9]{1,4}) tasks? plan kiye aur (?P<done>[0-9]{1,4}) "
    r"(?:complete|finish) kiye[.!]?", re.I
)
_REFERENCE = re.compile(
    r"(?:i feel disappointed about that target\.\s*)?how should i review my approach[?]?|"
    r"(?:what about|how should i improve) that target[?]?|"
    r"how many tasks (?:are left|remain)[?]?", re.I
)

@dataclass(frozen=True, slots=True)
class Progress:
    planned: int
    completed: int

    @property
    def remaining(self):
        return self.planned - self.completed

    @property
    def percent(self):
        return (Decimal(self.completed) * 100 / Decimal(self.planned)).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP)

def _number(s):
    return int(s) if s.isascii() and s.isdecimal() else _NUMBERS[s.casefold()]

def parse_progress(text):
    if type(text) is not str or len(text) > 500:
        return None
    match = _PROGRESS.fullmatch(text.strip()) or _PROGRESS_HG.fullmatch(text.strip())
    if not match:
        return None
    planned, done = _number(match["total"]), _number(match["done"])
    if not 0 <= done <= planned <= 9999 or planned == 0:
        return None
    return Progress(planned, done)

def progress_hint(text, selected=()):
    result = parse_progress(text)
    origin = "current user report"
    # History must already be validated/selected by the existing prompt budget.
    # Only the latest selected USER turn and a narrow continuation are used.
    if result is None and selected and type(text) is str and _REFERENCE.fullmatch(text.strip()):
        result = parse_progress(selected[-1].question)
        origin = "previous selected user report"
    if result is None:
        return ""
    return (
        f"Arithmetic from {origin} (user-provided counts, not verified activity): "
        f"planned {result.planned}, completed {result.completed}, "
        f"remaining {result.remaining}, completion {result.percent:.2f}% "
        "(rounded to two decimal places). If relevant, use these counts exactly. "
        "Do not invent reasons for the outcome."
    )

# Only correct the undesired form of direct address at the start of the answer.
# Never replace quoted text, arbitrary names or occurrences inside explanations.
_BAD_ADDRESS = re.compile(r"\A(?:sir[ \t]+rathore|सर[ \t]+राठौर|bhai|yaar|भाई|यार)[ \t]*([,:!?।])", re.I)

def normalize_address(answer, language):
    if type(answer) is not str:
        raise ValueError("Invalid response")
    return _BAD_ADDRESS.sub(lambda m: ("सर" if language == "hi" else "Sir") + m[1],
                            answer, count=1)

# A deliberately small, read-only arithmetic route. No general-purpose
# expression evaluator, no observed activity, no persistence beyond WorkingMemory.
_COUNT_QUESTION = re.compile(
    r"(?:how many tasks (?:are left|remain)|kitne tasks (?:baaki|baki) hain)[?!.]?", re.I
)

def is_progress_question(text):
    return type(text) is str and len(text) <= 500 and bool(
        _COUNT_QUESTION.fullmatch(text.strip()))

def render_progress_reply(progress, language):
    """Render only validated counts; these are the user's report, not observations."""
    if type(progress) is not Progress or not (
        type(progress.planned) is int and type(progress.completed) is int
        and 0 <= progress.completed <= progress.planned <= 9999 and progress.planned > 0
    ):
        raise ValueError("Invalid progress")
    total, done, left = progress.planned, progress.completed, progress.remaining
    pct = format(progress.percent, "f").rstrip("0").rstrip(".")
    # Decimal quantization always yields a decimal point, so 0 -> "0".
    approximate = (done * 10000) % total != 0
    if language == "hinglish":
        percent = ("lagbhag " if approximate else "") + pct + "%"
        return (f"Aapke bataye hisaab se {total} mein se {done} tasks complete hue hain ({percent}). "
                + (f"{left} tasks baaki hain." if left else "Sabhi planned tasks complete hain."))
    if language == "hi":
        percent = ("लगभग " if approximate else "") + pct + "%"
        return (f"आपके बताए हिसाब से {total} में से {done} काम पूरे हुए हैं ({percent})। "
                + (f"{left} काम बाकी हैं।" if left else "सभी तय काम पूरे हुए हैं।"))
    percent = ("about " if approximate else "") + pct + "%"
    return (f"Based on your report, you've completed {done} of {total} tasks ({percent}). "
            + (f"{left} {'task remains' if left == 1 else 'tasks remain'}." if left else "All planned tasks are complete."))

def grounded_progress_reply(text, language, *, previous=None):
    """Exact report or count question only. Other dialogue remains generative."""
    report = parse_progress(text)
    if report is not None:
        return render_progress_reply(report, language)
    if not is_progress_question(text):
        return None
    report = parse_progress(previous)
    if report is not None:
        return render_progress_reply(report, language)
    if language == "hinglish":
        return "Aapne kitne tasks plan kiye the aur kitne complete hue?"
    if language == "hi":
        return "आपने कुल कितने काम तय किए थे और कितने पूरे हुए?"
    return "How many tasks did you plan, and how many did you complete?"
