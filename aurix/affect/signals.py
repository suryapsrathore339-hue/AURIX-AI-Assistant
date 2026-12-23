"""Bounded lexical baseline; never invokes models, tools or persistent memory.

Cues identify text patterns, not psychological states. Explicit means a
self-report phrase matched, not that an emotion was objectively verified.
"""
import re
import unicodedata
from .models import AffectResult

MAX_INPUT_CHARS = 4096
MAX_WORDS = 512

# The phrases are intentionally specific to first-person or situational
# expressions. Neither bare keywords nor technical status trigger a category.
# Each entry: stable rule ID, category, evidence, aliases.
_RULES = (
    ("happy.self", "happiness", "explicit", (
        "i am happy", "i feel happy", "i m happy", "i am so happy",
        "main khush hoon", "mai khush hu", "mein khush hoon",
        "main bahut khush hoon", "mujhe khushi hai", "मैं खुश हूँ",
        "मैं बहुत खुश हूँ", "मुझे खुशी है")),
    ("happy.progress", "happiness", "situational", (
        "my code finally works", "finally my code is working",
        "mera code chal gaya", "mera code finally chal gaya", "मेरा कोड चल गया")),
    ("excited.self", "excitement", "explicit", (
        "i am excited", "i m excited", "i feel excited", "i am so excited",
        "main excited hoon", "mai excited hu", "main bahut excited hoon",
        "मैं उत्साहित हूँ", "मैं बहुत उत्साहित हूँ")),
    ("excited.event", "excitement", "situational", (
        "i got selected", "i got the internship", "mera selection ho gaya",
        "मेरा चयन हो गया", "मुझे इंटर्नशिप मिल गई")),
    ("frustrated.self", "frustration", "explicit", (
        "i am frustrated", "i m frustrated", "i feel frustrated",
        "i am so frustrated", "main frustrated hoon", "mai frustrated hu",
        "mujhe frustration ho rahi hai")),
    ("frustrated.work", "frustration", "situational", (
        "this code is driving me crazy", "i keep getting the same error",
        "baar baar wahi error aa raha hai", "bar bar wahi error aa raha hai",
        "बार बार वही गलती हो रही है")),
    ("disappointed.self", "disappointment", "explicit", (
        "i am disappointed", "i m disappointed", "i feel disappointed",
        "main disappointed hoon", "mai disappointed hu",
        "मुझे निराशा हुई है", "मैं निराश हूँ")),
    ("disappointed.goal", "disappointment", "situational", (
        "my target was not achieved", "i missed my target",
        "i did not reach my goal", "mera target complete nahi hua",
        "target complete nahi hua", "target achieve nahi hua",
        "aaj kuch bhi sahi nahi hua", "मेरा लक्ष्य पूरा नहीं हुआ")),
    ("sad.self", "sadness", "explicit", (
        "i am sad", "i m sad", "i feel sad", "i feel low",
        "main udaas hoon", "mai udaas hu", "mera mann udaas hai",
        "मैं उदास हूँ", "मेरा मन उदास है")),
    ("worried.self", "anxiety", "explicit", (
        "i am worried", "i m worried", "i feel anxious", "i am anxious",
        "i am nervous", "i m nervous", "mujhe chinta ho rahi hai",
        "mujhe tension ho rahi hai", "main ghabra raha hoon",
        "मुझे चिंता हो रही है", "मैं घबरा रहा हूँ")),
    ("worried.exam", "anxiety", "situational", (
        "i have an exam tomorrow and haven t prepared",
        "kal exam hai aur preparation nahi hui",
        "kal exam hai aur kuch nahi padha",
        "कल परीक्षा है और तैयारी नहीं हुई")),
    ("angry.self", "anger", "explicit", (
        "i am angry", "i m angry", "i feel angry", "i am furious",
        "mujhe gussa aa raha hai", "main gusse mein hoon",
        "मुझे गुस्सा आ रहा है", "मैं गुस्से में हूँ")),
    ("confused.self", "confusion", "explicit", (
        "i am confused", "i m confused", "i feel confused",
        "main confused hoon", "mai confused hu", "main samajh nahi pa raha",
        "mujhe samajh nahi aa raha", "मुझे समझ नहीं आ रहा",
        "मैं उलझन में हूँ")),
    ("unsure.self", "uncertainty", "explicit", (
        "i am not sure", "i m not sure", "i am unsure",
        "i am not certain", "mujhe pakka nahi pata", "main sure nahi hoon",
        "मुझे पक्का नहीं पता", "मैं निश्चित नहीं हूँ")),
)
_SARCASM = (
    "great another error", "just what i needed another error",
    "wah ek aur error", "वाह एक और गलती",
)
_META = (
    "translate ", "define ", "what does ", "what is the meaning of ",
    "example of ", "classify ", "detect emotion ", "write a sentence ",
    "explain the phrase ", "he said ", "she said ", "they said ",
    "my friend said ", "mere dost ne kaha ", "अनुवाद ",
    "do i sound ", "am i ", "what if ", "if ", "suppose ", "imagine ",
    "agar ", "यदि ", "अगर ",
)
# Only lexical negation close to an explicit matched phrase is considered.
# Situational aliases deliberately include their own negation.
_POST_NEG = re.compile(r"^(?:\s+(?:i|am|m|hoon|hu|hun|हूँ|हूं|है|bilkul|at|all|really|actually)){0,3}\s+(?:not|never|nahi|nahin|nhi|नहीं|नही)(?:\s|$)")
_PRE_NEG = re.compile(r"(?:^|\s)(?:not|never|nahi|nahin|nhi|नहीं|नही)\s+(?:(?:really|actually|quite|very)\s+)?$")

