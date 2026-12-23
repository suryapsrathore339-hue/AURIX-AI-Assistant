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
    # Conversational Roman-Hindi variants.
    "samajh":"समझ",
    "samjh":"समझ",
    "samajhna":"समझना",
    "samjhna":"समझना",
    "samjho":"समझो",
    "samjha":"समझा",
    "samjhao":"समझाओ",
    "samjhana":"समझाना",
    "samjhaana":"समझाना",
    "samjhaunga":"समझाऊँगा",
    "samjhaungi":"समझाऊँगी",
    "samajhte":"समझते",
    "samajhta":"समझता",
    "samajhti":"समझती",
    "samajhne":"समझने",
    "samjhne":"समझने",
    "samajhkar":"समझकर",
    "mujhe":"मुझे",
    "mujhko":"मुझको",
    "aapko":"आपको",
    "aapse":"आपसे",
    "aapne":"आपने",
    "yaar":"यार",
    "mera":"मेरा",
    "meri":"मेरी",
    "mere":"मेरे",
    "maine":"मैंने",
    "mai":"मैं",
    "mujhse":"मुझसे",
    "pareshan":"परेशान",
    "pareshani":"परेशानी",
    "chinta":"चिंता",
    "udaas":"उदास",
    "khush":"खुश",
    "khushi":"खुशी",
    "gussa":"गुस्सा",
    "dikkat":"दिक्कत",
    "galti":"गलती",
    "galat":"गलत",
    "sahi":"सही",
    "pata":"पता",
    "pura":"पूरा",
    "poora":"पूरा",
    "poori":"पूरी",
    "hua":"हुआ",
    "hui":"हुई",
    "hue":"हुए",
    "huaa":"हुआ",
    "hota":"होता",
    "hoti":"होती",
    "hote":"होते",
    "hona":"होना",
    "raha":"रहा",
    "rahi":"रही",
    "rahe":"रहे",
    "gaya":"गया",
    "gayi":"गई",
    "gaye":"गए",
    "jaata":"जाता",
    "jaate":"जाते",
    "jaana":"जाना",
    "jaa":"जा",
    "jao":"जाओ",
    "jaake":"जाकर",
    "karne":"करने",
    "karta":"करता",
    "karti":"करती",
    "kiya":"किया",
    "kiye":"किए",
    "karoge":"करोगे",
    "karengi":"करेंगी",
    "karunga":"करूँगा",
    "karungi":"करूँगी",
    "karega":"करेगा",
    "dunga":"दूँगा",
    "dungi":"दूँगी",
    "sakta":"सकता",
    "sakti":"सकती",
    "sakte":"सकते",
    "padh":"पढ़",
    "padha":"पढ़ा",
    "padhna":"पढ़ना",
    "padhai":"पढ़ाई",
    "batao":"बताओ",
    "batayein":"बताएँ",
    "batayen":"बताएँ",
    "bataye":"बताए",
    "bataya":"बताया",
    "bataaya":"बताया",
    "batana":"बताना",
    "bole":"बोले",
    "dekho":"देखो",
    "dekhna":"देखना",
    "dekhein":"देखें",
    "dekh":"देख",
    "soch":"सोच",
    "socho":"सोचो",
    "sochna":"सोचना",
    "thoda":"थोड़ा",
    "thode":"थोड़े",
    "dheere":"धीरे",
    "aasaan":"आसान",
    "asaan":"आसान",
    "mushkil":"मुश्किल",
    "zaroori":"ज़रूरी",
    "zaroor":"ज़रूर",
    "accha":"अच्छा",
    "achhi":"अच्छी",
    "achhe":"अच्छे",
    "koi":"कोई",
    "kuch":"कुछ",
    "sab":"सब",
    "sabhi":"सभी",
    "abhi":"अभी",
    "ab":"अब",
    "kal":"कल",
    "baar":"बार",
    "bar":"बार",
    "wahi":"वही",
    "wahan":"वहाँ",
    "yahan":"यहाँ",
    "ye":"ये",
    "yeh":"यह",
    "woh":"वह",
    "uska":"उसका",
    "uski":"उसकी",
    "uske":"उसके",
    "usko":"उसको",
    "iska":"इसका",
    "iski":"इसकी",
    "iske":"इसके",
    "isko":"इसको",
    "ismein":"इसमें",
    "usmein":"उसमें",
    "ise":"इसे",
    "kaunsa":"कौन सा",
    "kaun":"कौन",
    "kyun":"क्यों",
    "kyon":"क्यों",
    "agar":"अगर",
    "warna":"वरना",
    "shayad":"शायद",
    "kyunki":"क्योंकि",
    "itna":"इतना",
    "utna":"उतना",
    "jitna":"जितना",
    "bas":"बस",
    "waapas":"वापस",
    "wapas":"वापस",
    "dobara":"दोबारा",
    "samay":"समय",
    "din":"दिन",
    "raat":"रात",
    "subah":"सुबह",
    "aage":"आगे",
    "tak":"तक",
    "andar":"अंदर",
    "bina":"बिना",
    "saath":"साथ",
    "tarah":"तरह",
    "hisaab":"हिसाब",
    "cheez":"चीज़",
    "cheezon":"चीज़ों",
    "chote":"छोटे",
    "chhote":"छोटे",
    "chota":"छोटा",
    "bade":"बड़े",
    "bada":"बड़ा",
    "rehta":"रहता",
    "reh":"रह",
    "rehna":"रहना",
    "rehte":"रहते",
    "mil":"मिल",
    "milega":"मिलेगा",
    "milti":"मिलती",
    "ban":"बन",
    "bana":"बना",
    "banaye":"बनाए",
    "apna":"अपना",
    "apne":"अपने",
    "hum":"हम",
    "ham":"हम",
    "hamara":"हमारा",
    "humara":"हमारा",
    "dono":"दोनों",
    "naya":"नया",
    "naye":"नए",
    "nayi":"नई",
    "nahin":"नहीं",
    "nhi":"नहीं",
    "hun":"हूँ",
    "hu":"हूँ",
    "han":"हाँ",
    "haan":"हाँ",
    "phir":"फिर",
    "fir":"फिर",
    "mat":"मत",
    "matlab":"मतलब",
    "lagta":"लगता",
    "lagti":"लगती",
    "laga":"लगा",
    "lagana":"लगाना",
    "maaf":"माफ़",
    "dhanyavaad":"धन्यवाद",
    "theek":"ठीक",
    "thik":"ठीक",
    "aa":"आ",
    "baat":"बात",
    "baatein":"बातें",
    "karo":"करो",
    "kare":"करे",
    "chahiye":"चाहिए",
    "chaahiye":"चाहिए",
    "karwana":"करवाना",
    "diya":"दिया",
    "dene":"देने",
    "dekar":"देकर",
    "dein":"दें",
    "chale":"चले",
    "chal":"चल",
    "chalta":"चलता",
    "chalna":"चलना",
    "chalenge":"चलेंगे",
    "chalo":"चलो",
    "ruk":"रुक",
    "ruko":"रुको",
    "rukna":"रुकना",
    "aane":"आने",
    "aana":"आना",
    "aata":"आता",
    "aati":"आती",
    "aate":"आते",
    "mila":"मिला",
    "lagi":"लगी",
    "rakhna":"रखना",
    "rakho":"रखो",
    "nikalna":"निकलना",
    "nikaal":"निकाल",
    "uchit":"उचित",
    "sambhalna":"संभालना",
    "koshish":"कोशिश",
    "mehnat":"मेहनत",
    "mauka":"मौका",
    "fark":"फ़र्क",
    "samadhan":"समाधान",
    "jawab":"जवाब",
    "sawal":"सवाल",
    "sawaal":"सवाल",
    "likhna":"लिखना",
    "likho":"लिखो",
    "puchho":"पूछो",
    "poocho":"पूछो",
    "pooch":"पूछ",
    "puchna":"पूछना",
    "zyada":"ज़्यादा",
    "jyada":"ज़्यादा",
    "humein":"हमें",
    "hamein":"हमें",
    "baaki":"बाकी",
    "baki":"बाकी",
    "unka":"उनका",
    "unke":"उनके",
    "unko":"उनको",
    "inko":"इनको",
    "inka":"इनका",
    "inse":"इनसे",
    "sirf":"सिर्फ़",
    "hamesha":"हमेशा",
})
_WEAK = frozenset(("main","ho","par","se","ke","ko","ka","ki","si",
                   "kam","ek","kis","jab","aur","namaste","hai","hain","kar"))
