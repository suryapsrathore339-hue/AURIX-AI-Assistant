from urllib.parse import urlencode

_ENDPOINTS = {"web": "https://www.google.com/search", "youtube": "https://www.youtube.com/results"}

def search_url(engine: str, query: str) -> str:
    if engine not in _ENDPOINTS or not isinstance(query, str) or not query.strip() or len(query) > 300:
        raise ValueError("Invalid search request")
    if any(ord(c) < 32 or ord(c) == 127 for c in query):
        raise ValueError("Control characters are not allowed")
    return _ENDPOINTS[engine] + "?" + urlencode({"q" if engine == "web" else "search_query": query.strip()})
