"""Bounded lexical speech planning; no translation, network, or memory access."""
import re
from types import MappingProxyType

# Deliberately high precision: isolated greetings and ambiguous English words
# do not trigger Hinglish detection. These cover current social templates.
_WORDS = MappingProxyType({
    "namaste":"नमस्ते", "bilkul":"बिल्कुल", "bahut":"बहुत",
    "badhiya":"बढ़िया", "chaliye":"चलिए", "bataiye":"बताइए",
    "bataiyega":"बताइएगा", "aaj":"आज", "kis":"किस", "kaam":"काम",
    "shuru":"शुरू", "karein":"करें", "main":"मैं", "madad":"मदद",
    "liye":"लिए", "hoon":"हूँ", "kya":"क्या", "hai":"है",
    "hain":"हैं", "aap":"आप", "aapka":"आपका", "aapki":"आपकी",
    "aapke":"आपके", "swagat":"स्वागत", "zarurat":"ज़रूरत",
    "jab":"जब", "ho":"हो", "apni":"अपनी", "aur":"और",
    "kijiye":"कीजिए", "karenge":"करेंगे", "karte":"करते",
    "behtar":"बेहतर", "dekhte":"देखते", "karke":"करके",
    "isse":"इसे", "dimaag":"दिमाग", "bhi":"भी",
    "lagate":"लगाते", "rakhenge":"रखेंगे", "intezar":"इंतज़ार",
    "karna":"करना", "kar":"कर", "thodi":"थोड़ी", "masti":"मस्ती",
    "lekin":"लेकिन", "nahi":"नहीं", "pehle":"पहले",
    "baad":"बाद", "mein":"में", "chhoti":"छोटी", "banti":"बनती",
    "toh":"तो", "achha":"अच्छा", "agli":"अगली",
    "taiyaar":"तैयार", "shabaash":"शाबाश", "agla":"अगला",
    "kadam":"कदम", "kaise":"कैसे", "kaisi":"कैसी",
    "shukriya":"शुक्रिया", "lijiye":"लीजिए", "par":"पर",
    "se":"से", "ke":"के", "ko":"को", "ka":"का", "ki":"की",
    "si":"सी", "kam":"कम", "ek":"एक",
})
_WEAK = frozenset(("main","ho","par","se","ke","ko","ka","ki","si",
                   "kam","ek","kis","jab","aur","namaste","hai","hain","kar"))
_STRONG = frozenset(_WORDS) - _WEAK
_DEVANAGARI = re.compile(r"[\u0900-\u097f]")
# Process plain, detached words only. Paths, URLs, identifiers, email,
# inline code and mixed-case product names remain unchanged.
_CHUNK = re.compile(r"```[\s\S]*?```|`[^`]*`|\S+")
_PLAIN = re.compile(r"([(\"'“‘]*)([A-Za-z]+)([.,!?;:)\"'”’]*)\Z")
_MAX_INPUT = 12000


def _word(chunk):
    match = _PLAIN.fullmatch(chunk)
    if not match:
        return None
    word = match[2]
    if not (word.islower() or (word[0].isupper() and word[1:].islower())):
        return None
    return match


def detect_language(text: str) -> str:
    """Return en, hi or hinglish. Unknown/ambiguous Roman text remains en."""
    if not isinstance(text, str) or len(text) > _MAX_INPUT:
        return "en"
    if _DEVANAGARI.search(text):
        return "hi"
    seen = set()
    possessive = False
    copula = False
    for token in _CHUNK.finditer(text):
        match = _word(token[0])
        if match:
            word = match[2].lower()
            # A possessive/pronoun plus a Hindi copula is a grammatical
            # signal even when English technical words occupy the middle.
            if word in {"aap", "aapka", "aapki", "aapke"}:
                possessive = True
            if word in {"hai", "hain", "hoon"}:
                copula = True
            if possessive and copula:
                return "hinglish"
            if word in _STRONG:
                seen.add(word)
                if len(seen) >= 2:
                    return "hinglish"
    return "en"


def normalize_hinglish(text: str) -> str:
    """Transliterate known Roman Hindi words only; leave other spans intact."""
    if not isinstance(text, str) or len(text) > _MAX_INPUT:
        return text

    def replace(token):
        match = _word(token[0])
        if not match:
            return token[0]
        key = match[2].lower()
        if key == "main" and not re.match(r"\s+(?:madad|ready|hoon)\b", text[token.end():], re.I):
            return token[0]
        word = _WORDS.get(key)
        return match[1] + word + match[3] if word else token[0]

    return _CHUNK.sub(replace, text)
