"""Bounded literal keyword and key-prefix queries (no raw FTS syntax)."""
import re
from .models import MemoryValidationError
from .validation import _safe_text, _reject_sensitive

def keyword_expression(query):
    query = _safe_text(query, 200)
    _reject_sensitive(query)
    tokens = re.findall(r"[^\W_]+", query, flags=re.UNICODE)
    if not 1 <= len(tokens) <= 8 or any(len(t) > 64 for t in tokens):
        raise MemoryValidationError("Provide one to eight bounded search terms.")
    # All terms are literal quoted strings, joined by implicit AND.
    return " ".join('"' + t + '"' for t in tokens)

def prefix_bounds(prefix):
    prefix = _safe_text(prefix, 80)
    _reject_sensitive(prefix)
    if not prefix.isascii():
        raise MemoryValidationError("Invalid key prefix.")
    prefix = prefix.lower()
    if not re.fullmatch(r"[a-z][a-z0-9._ -]*", prefix):
        raise MemoryValidationError("Invalid key prefix.")
    return prefix, prefix[:-1] + chr(ord(prefix[-1]) + 1)
