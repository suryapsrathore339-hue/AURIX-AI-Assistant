
"""Multilingual vocabulary for AURIX intent classification."""

INTENT_VOCABULARY = {
    "system.cpu": {
        "en": [
            "CPU usage", "processor utilization",
            "CPU load", "processor usage",
            "CPU status", "processor load"
        ],
        "hinglish": [
            "CPU ka usage", "processor ka load",
            "CPU ki utilization", "processor ka status",
            "CPU ka load"
        ],
        "hi": [
            "प्रोसेसर का उपयोग", "सीपीयू की स्थिति",
            "प्रोसेसर का लोड", "सीपीयू का उपयोग"
        ],
    },

    "system.ram": {
        "en": [
            "RAM usage", "memory utilization",
            "available memory", "free RAM",
            "memory status", "RAM consumption"
        ],
        "hinglish": [
            "RAM ka usage", "memory ka status",
            "available RAM", "RAM kitni free hai",
            "memory ka usage"
        ],
        "hi": [
            "रैम का उपयोग", "मेमोरी की स्थिति",
            "उपलब्ध मेमोरी", "खाली रैम"
        ],
    },

    "system.battery": {
        "en": [
            "battery status", "battery percentage",
            "remaining battery", "battery level",
            "battery charge", "remaining charge"
        ],
        "hinglish": [
            "battery ka status", "battery percentage",
            "battery kitni bachi hai", "battery ka level",
            "battery ka charge"
        ],
        "hi": [
            "बैटरी की स्थिति", "बैटरी का प्रतिशत",
            "बाकी बैटरी", "बैटरी का चार्ज"
        ],
    },

    "system.disk": {
        "en": [
            "disk usage", "storage space",
            "available storage", "free disk space",
            "disk capacity", "storage utilization"
        ],
        "hinglish": [
            "storage ka status", "disk ka usage",
            "storage kitni free hai", "disk ki space",
            "storage ka usage"
        ],
        "hi": [
            "डिस्क का उपयोग", "उपलब्ध स्टोरेज",
            "खाली स्टोरेज", "डिस्क की क्षमता"
        ],
    },

    "system.info": {
        "en": [
            "system information", "computer specifications",
            "system details", "device information",
            "computer configuration", "system specifications"
        ],
        "hinglish": [
            "system ki information", "computer ki details",
            "laptop ka configuration", "device ki information",
            "system ki specifications"
        ],
        "hi": [
            "सिस्टम की जानकारी", "कंप्यूटर का विवरण",
            "डिवाइस की जानकारी", "सिस्टम का विवरण"
        ],
    },

    "system.uptime": {
        "en": [
            "system uptime", "computer uptime",
            "device running time", "system running duration",
            "computer operating duration"
        ],
        "hinglish": [
            "system ka uptime", "computer ka uptime",
            "laptop ka running time", "system kab se chalu hai"
        ],
        "hi": [
            "सिस्टम के चलने का समय",
            "कंप्यूटर कितनी देर से चालू है",
            "सिस्टम का अपटाइम"
        ],
    },

    "utility.time": {
        "en": [
            "current time", "local time",
            "time right now", "present time"
        ],
        "hinglish": [
            "abhi ka time", "current time",
            "abhi kitne baje hain", "samay"
        ],
        "hi": [
            "वर्तमान समय", "अभी का समय",
            "अभी कितने बजे हैं"
        ],
    },

    "utility.date": {
        "en": [
            "today's date", "current date",
            "calendar date", "date today"
        ],
        "hinglish": [
            "aaj ki date", "current date",
            "aaj ki tarikh", "aaj ka din"
        ],
        "hi": [
            "आज की तारीख", "वर्तमान तारीख",
            "आज का दिन"
        ],
    },

    "personality.greeting": {
        "en": [
            "hello", "hi", "hey",
            "good morning", "good evening",
            "good afternoon", "greetings"
        ],
        "hinglish": [
            "hello AURIX", "hi AURIX",
            "namaste AURIX", "kaise ho",
            "kya haal hai"
        ],
        "hi": [
            "नमस्ते", "नमस्कार",
            "सुप्रभात", "शुभ संध्या", "कैसे हो"
        ],
    },

    "personality.identity": {
        "en": [
            "who are you", "what is your name",
            "introduce yourself", "tell me about yourself",
            "what are you"
        ],
        "hinglish": [
            "tum kaun ho", "tumhara naam kya hai",
            "apna introduction do",
            "apne baare mein batao"
        ],
        "hi": [
            "तुम कौन हो", "तुम्हारा नाम क्या है",
            "अपना परिचय दो", "अपने बारे में बताओ"
        ],
    },

    "assistant.help": {
        "en": [
            "available commands", "supported commands",
            "command list", "assistant capabilities",
            "help menu", "what can you do"
        ],
        "hinglish": [
            "commands ki list", "available commands",
            "tum kya kar sakte ho",
            "help menu dikhao"
        ],
        "hi": [
            "उपलब्ध कमांड", "कमांड की सूची",
            "तुम क्या कर सकते हो", "मदद करो"
        ],
    },

    "assistant.version": {
        "en": [
            "assistant version", "AURIX version",
            "software version", "current version",
            "version number"
        ],
        "hinglish": [
            "AURIX ka version", "assistant ka version",
            "software ka version", "version number"
        ],
        "hi": [
            "सहायक का संस्करण", "ऑरिक्स का संस्करण",
            "सॉफ्टवेयर का संस्करण", "वर्तमान संस्करण"
        ],
    },
}


