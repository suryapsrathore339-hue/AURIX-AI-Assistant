"""Exact social utterance recognition and bounded session response rotation.

No action execution, fuzzy matching, user-text retention, or persistence.
"""
from dataclasses import dataclass
from threading import Lock
from types import MappingProxyType


@dataclass(frozen=True, slots=True)
class SocialIntent:
    kind: str
    language: str
    formal_greeting: str = ""


_GROUPS = (
    ("greeting", "english", ("hello", "hi", "hey", "hey aurix", "hello aurix", "hi aurix", "hey there")),
    ("greeting", "hinglish", ("namaste", "namaste aurix")),
    ("greeting", "hindi", ("नमस्ते", "नमस्कार")),
    ("casual", "english", ("how are you", "how are you doing", "how's it going", "how is it going", "how are things", "how are you aurix")),
    ("casual", "hinglish", ("kaise ho", "kaisi ho", "kya haal hai", "kaise hain aap", "aap kaise hain", "aap kaisi hain", "aurix kya haal hai")),
    ("casual", "hindi", ("कैसे हो", "कैसी हो", "आप कैसे हैं", "आप कैसी हैं", "क्या हाल है")),
    ("thanks", "english", ("thank you", "thanks", "thanks aurix", "thank you aurix", "much appreciated", "thank you for your help", "thanks for your help")),
    ("thanks", "hinglish", ("shukriya", "shukriya aurix", "bahut shukriya")),
    ("thanks", "hindi", ("धन्यवाद", "बहुत धन्यवाद", "शुक्रिया")),
    ("correction", "english", ("challenge my reasoning", "what do you think about my approach", "can you review my reasoning", "challenge my assumptions")),
    ("correction", "hinglish", ("meri reasoning check karo", "mera approach check karo")),
    ("correction", "hindi", ("मेरे तर्क की जाँच करें",)),
    ("readiness", "english", ("let's get back to work", "let us get back to work", "are you ready", "let's get started")),
    ("readiness", "hinglish", ("chalo kaam shuru karein", "kaam shuru karein", "taiyaar ho")),
    ("readiness", "hindi", ("काम शुरू करें", "क्या आप तैयार हैं")),
)
_aliases = {phrase: SocialIntent(kind, language)
            for kind,language,phrases in _GROUPS for phrase in phrases}
for phrase in ("good morning", "good afternoon", "good evening"):
    _aliases[phrase] = SocialIntent("greeting","english",phrase)
    _aliases[phrase+" aurix"] = _aliases[phrase]
ALIASES = MappingProxyType(_aliases)
del _aliases


def parse_social(text):
    """Match only a complete allowlisted utterance, with one terminal mark.

    Whitespace at the edges is recognized for routing; the handler separately
    rejects control and non-ASCII whitespace before loading any profile.
    """
    if not isinstance(text,str) or len(text)>500:
        return None
    value=text.strip().casefold().replace("’","'")
    if value.endswith((".", "!", "?", "।")):
        value=value[:-1]
    return ALIASES.get(value)


# First entry preserves the existing Day 17/18 greeting and casual responses.
_RESPONSES = MappingProxyType({
    ("english","greeting"): ("How may I help you?", "What would you like to work on?", "Ready when you are."),
    ("english","casual"): ("I'm ready to help. What shall we work on?", "All set to help. What's on your agenda?", "I'm here and ready. What shall we tackle?"),
    ("english","thanks"): ("You're welcome.", "Happy to help.", "Anytime. Let me know if you need anything else."),
    ("english","correction"): ("Share your reasoning and the problem; we can evaluate assumptions and alternatives.", "Tell me your approach and its assumptions; we'll check the weak points.", "Show me the reasoning first, then we can compare alternatives."),
    ("english","readiness"): ("Ready to help. What shall we start with?", "I'm here. Tell me the next task.", "Let's get started. What's the priority?"),
    ("hinglish","greeting"): ("Bataiye, aaj kis kaam se shuru karein?", "Aaj kya plan hai? Bataiye.", "Main ready hoon. Aap bataiye."),
    ("hinglish","casual"): ("Main madad ke liye ready hoon. Aaj kya plan hai?", "Sab badhiya. Aap bataiye, aaj kya karna hai?", "Main ready hoon. Aaj kaam kahan se shuru karein?"),
    ("hinglish","thanks"): ("Aapka swagat hai; jab zarurat ho, bataiyega.", "Bahut khushi hui. Jab zarurat ho, bataiye.", "Bilkul. Aage bhi madad chahiye toh bataiye."),
    ("hinglish","correction"): ("Apni reasoning aur problem share kijiye; assumptions aur alternatives ko check karenge.", "Apna approach samjhaiye; hum assumptions ko check karenge.", "Pehle reasoning bataiye, phir behtar approach dekhte hain."),
    ("hinglish","readiness"): ("Main ready hoon. Aaj kis kaam se shuru karein?", "Chaliye, kaam shuru karte hain. Aap bataiye.", "Bilkul ready. Aaj kya priority hai?"),
    ("hindi","greeting"): ("बताइए, आज किस काम से शुरू करें?", "आज क्या योजना है?", "मैं तैयार हूँ। बताइए, कैसे मदद करूँ?"),
    ("hindi","casual"): ("मैं मदद के लिए तैयार हूँ। आज क्या योजना है?", "सब ठीक है। आज किस काम में मदद चाहिए?", "मैं तैयार हूँ। अगला काम बताइए।"),
    ("hindi","thanks"): ("आपका स्वागत है।", "मदद करके खुशी हुई।", "ज़रूरत हो तो फिर बताइए।"),
    ("hindi","correction"): ("अपना तर्क और समस्या बताइए; हम मान्यताओं और विकल्पों की जाँच करेंगे।", "पहले अपना तरीका समझाइए; फिर हम उसकी सीमाएँ देखेंगे।", "अपना तर्क बताइए, हम दूसरे विकल्पों से तुलना करेंगे।"),
    ("hindi","readiness"): ("मैं तैयार हूँ। काम बताइए।", "चलिए, काम शुरू करें।", "आज की प्राथमिकता बताइए।"),
})


class SocialResponseSelector:
    """Finite per-language/intent counters, synchronized for concurrent use."""
    def __init__(self):
        self._positions={}
        self._lock=Lock()

    def next(self, language, kind):
        key=(language,kind)
        variants=_RESPONSES[key]  # only finite trusted keys; no free-text state
        with self._lock:
            position=self._positions.get(key,0)
            self._positions[key]=(position+1)%len(variants)
            return variants[position]
