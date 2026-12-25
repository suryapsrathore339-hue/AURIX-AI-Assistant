"""Conservative linguistic recovery for advisory text, never action execution."""
import re
from aurix.generative.conversation import _valid, _blocked
from aurix.handlers.response_types import LocalSpeechResponse

_STUDY = (
    (r'how (?:many hours|long) did i study (?:yesterday|today)', 'I do not have a verified record of your study time. Tell me your study sessions and I can calculate the total.'),
    (r'(?:मैंने (?:कल|आज) कितने घंटे पढ़ाई की थी|(?:कल|आज) मैंने कितनी पढ़ाई की थी)', 'मेरे पास आपकी पढ़ाई के समय का सत्यापित रिकॉर्ड नहीं है। आप समय बताएँ, मैं कुल अवधि निकाल दूँगी।'),
    (r'(?:kal|aaj) maine kitni padhai ki thi', 'Mere paas aapki padhai ka verified record nahi hai. Aap sessions bataiye, main total nikal dungi.'),
)

def study_reply(text):
    if not _valid(text) or _blocked(text.strip()):
        return None
    for pattern, reply in _STUDY:
        if re.fullmatch(pattern, text.strip().rstrip('?.!।'), re.I):
            return LocalSpeechResponse(reply)
    return None

def recover_advisory(text):
    if not _valid(text) or _blocked(text.strip()):
        return text
    # Only narrowly bounded educational forms, not arbitrary fuzzy commands.
    candidate = text.strip()
    match = re.fullmatch(r'([\w +#.-]{2,80}?),?\s+(?:ka-hi|kaya,? hi)[.!?]*', candidate, re.I)
    if match:
        return match[1] + ' kya hai?'
    match = re.fullmatch(r'mudge\s+([\w +#.-]{2,80})\s+samjhaw[.!?]*', candidate, re.I)
    if match:
        return 'Mujhe ' + match[1] + ' samjhao'
    candidate = re.sub(r'क्या हे(?=[?.!। ]|$)', 'क्या है', candidate)
    return candidate if not _blocked(candidate) else text
