"""Deterministic communication policy and bounded, situation-aware banter.

Trusted application metadata only. No LLM, emotion inference, command execution,
memory reads, system monitoring, automatic translation or action authorization.
"""
from dataclasses import dataclass, field
from threading import Lock
from time import monotonic
from types import MappingProxyType

from .profile import UserProfile
from aurix.memory.models import MemoryValidationError

_KINDS = frozenset(("greeting","casual","technical","success","failure","correction","permission","warning","critical"))
_LANGUAGES = frozenset(("english","hindi","hinglish"))
_BANTER_KINDS = frozenset(("greeting","casual","success"))
_DIRECT_KINDS = frozenset(("permission","warning","critical"))

@dataclass(frozen=True, slots=True)
class Situation:
    kind: str = "casual"
    severity: str = "normal"
    complexity: str = "normal"
    formal: bool = False
    private: bool = False
    language: str | None = None  # trusted language hint for adaptive mode

    def __post_init__(self):
        if type(self.kind) is not str or self.kind not in _KINDS:
            raise MemoryValidationError("Invalid situation kind.")
        if type(self.severity) is not str or self.severity not in ("normal","warning","critical"):
            raise MemoryValidationError("Invalid severity.")
        if type(self.complexity) is not str or self.complexity not in ("simple","normal","complex"):
            raise MemoryValidationError("Invalid complexity.")
        if type(self.formal) is not bool or type(self.private) is not bool:
            raise MemoryValidationError("Invalid situation flags.")
        if self.language is not None and (type(self.language) is not str or self.language not in _LANGUAGES):
            raise MemoryValidationError("Invalid language hint.")


@dataclass(frozen=True, slots=True)
class ResponsePolicy:
    mode: str
    language: str
    detail: str
    title: str
    humor: bool
    direct: bool
    suggestion_style: str
    correction_style: str


@dataclass(frozen=True, slots=True)
class PersonalizedResponse:
    text: str = field(repr=False)
    policy: ResponsePolicy
    humor_used: bool = False


def select_policy(profile, situation):
    """Pure policy selection; style preferences never confer authority."""
    if type(profile) is not UserProfile or type(situation) is not Situation:
        raise MemoryValidationError("Invalid personality policy input.")
    language = profile.language if profile.language != "adaptive" else (situation.language or "english")
    critical = situation.kind == "critical" or situation.severity == "critical"
    serious = situation.kind in _DIRECT_KINDS or situation.severity != "normal"
    direct = serious or situation.private
    if critical:
        mode = "emergency"
    elif direct or situation.formal:
        mode = "professional"
    elif situation.kind in ("failure","correction"):
        mode = "supportive"
    elif situation.kind == "technical":
        mode = "analytical"
    elif profile.tone == "adaptive":
        mode = "friendly"
    else:
        mode = profile.tone
    detail = profile.detail
    if detail == "adaptive":
        detail = {"simple":"brief","normal":"balanced","complex":"detailed"}[situation.complexity]
    if critical:
        detail = "brief"
    title = profile.title_for(formal=situation.formal or serious)
    humor = (not direct and not situation.formal and situation.kind in _BANTER_KINDS
             and mode in ("friendly","witty") and profile.humor != "off"
             and profile.relationship != "formal")
    suggestion = "off" if direct or situation.kind == "failure" else profile.proactive
    return ResponsePolicy(mode,language,detail,title,humor,direct,suggestion,profile.correction)


