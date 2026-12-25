"""Bounded arithmetic and non-executing syntax checks for advisory replies."""
import ast
import math
import re

_FACTORIAL = re.compile(r'(?:what is |calculate |compute |find )?(\d{1,2})(?:!| factorial)(?:[?.])?', re.I)
_HINDI = re.compile(r'(\d{1,2})\s*(?:का फैक्टोरियल बताओ|ka factorial batao)[?।.]?', re.I)

def exact_math(text, language):
    match = _FACTORIAL.fullmatch(text.strip()) or _HINDI.fullmatch(text.strip())
    if not match:
        return None
    n = int(match[1])
    if n > 50:
        return None
    value = math.factorial(n)
    return f'{n}! = {value}.'


def python_syntax_valid(answer):
    # Only explicitly labelled Python fences. Never execute generated code.
    for match in re.finditer(r'^```(?:python|py)[ \t]*\r?\n(.*?)^```[ \t]*$', answer, re.M | re.S | re.I):
        try:
            ast.parse(match[1])
        except (SyntaxError, ValueError, RecursionError):
            return False
    return True
