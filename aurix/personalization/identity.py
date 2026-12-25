"""Exact, local identity and lighthearted replies; never executes actions."""
from aurix.generative.conversation import _valid

_GROUPS = (
    (('are you a human','are you human','are you a robot','are you real'), 'I am AURIX, a software AI assistant, not a human.'),
    (('who created you','who developed you','who is your developer','who made you'), 'AURIX is a personal desktop assistant developed by Surya Pratap Singh Rathore.'),
    (('what can you do','what are your capabilities'), 'I can report system information, answer questions using a local AI model, and handle supported desktop commands subject to permissions. Type help for the command list.'),
    (('tell me a joke','make me laugh','tell me a programming joke'), 'Why did the programmer bring a ladder? To reach a higher level of abstraction.'),
    (('can we talk','nice to meet you'), 'Of course, Sir. I am here to help.'),
    (('wish me luck','wish me good luck'), 'Good luck, Sir. Trust your preparation and take it one step at a time.'),
    (('aap kaun hain','tum kaun ho','aap insaan hain'), 'Main AURIX hoon, ek AI desktop assistant, insaan nahi.'),
    (('आप कौन हैं','क्या आप इंसान हैं'), 'मैं AURIX हूँ, एक AI डेस्कटॉप सहायक, इंसान नहीं।'),
    (('आप क्या कर सकती हैं','आप क्या कर सकते हैं'), 'मैं सिस्टम की जानकारी दे सकती हूँ, स्थानीय AI से सवालों के जवाब दे सकती हूँ और अनुमति के अनुसार समर्थित डेस्कटॉप कमांड चला सकती हूँ।'),
    (('mujhe joke sunao','ek joke sunao'), 'Programmer ne chai kyun banayi? Kyunki Java se kaam nahi chal raha tha!'),
    (('मुझे एक चुटकुला सुनाओ','एक चुटकुला सुनाओ'), 'कंप्यूटर को ठंड क्यों लगी? क्योंकि उसकी Windows खुली थीं!'),
)
_REPLIES = {phrase: reply for phrases, reply in _GROUPS for phrase in phrases}

def local_identity_reply(text):
    if not _valid(text):
        return None
    key = text.strip().casefold()
    if key.endswith(('.', '?', '!', '।')):
        key = key[:-1]
    return _REPLIES.get(key)