_AMBIGUOUS = frozenset(("bar", "mat", "hue", "mai", "din", "sab", "fir", "bas", "ban", "mil", "ab", "ham", "hu", "han", "tak", "aa", "chal", "ruk", "dein"))
_STRONG = frozenset(_WORDS) - _WEAK - _AMBIGUOUS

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
        if key == "main" and not re.match(r"\s+(?:madad|ready|hoon|hun|hu|samajh(?:ta|ti)?|samjh|aapko|aapse|dekh|soch|kar|bata|khush|udaas|pareshan|sakta|sakti|abhi)\b", text[token.end():], re.I):
            return token[0]
        # Protect common English homographs unless a narrow Hindi phrase resolves them.
        if key in _AMBIGUOUS:
            tail = text[token.end():]
            patterns = {
                "aa": r"\s+(?:raha|rahi|rahe|gaya|gayi|jao)\b",
                "chal": r"\s+(?:raha|rahi|gaya|gayi|sakta|sakti)\b",
                "ruk": r"\s+(?:gaya|gayi|raha|rahi)\b",
                "dein": r"\s*$",
                "bar": r"\s+bar\b|\s+wahi\b",
                "mat": r"\s+(?:karo|kar|ghabrao|socho)\b",
                "hue": r"\s+(?:hain|the)\b",
                "mai": r"\s+(?:khush|udaas|samajh|aapko|hoon|hu)\b",
                "din": r"\s+(?:mein|ke|ka|se)\b",
                "sab": r"\s+(?:theek|sahi|badhiya|kuch)\b",
                "fir": r"\s+(?:se|kya|aap|dekh)\b",
                "bas": r"\s+(?:ek|itna|aap|thoda)\b",
                "ban": r"\s+(?:gaya|gayi|raha|rahi|sakta|sakti)\b",
                "mil": r"\s+(?:gaya|gayi|raha|rahi|sakta|sakti)\b",
                "ab": r"\s+(?:kya|aap|hum|main|dekhein)\b",
                "ham": r"\s+(?:dekhte|karenge|kar|dono)\b",
                "hu": r"\s*$|[.!?,]",
                "han": r"\s*$",
                "tak": r"\s+(?:ka|ki|ke|pahunch)\b",
            }
            # Some aliases are more safely left untranslated in ambiguous contexts.
            # Sentence-final hu is Hindi when following a familiar self-report.
            prefix = text[max(0, token.start()-40):token.start()]
            if key == "hu" and re.search(r"\b(?:khush|udaas|ready|raha|rahi|pareshan|frustrated)\s+$", prefix, re.I):
                return match[1] + _WORDS[key] + match[3]
            if key in ("hu", "han") or not re.match(patterns.get(key, r"(?!)"), tail, re.I):
                return token[0]
        word = _WORDS.get(key)
        return match[1] + word + match[3] if word else token[0]

    return _CHUNK.sub(replace, text)


