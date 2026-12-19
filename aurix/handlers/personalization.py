"""Local-only explicit profile management, personal context and social replies."""
import re
import unicodedata

from aurix.handlers.memory import MemoryResponse
from aurix.personalization import OPTIONS, PersonalityEngine, Situation

HELP = ("Personalization (typed only, opt-in): profile status; show profile; "
        "set profile FIELD to VALUE; reset profile FIELD; personal context QUERY; "
        "hello; how are you; thank you. Local text only.")
_RESERVED = re.compile(r"^(?:profile\b|show\s+profile\b|set\s+profile\b|reset\s+profile\b|personal\s+context\b)",re.I)
_SOCIAL = {
    "hello":"greeting","hi":"greeting","namaste":"greeting","good morning":"greeting",
    "good afternoon":"greeting","good evening":"greeting","how are you":"casual",
    "kaise ho":"casual","kaisi ho":"casual","thank you":"thanks","thanks":"thanks","shukriya":"thanks",
    "challenge my reasoning":"correction",
    "नमस्ते":"greeting","कैसे हो":"casual","कैसी हो":"casual","धन्यवाद":"thanks",
}
_HINDI_PHRASES = frozenset(("नमस्ते","कैसे हो","कैसी हो","धन्यवाद"))
_HINGLISH_PHRASES = frozenset(("namaste","kaise ho","kaisi ho","shukriya"))
_BASE = {
    "english": {"greeting":"How may I help you?", "casual":"I'm ready to help. What shall we work on?",
                "thanks":"You're welcome.", "correction":"Share your reasoning and the problem; we can evaluate assumptions and alternatives."},
    "hinglish": {"greeting":"Bataiye, aaj kis kaam se shuru karein?",
                 "casual":"Main madad ke liye ready hoon. Aaj kya plan hai?",
                 "thanks":"Aapka swagat hai; jab zarurat ho, bataiyega.",
                 "correction":"Apni reasoning aur problem share kijiye; assumptions aur alternatives ko check karenge."},
    "hindi": {"greeting":"बताइए, आज किस काम से शुरू करें?", "casual":"मैं मदद के लिए तैयार हूँ। आज क्या योजना है?",
              "thanks":"आपका स्वागत है।", "correction":"अपना तर्क और समस्या बताइए; हम मान्यताओं और विकल्पों की जाँच करेंगे।"},
}
_STATUS = {
    "disabled":"Personalization is disabled, Sir.",
    "rejected":"Invalid personalization request, Sir.",
    "unavailable":"Local personalization is unavailable, Sir.",
    "cancelled":"Preference change cancelled, Sir.",
    "expired":"Preference confirmation expired, Sir.",
    "conflict":"Preference changed or conflicts with another memory, Sir.",
    "not_found":"No matching preference or context, Sir.",
    "no_match":"No supported personal context matched, Sir.",
    "ambiguous":"Several topics matched. Specify one topic, Sir.",
    "suppressed":"Memory retrieval suppressed, Sir.",
}


def is_personalization_command(text):
    return isinstance(text,str) and bool(_RESERVED.match(text.lstrip()))


def is_social_command(text):
    return isinstance(text,str) and text.strip().casefold() in _SOCIAL


class PersonalizationHandler:
    def __init__(self, profile=None, context=None, engine=None):
        self.profile=profile
        self.context=context
        self.engine=engine if engine is not None else PersonalityEngine()

    @property
    def enabled(self):
        return self.profile is not None

    def handle(self, text, *, typed=False, spoken=False):
        reserved=is_personalization_command(text)
        social=is_social_command(text)
        # Existing social commands remain with legacy router when disabled or spoken.
        if not reserved and not (self.enabled and social and typed is True and spoken is False):
            return None
        if typed is not True or spoken is not False:
            return MemoryResponse("Access denied, Sir. Type personalization commands explicitly.")
        if len(text)>500 or any(unicodedata.category(c).startswith("C") or (c.isspace() and c != " ") for c in text):
            return MemoryResponse(_STATUS["rejected"])
        if not self.enabled:
            return MemoryResponse(_STATUS["disabled"])
        try:
            return self._handle(text.strip(" "),social and not reserved)
        except Exception:
            return MemoryResponse(_STATUS["unavailable"])

    def _handle(self,text,social):
        if social:
            result=self.profile.snapshot(typed=True)
            if result.status!="completed":
                return MemoryResponse(_STATUS.get(result.status,_STATUS["unavailable"]))
            profile=result.profile
            phrase=text.casefold()
            kind=_SOCIAL[phrase]
            hint = "hindi" if phrase in _HINDI_PHRASES else ("hinglish" if phrase in _HINGLISH_PHRASES else "english")
            language=profile.language if profile.language!="adaptive" else hint
            base=_BASE[language][kind]
            formal_greetings = {"good morning": ("Good morning", "सुप्रभात"),
                                "good afternoon": ("Good afternoon", "शुभ दोपहर"),
                                "good evening": ("Good evening", "शुभ संध्या")}
            if text.casefold() in formal_greetings:
                greeting = formal_greetings[text.casefold()][language == "hindi"]
                title = profile.title_for(formal=True)
                if title:
                    greeting += ", " + title
                return MemoryResponse(greeting + ". " + base)
            if kind=="thanks":
                # Gratitude is not a successful execution event.
                return MemoryResponse(base)
            return MemoryResponse(self.engine.compose(base,profile,Situation(kind=kind,language=hint)).text)
        if re.fullmatch(r"profile +status",text,re.I):
            # Status read does not load personal data.
            return MemoryResponse("Personalization enabled; context retrieval "+("enabled" if self.context is not None else "disabled")+". Local text only.")
        if re.fullmatch(r"show +profile",text,re.I):
            result=self.profile.snapshot(typed=True)
            if result.status!="completed":
                return MemoryResponse(_STATUS.get(result.status,_STATUS["unavailable"]))
            lines=["Communication profile:"]
            lines.extend(f"{field}: {getattr(result.profile,field)} ({'stored' if field in result.stored else 'default'})" for field in OPTIONS)
            if result.invalid:
                lines.append("Invalid stored fields ignored: "+", ".join(result.invalid))
            return MemoryResponse("\n".join(lines))
        match=re.fullmatch(r"set +profile +([a-z]+) +to +(.+)",text,re.I)
        if match:
            status=self.profile.set(match[1].lower(),match[2],typed=True)
            return MemoryResponse("Preference saved, Sir." if status=="completed" else _STATUS.get(status,_STATUS["unavailable"]))
        match=re.fullmatch(r"reset +profile +([a-z]+)",text,re.I)
        if match:
            status=self.profile.reset(match[1].lower(),typed=True)
            return MemoryResponse("Preference reset, Sir." if status=="completed" else _STATUS.get(status,_STATUS["unavailable"]))
        match=re.fullmatch(r"personal +context +(.+)",text,re.I)
        if match:
            if self.context is None:
                return MemoryResponse("Personal context retrieval is disabled, Sir.")
            result=self.context.retrieve(match[1],typed=True)
            if result.status!="completed":
                return MemoryResponse(_STATUS.get(result.status,_STATUS["unavailable"]))
            return MemoryResponse("Relevant local context:\n"+"\n".join(f"{r.key}: {r.value}" for r in result.items))
        return MemoryResponse(_STATUS["rejected"])