def _normalize(text: str) -> str:
    # Preserve Unicode letters and combining marks (essential for Hindi).
    return " ".join("".join(
        c if unicodedata.category(c)[0] in ("L", "M", "N") else " "
        for c in unicodedata.normalize("NFKC", text).casefold()
    ).split())

def _pattern(aliases):
    return re.compile(r"(?<!\S)(?:" + "|".join(
        re.escape(_normalize(a)) for a in sorted(aliases, key=len, reverse=True)
    ) + r")(?!\S)")

_COMPILED = tuple((rid, category, evidence, _pattern(aliases))
                  for rid, category, evidence, aliases in _RULES)
_SARCASM_PATTERN = _pattern(_SARCASM)

def infer_affect(text: str) -> AffectResult:
    """Return a conservative signal estimate for one user turn.

    No text is retained; only static rule IDs appear in the result.
    Unknown, oversized, quoted/metalinguistic and conflicting cases abstain.
    """
    if type(text) is not str or len(text) > MAX_INPUT_CHARS:
        return AffectResult("uncertainty", "ambiguous")
    if not text.strip():
        return AffectResult()
    # Avoid attributing quoted text to the speaker. Apostrophes inside
    # English contractions are supported by normalization.
    if any(ch in text for ch in ('"', '“', '”', '‘', '’', '`')) or (
            re.search(r"(^|\s)'[^']+'($|\s|[.!?])", text) is not None):
        # Curly apostrophe within contractions is not a quotation.
        unquoted = re.sub(r"(?<=\w)’(?=\w)", "'", text)
        if any(ch in unquoted for ch in ('"', '“', '”', '‘', '’', '`')) or re.search(r"(^|\s)'[^']+'($|\s|[.!?])", unquoted):
            return AffectResult("uncertainty", "ambiguous")
    normalized = _normalize(text)
    if len(normalized.split()) > MAX_WORDS:
        return AffectResult("uncertainty", "ambiguous")
    if any(normalized.startswith(p) for p in _META):
        return AffectResult("uncertainty", "ambiguous")
    sarcasm = bool(_SARCASM_PATTERN.search(normalized))
    matches = []
    for rid, category, evidence, pattern in _COMPILED:
        for match in pattern.finditer(normalized):
            before, after = normalized[:match.start()], normalized[match.end():]
            if evidence == "explicit" and (
                _PRE_NEG.search(before) or _POST_NEG.match(after)
            ):
                continue
            # Reported speech, hypotheticals and questions are not self-report.
            if re.search(r"(?:^|\s)(?:said|says|if|imagine|suppose|pretend|whether|agar|यदि|अगर|don t think|do not think|not sure if)\s*$", before):
                continue
            matches.append((rid, category, evidence))
            break
    if not matches:
        return AffectResult("uncertainty", "ambiguous", (), True) if sarcasm else AffectResult()
    cues = tuple(rid for rid, _, _ in matches)
    categories = {category for _, category, _ in matches}
    if len(categories) != 1 or sarcasm:
        return AffectResult("uncertainty", "ambiguous", cues, sarcasm)
    evidence = "explicit" if any(item[2] == "explicit" for item in matches) else "situational"
    return AffectResult(next(iter(categories)), evidence, cues)