REQUEST_TEMPLATES = {
    "en": [
        "check {subject}",
        "show {subject}",
        "display {subject}",
        "tell me {subject}",
        "give me {subject}",
        "what is {subject}",
        "can you check {subject}",
        "could you show {subject}",
        "please check {subject}",
        "I want to know {subject}",
        "let me see {subject}",
        "get {subject}",
        "{subject}",
        "{subject} please",
        "show me {subject}",
    ],

    "hinglish": [
        "{subject} batao",
        "{subject} dikhao",
        "{subject} check karo",
        "{subject} show karo",
        "mujhe {subject} batao",
        "please {subject} batao",
        "AURIX {subject} batao",
        "zara {subject} check karo",
        "kya tum {subject} bata sakte ho",
        "mujhe {subject} dekhna hai",
        "{subject}",
        "{subject} kya hai",
    ],

    "hi": [
        "{subject} बताओ",
        "{subject} दिखाओ",
        "{subject} जांचो",
        "मुझे {subject} बताओ",
        "कृपया {subject} बताओ",
        "क्या तुम {subject} बता सकते हो",
        "मुझे {subject} दिखाओ",
        "{subject}",
        "{subject} क्या है",
        "जरा {subject} बताओ",
    ],
}


NEGATIVE_TEMPLATES = {
    "en": [
        "do not check {subject}",
        "don't show {subject}",
        "never display {subject}",
        "stop checking {subject}",
        "I am learning about {subject}",
        "write an article about {subject}",
        "explain the concept of {subject}",
        "I don't need {subject}",
    ],

    "hinglish": [
        "{subject} mat batao",
        "{subject} check mat karo",
        "mujhe {subject} nahi chahiye",
        "{subject} ke baare mein article likho",
        "{subject} mat dikhao",
        "{subject} ka concept samjhao",
    ],

    "hi": [
        "{subject} मत बताओ",
        "{subject} मत दिखाओ",
        "{subject} की जांच मत करो",
        "मुझे {subject} नहीं चाहिए",
        "{subject} पर लेख लिखो",
        "{subject} का सिद्धांत समझाओ",
    ],
}