# Original, non-insulting, situation-specific lines. These don't claim
# knowledge of tests, battery, applications, or external facts.
_BANTER = MappingProxyType({
    "english": {
        "greeting": ("Shall we put that brainpower to work?", "I hope your plans are more orderly than a tangled cable.", "Ready when you are; ambition need not wait for coffee."),
        "casual": ("A little wit never hurt a sensible plan.", "Let's keep the cleverness and leave the chaos behind.", "Efficiency first; dramatic flair is optional."),
        "success": ("That deserves a modest victory lap.", "A small victory is still a victory.", "Let's enjoy that before the next challenge arrives."),
    },
    "hinglish": {
        "greeting": ("Chaliye, aaj dimaag ko bhi duty par lagate hain.", "Aaj planning solid rakhenge, drama optional hai.", "Main ready hoon; coffee ka intezar karna optional hai."),
        "casual": ("Thodi masti, lekin logic se compromise nahi.", "Kaam smart rakhenge, drama kam.", "Efficiency pehle, dramatic entry baad mein."),
        "success": ("Chhoti si victory lap toh banti hai.", "Ek achha result, aur agli challenge ke liye taiyaar.", "Shabaash, ab celebration ke baad agla kadam dekhte hain."),
    },
    "hindi": {
        "greeting": ("चलिए, आज दिमाग को भी काम पर लगाते हैं।", "योजना मजबूत रखें, नाटकीयता वैकल्पिक है।", "मैं तैयार हूँ; कॉफी का इंतज़ार ज़रूरी नहीं।"),
        "casual": ("थोड़ी हँसी, लेकिन तर्क से समझौता नहीं।", "काम समझदारी से करें, उलझन कम रखें।", "पहले दक्षता, फिर नाटकीयता।"),
        "success": ("एक छोटी जीत का जश्न तो बनता है।", "छोटी जीत भी जीत है।", "अगली चुनौती से पहले इस सफलता का आनंद लें।"),
    },
})
_ACK = {
    "english": {"greeting":"Hello", "casual":"Of course", "success":"Well done", "failure":"Let's work through this", "correction":"Let's examine the reasoning"},
    "hinglish": {"greeting":"Namaste", "casual":"Bilkul", "success":"Bahut badhiya", "failure":"Chaliye, isse solve karte hain", "correction":"Chaliye, reasoning check karte hain"},
    "hindi": {"greeting":"नमस्ते", "casual":"बिल्कुल", "success":"बहुत बढ़िया", "failure":"चलिए, इसे समझते हैं", "correction":"चलिए, तर्क की जाँच करते हैं"},
}
_CONSTRUCTIVE = {
    "english":"Let's test that assumption and consider a better approach",
    "hinglish":"Chaliye, assumption ko verify karke behtar approach dekhte hain",
    "hindi":"चलिए, मान्यता की जाँच करके बेहतर तरीका देखते हैं",
}
_COOLDOWNS = {"subtle":60.0,"adaptive":30.0,"medium":15.0}


class PersonalityEngine:
    """In-process rotating banter with a session-wide cooldown.

    Holds only template counters and last-use time; no user text or memories.
    All base content is preserved; no actual translation is attempted.
    """
    def __init__(self, *, clock=monotonic):
        self._clock = clock
        self._last = None
        self._positions = {}
        self._lock = Lock()

    def _banter(self, profile, policy, kind):
        if not policy.humor:
            return ""
        with self._lock:
            try:
                now = self._clock()
                if type(now) not in (int,float) or not float("-inf") < now < float("inf"):
                    return ""
                if self._last is not None and now-self._last < _COOLDOWNS[profile.humor]:
                    return ""
            except Exception:
                return ""
            key = (policy.language,kind)
            lines = _BANTER[policy.language][kind]
            index = self._positions.get(key,0)
            self._positions[key] = (index+1)%len(lines)
            self._last = now
            return lines[index]

    def compose(self, base_text, profile, situation):
        """Decorate verified base response only in non-sensitive situations."""
        if type(base_text) is not str or not base_text.strip() or len(base_text)>12000:
            raise MemoryValidationError("Invalid base response.")
        policy = select_policy(profile,situation)
        # Private responses, warnings and confirmation prompts are unchanged.
        if policy.direct:
            return PersonalizedResponse(base_text,policy)
        # Technical/professional/analytical responses are preserved verbatim.
        if policy.mode in ("professional","analytical"):
            return PersonalizedResponse(base_text,policy)
        intro = _ACK[policy.language].get(situation.kind,"")
        if situation.kind=="correction" and policy.correction_style=="constructive":
            intro = _CONSTRUCTIVE[policy.language]
        if not intro:
            return PersonalizedResponse(base_text,policy)
        if policy.title:
            intro += ", " + policy.title
        intro += "."
        banter = self._banter(profile,policy,situation.kind)
        text = intro+" "+base_text+(" "+banter if banter else "")
        return PersonalizedResponse(text,policy,bool(banter))