# Phonetic forms, not semantic translation. Only for a Hindi voice; English
# speech and displayed text stay unchanged; the extra phonetic mapping is local only.
_LOCAL_PRONUNCIATION = MappingProxyType({
    "sir": "सर", "target": "टारगेट", "targets": "टारगेट्स",
    "algorithm": "एल्गोरिदम", "algorithms": "एल्गोरिदम्स",
    "problem": "प्रॉब्लम", "problems": "प्रॉब्लम्स",
    "logic": "लॉजिक", "flow": "फ़्लो", "data": "डेटा",
    "input": "इनपुट", "output": "आउटपुट", "error": "एरर", "errors": "एरर्स",
    "code": "कोड", "coding": "कोडिंग", "debug": "डीबग",
    "debugging": "डीबगिंग", "issue": "इश्यू", "step": "स्टेप",
    "steps": "स्टेप्स", "result": "रिज़ल्ट", "results": "रिज़ल्ट्स",
    "plan": "प्लान", "planning": "प्लानिंग", "complete": "कम्प्लीट",
    "strategy": "स्ट्रैटेजी", "review": "रिव्यू", "approach": "अप्रोच",
    "project": "प्रोजेक्ट", "projects": "प्रोजेक्ट्स",
    "task": "टास्क", "tasks": "टास्क्स", "progress": "प्रोग्रेस",
    "help": "हेल्प", "ready": "रेडी", "battery": "बैटरी",
    "charger": "चार्जर", "connect": "कनेक्ट", "laptop": "लैपटॉप",
    "computer": "कम्प्यूटर", "system": "सिस्टम", "memory": "मेमोरी",
    "usage": "यूसेज", "python": "पाइथन", "model": "मॉडल",
    "response": "रिस्पॉन्स", "performance": "परफ़ॉर्मेंस",
    "confusion": "कन्फ़्यूज़न", "confused": "कन्फ़्यूज़्ड",
    "normal": "नॉर्मल", "frustration": "फ़्रस्ट्रेशन", "frustrated": "फ़्रस्ट्रेटेड",
    "specific": "स्पेसिफ़िक", "specifically": "स्पेसिफ़िकली", "exactly": "एक्ज़ैक्टली",
    "adjust": "अडजस्ट", "context": "कॉन्टेक्स्ट", "explain": "एक्सप्लेन",
    "example": "एग्ज़ाम्पल", "examples": "एग्ज़ाम्पल्स", "practical": "प्रैक्टिकल",
    "clear": "क्लियर", "concept": "कॉन्सेप्ट", "rathore": "राठौर",
    "cpu": "सी पी यू", "gpu": "जी पी यू", "ram": "रैम",
    "ai": "ए आई", "aurix": "ऑरिक्स",
})
_ACRONYMS = frozenset(("CPU", "GPU", "RAM", "AI", "AURIX"))
_LOCAL_TOKEN = _PLAIN

def prepare_local_speech(text, language):
    """Render recognized words for a local Hindi voice, preserving original text elsewhere."""
    if (type(text) is not str or len(text) > _MAX_INPUT or
            type(language) is not str or language.lower().strip() not in
            ("hinglish", "hi-en", "hi", "hindi", "hi-in")):
        return text
    # Transliterate identified Roman Hindi words in both mixed-script modes.
    value = normalize_hinglish(text)
    def phonetic(token):
        match = _LOCAL_TOKEN.fullmatch(token[0])
        if not match:
            return token[0]
        word = match[2]
        if word not in _ACRONYMS and _word(token[0]) is None:
            return token[0]
        mapped = _LOCAL_PRONUNCIATION.get(word.lower())
        return match[1] + mapped + match[3] if mapped else token[0]
    return _CHUNK.sub(phonetic, value)
