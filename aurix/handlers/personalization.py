"""Local profile management, private context and offline-only social replies."""
import re
import unicodedata

from aurix.handlers.memory import MemoryResponse
from aurix.handlers.response_types import LocalSpeechResponse
from aurix.personalization import OPTIONS, PersonalityEngine, Situation
from aurix.personalization.conversation import parse_social, SocialResponseSelector

HELP = ("Personalization (typed only, opt-in): profile status; show profile; "
        "set profile FIELD to VALUE; reset profile FIELD; personal context QUERY; "
        "hello; hey AURIX; how are you; kya haal hai; thank you; are you ready; "
        "challenge my reasoning. Profile/context text only; social replies offline voice.")
_RESERVED = re.compile(r"^(?:profile\b|show\s+profile\b|set\s+profile\b|reset\s+profile\b|personal\s+context\b)",re.I)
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
    return parse_social(text) is not None


class PersonalizationHandler:
    def __init__(self, profile=None, context=None, engine=None):
        self.profile=profile
        self.context=context
        self.engine=engine if engine is not None else PersonalityEngine()
        self._social=SocialResponseSelector()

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
            intent=parse_social(text)
            if intent is None:
                return MemoryResponse(_STATUS["rejected"])
            kind=intent.kind
            hint=intent.language
            language=profile.language if profile.language!="adaptive" else hint
            base=self._social.next(language,kind)
            formal_greetings = {"good morning": ("Good morning", "सुप्रभात"),
                                "good afternoon": ("Good afternoon", "शुभ दोपहर"),
                                "good evening": ("Good evening", "शुभ संध्या")}
            if intent.formal_greeting:
                greeting = formal_greetings[intent.formal_greeting][language == "hindi"]
                title = profile.title_for(formal=True)
                if title:
                    greeting += ", " + title
                return LocalSpeechResponse(greeting + ". " + base)
            if kind=="thanks":
                # Gratitude is not a successful execution event.
                return LocalSpeechResponse(base)
            situation_kind = "casual" if kind == "readiness" else kind
            return LocalSpeechResponse(self.engine.compose(base,profile,Situation(kind=situation_kind,language=hint)).text)
        if re.fullmatch(r"profile +status",text,re.I):
            # Status read does not load personal data.
            return MemoryResponse("Personalization enabled; context retrieval "+("enabled" if self.context is not None else "disabled")+". Profile/context text only; social replies offline voice.")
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
