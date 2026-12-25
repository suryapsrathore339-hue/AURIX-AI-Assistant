"""Exact multilingual aliases for read-only telemetry; never fuzzy actions."""
import unicodedata
from aurix.core.command import PermissionLevel

_GROUPS = {
    'time': ('what is the current time', 'what time is it', 'tell me the time', 'abhi kitne baje hain', 'time batao', 'अभी कितने बजे हैं', 'समय बताओ'),
    'date': ('what is today’s date', "what is today's date", 'what is the date today', 'aaj ki date batao', 'आज की तारीख बताओ', 'आज कौन सी तारीख है'),
    'hello': ('namaste sir', 'नमस्ते', 'नमस्ते सर'),
    'battery status': ('battery ka status batao', 'battery status batao', 'battery kitni hai', 'बैटरी की स्थिति बताओ', 'बैटरी कितनी है', 'बेट्री की स्थिती बताओ', 'बैटरी का स्टेटस बताओ', 'बेट्रीका स्तेटस बताओ', 'battery cost status batao', 'battery level batao', 'बैटरी कितनी बची है'),
    'ram usage': ('ram kitni use ho rahi hai', 'ram usage batao', 'रैम का उपयोग बताओ', 'रैम कितनी है'),
    'cpu usage': ('cpu usage batao', 'cpu ka status batao', 'सीपीयू का उपयोग बताओ'),
    'disk usage': ('storage status', 'storage kitni hai', 'storage batao', 'स्टोरेज कितनी है'),
    'system status': ('system information', 'system ka status batao', 'सिस्टम की स्थिति बताओ'),
}
_ALIASES = {alias: target for target, aliases in _GROUPS.items() for alias in aliases}

def read_only_alias(text, registry):
    if not isinstance(text, str) or not all(c.isprintable() for c in text):
        return text
    key = ' '.join(unicodedata.normalize('NFC', text).casefold().strip().rstrip('.!?।').split())
    target = _ALIASES.get(key, key)
    if target:
        command = registry.get(target)
        if command is not None and command.permission is PermissionLevel.READ_ONLY:
            return target
    return text
