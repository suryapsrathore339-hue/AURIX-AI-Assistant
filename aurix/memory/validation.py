"""Bounded validation and conservative, best-effort secret screening."""
import re
import unicodedata
from .models import MemoryValidationError

KEY_LIMIT = 80
VALUE_LIMIT = 1000
KINDS = frozenset({"fact", "preference"})
_KEY = re.compile(r"[a-z][a-z0-9]*(?:[._ -][a-z0-9]+)*\Z", re.ASCII)
_SENSITIVE = re.compile(
    r"\b(?:passwords?|passphrases?|passcodes?|passwd|pwd|secrets?|"
    r"credentials?|tokens?|api[\s._-]*keys?|private[\s._-]*keys?|"
    r"otp|pin|cvv|cvc|seed[\s._-]*phrase|recovery[\s._-]*codes?|"
    r"credit[\s._-]*card|debit[\s._-]*card|card[\s._-]*number|"
    r"bank[\s._-]*account|aadhaar|aadhar|pan[\s._-]*number)\b",
    re.IGNORECASE,
)
_SECRET_VALUE = re.compile(
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----|"
    r"\b(?:gh[pousr]_[A-Za-z0-9_]{16,}|github_pat_[A-Za-z0-9_]{16,}|"
    r"sk-(?:[A-Za-z0-9_-]{16,})|AKIA[A-Z0-9]{16}|"
    r"eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,})\b|"
    r"\bBearer\s+\S+|\b(?:\d[ -]?){12,19}\b",
    re.IGNORECASE,
)

def _safe_text(value, limit):
    # Check original input, including controls at its edges, before trimming.
    if type(value) is not str or not 1 <= len(value) <= limit:
        raise MemoryValidationError("Invalid memory text length or type.")
    if any(unicodedata.category(c).startswith("C") for c in value):
        raise MemoryValidationError("Control or non-printable characters are not allowed.")
    result = value.strip()
    if not result:
        raise MemoryValidationError("Memory text is empty.")
    return result

def _reject_sensitive(text):
    # CamelCase and separators are normalized for keyword detection.
    normalized = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", text)
    normalized = re.sub(r"[._-]", " ", normalized)
    if _SENSITIVE.search(normalized) or _SECRET_VALUE.search(text):
        raise MemoryValidationError("Potentially sensitive memory is not allowed.")

def validate_key(key):
    text = _safe_text(key, KEY_LIMIT)
    _reject_sensitive(text)
    if not text.isascii():
        raise MemoryValidationError("Invalid memory key.")
    text = text.lower()
    if not _KEY.fullmatch(text):
        raise MemoryValidationError("Invalid memory key.")
    return text

def validate_value(value):
    text = _safe_text(value, VALUE_LIMIT)
    _reject_sensitive(text)
    return text

def validate_kind(kind):
    if type(kind) is not str or kind not in KINDS:
        raise MemoryValidationError("Invalid memory kind.")
    return kind

def validate_limit(limit):
    if type(limit) is not int or not 1 <= limit <= 100:
        raise MemoryValidationError("Limit must be an integer between 1 and 100.")
    return limit

def validate_revision(revision):
    if type(revision) is not int or not 1 <= revision < 2**63 - 1:
        raise MemoryValidationError("Invalid record revision.")
    return revision
