"""Localize only known telemetry labels; preserve measured values."""
from aurix.generative.conversation import select_language
from aurix.handlers.response_types import LocalSpeechResponse

_LABELS = {
    "CPU utilisation is ": ("सीपीयू का उपयोग ", "CPU ka istemal "),
    "RAM utilisation:": ("रैम का उपयोग:", "RAM ka istemal:"),
    "Total RAM:": ("कुल रैम:", "Kul RAM:"),
    "Available RAM:": ("उपलब्ध रैम:", "Available RAM:"),
    "Battery status:": ("बैटरी की स्थिति:", "Battery ki sthiti:"),
    "Total storage:": ("कुल स्टोरेज:", "Kul storage:"),
    "Used storage:": ("इस्तेमाल की गई स्टोरेज:", "Istemaal hui storage:"),
    "Free storage:": ("खाली स्टोरेज:", "Khali storage:"),
    "Disk utilisation:": ("डिस्क का उपयोग:", "Disk ka istemal:"),
    "System report, Sir.": ("सिस्टम की जानकारी, सर।", "System ki jaankari, Sir."),
    "Logical CPU cores:": ("लॉजिकल सीपीयू कोर:", "Logical CPU cores:"),
    "CPU usage:": ("सीपीयू का उपयोग:", "CPU ka istemal:"),
    "RAM usage:": ("रैम का उपयोग:", "RAM ka istemal:"),
    "Battery:": ("बैटरी:", "Battery:"),
    "Disk usage:": ("डिस्क का उपयोग:", "Disk ka istemal:"),
    "OS:": ("ऑपरेटिंग सिस्टम:", "OS:"),
    "Processor:": ("प्रोसेसर:", "Processor:"),
}

def localize_telemetry(response, command, original):
    if command not in {"cpu", "ram", "battery", "disk", "system status", "time", "date"} or type(response) is not str:
        return response
    language = select_language(original)
    if language == "en":
        return response
    index = 0 if language == "hi" else 1
    if command == "time" and response.startswith("Sir, the current time is "):
        value = response.removeprefix("Sir, the current time is ")
        return LocalSpeechResponse(("सर, अभी समय है " if language == "hi" else "Sir, abhi samay hai ") + value)
    if command == "date" and response.startswith("Today's date is "):
        value = response.removeprefix("Today's date is ").removesuffix(", Sir.")
        return LocalSpeechResponse(("आज की तारीख है " if language == "hi" else "Aaj ki tareekh hai ") + value)
    lines = []
    for line in response.splitlines():
        for prefix, translations in _LABELS.items():
            if line.startswith(prefix):
                line = translations[index] + line[len(prefix):]
                if prefix in {"Battery:", "Battery status:"}:
                    line = line.replace("Battery information unavailable.", ("बैटरी की जानकारी उपलब्ध नहीं है।", "Battery ki jaankari uplabdh nahi hai.")[index]).replace(" | Charging", (" | चार्ज हो रही है", " | charge ho rahi hai")[index]).replace(" | Discharging", (" | चार्ज घट रहा है", " | charge ghat raha hai")[index])
                break
        lines.append(line)
    return LocalSpeechResponse("\n".join(lines))