UNKNOWN_EXAMPLES = {
    "en": [
        "delete my files",
        "shut down the computer",
        "restart the laptop",
        "open the browser",
        "send an email",
        "tell me a joke",
        "what is machine learning",
        "who won the cricket match",
        "what is the weather today",
        "check CPU and RAM together",
        "show battery and storage",
        "I bought a new processor yesterday",
        "my battery is damaged",
        "memory devices are expensive",
        "what is the meaning of time",
        "I have a date tomorrow",
    ],

    "hinglish": [
        "mere files delete karo",
        "laptop band karo",
        "browser kholo",
        "email bhejo",
        "cricket ka score batao",
        "aaj ka weather batao",
        "CPU aur RAM dono check karo",
        "battery kharab ho gayi hai",
        "maine naya processor kharida",
        "machine learning kya hai",
    ],

    "hi": [
        "मेरी फाइलें हटाओ",
        "कंप्यूटर बंद करो",
        "ब्राउज़र खोलो",
        "ईमेल भेजो",
        "क्रिकेट का स्कोर बताओ",
        "आज का मौसम बताओ",
        "सीपीयू और रैम दोनों की जांच करो",
        "मेरी बैटरी खराब हो गई है",
        "मशीन लर्निंग क्या है",
    ],
}

LANGUAGES = ("en", "hinglish", "hi")


DIRECT_INTENTS = {
    "personality.greeting",
    "personality.identity",
}


# Additional natural multilingual expressions.

NATURAL_EXPRESSIONS = {
    "personality.greeting": {
        "en": [
            "hello there",
            "hey there",
            "how are you",
            "how are you doing",
            "how is it going",
            "nice to meet you",
            "good to see you",
            "hello my friend",
            "hey assistant",
            "how have you been",
            "what's up",
            "hope you are doing well",
            "good morning assistant",
            "hello AURIX",
            "good evening AURIX",
        ],
        "hinglish": [
            "aur batao kaise ho",
            "sab badhiya",
            "kya chal raha hai",
            "kaise ho AURIX",
            "hello dost",
            "namaskar AURIX",
            "kya haal chaal",
            "sab theek hai",
            "aur sunao",
            "kaise chal raha hai",
            "good morning dost",
            "hello bhai",
        ],
        "hi": [
            "आप कैसे हैं",
            "क्या हाल है",
            "सब ठीक है",
            "आपसे मिलकर अच्छा लगा",
            "कैसे चल रहा है",
            "शुभ प्रभात",
            "नमस्ते ऑरिक्स",
            "नमस्कार मित्र",
            "और बताओ",
            "आपका स्वागत है",
        ],
    },

    "personality.identity": {
        "en": [
            "what should I call you",
            "tell me your name",
            "may I know your name",
            "can you introduce yourself",
            "are you an AI assistant",
            "are you AURIX",
            "what kind of assistant are you",
            "what is your identity",
            "give me your introduction",
            "tell me who you are",
            "I want to know who you are",
            "could you tell me your name",
            "what do people call you",
            "introduce yourself to me",
            "what assistant am I talking to",
        ],
        "hinglish": [
            "aap kaun ho",
            "aapka naam kya hai",
            "main tumhe kya bulaun",
            "tumhara introduction kya hai",
            "kya tum AI assistant ho",
            "kya tum AURIX ho",
            "apna naam batao",
            "tum kis tarah ke assistant ho",
            "mujhe apne baare mein batao",
            "tumhari pehchan kya hai",
            "apna parichay do",
            "tumhara naam bata sakte ho",
        ],
        "hi": [
            "आप कौन हैं",
            "आपका नाम क्या है",
            "मैं आपको क्या बुलाऊं",
            "अपना नाम बताइए",
            "क्या आप एक एआई सहायक हैं",
            "अपनी पहचान बताओ",
            "मुझे अपना परिचय दीजिए",
            "आप किस प्रकार के सहायक हैं",
            "क्या आप ऑरिक्स हैं",
            "अपने बारे में जानकारी दीजिए",
        ],
    },
}

for intent, languages in NATURAL_EXPRESSIONS.items():
    for language, expressions in languages.items():
        INTENT_VOCABULARY[intent][language].extend(
            expressions
        )

