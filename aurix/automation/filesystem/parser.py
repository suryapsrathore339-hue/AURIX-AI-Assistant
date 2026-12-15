"""Strict typed filesystem grammar; no shell interpretation."""
import re
from dataclasses import dataclass

@dataclass(frozen=True, slots=True)
class Request:
    operation: str
    root: str = ''
    source: str = ''
    destination: str = ''

ROOT = r'([a-zA-Z_][a-zA-Z_0-9]*)'
PATH = r'"([^"\r\n]+)"'
PATTERNS = [(op, re.compile(pattern + r' in ' + ROOT, re.I)) for op, pattern in (
    ('extension', r'find ([a-zA-Z0-9]{1,10}) files'),
    ('search', r'find ([^"\r\n]+?)'),
    ('recent', r'recent files'), ('largest', r'large files'),
    ('list', r'show files'), ('info', r'file info '+PATH),
    ('open', r'open file '+PATH), ('mkdir', r'create folder '+PATH),
    ('copy', r'copy '+PATH+r' to '+PATH),
    ('move', r'move '+PATH+r' to '+PATH),
    ('rename', r'rename '+PATH+r' to '+PATH),
)]
PREFIX = re.compile(r'^(?:find|recent files|large files|show files|file info|open file|create folder|copy|move|rename|delete|show authorized folders)(?:\s|$)',re.I)

def parse(text):
    if not isinstance(text,str) or len(text)>500:
        return None
    text=text.strip()
    if not PREFIX.match(text):
        return None
    if any(ord(c)<32 or ord(c)==127 for c in text):
        raise ValueError('Invalid command characters')
    if text.casefold()=='show authorized folders':
        return Request('roots')
    for op, pattern in PATTERNS:
        match=pattern.fullmatch(text)
        if match:
            *args, root=match.groups()
            return Request(op,root.casefold(),*args)
    raise ValueError('Unsupported filesystem syntax')
