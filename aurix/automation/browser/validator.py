import re
from urllib.parse import urlsplit

_LABEL = re.compile(r"[a-zA-Z](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?|[0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?")

def validate_url(url: str) -> str:
    # Deliberately narrow ASCII DNS policy; no IP literals or local names.
    if not isinstance(url, str) or not 1 <= len(url) <= 2048:
        raise ValueError("Invalid URL length or type")
    if any(ord(c) <= 32 or ord(c) >= 127 for c in url) or "\\" in url:
        raise ValueError("Unsupported URL characters")
    if re.search(r"%(?![0-9a-fA-F]{2})|%(?:0[0-9a-f]|1[0-9a-f]|7f|5c)", url, re.I):
        raise ValueError("Invalid or unsafe encoding")
    parts = urlsplit(url)
    if parts.scheme != "https" or not parts.netloc or "@" in parts.netloc:
        raise ValueError("HTTPS without credentials required")
    host = parts.hostname or ""
    if parts.netloc.lower() not in (host, host + ":443"):
        raise ValueError("Unsupported authority")
    labels = host.split(".")
    if len(host) > 253 or len(labels) < 2 or not all(_LABEL.fullmatch(x) for x in labels):
        raise ValueError("Invalid DNS hostname")
    if not re.fullmatch(r"[a-z]{2,63}", labels[-1]) or labels[-1] in {"local", "localhost", "internal", "lan", "home", "test", "invalid", "example", "onion"}:
        raise ValueError("Unsupported DNS suffix")
    return url
