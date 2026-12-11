"""Experimental read-only command suggestions; never executes commands."""
import re

PATTERNS = {
    "cpu": r"(?:the )?(?:cpu|processor) (?:usage|utilization|load|status)",
    "ram": r"(?:ram|memory) (?:usage|status)|(?:available|free) memory",
    "battery": r"battery (?:status|level|percentage|is remaining)",
    "disk": r"(?:disk|storage) (?:space|usage|capacity|(?:is )?available)",
    "system status": r"system (?:information|status|details)",
    "time": r"(?:the )?(?:current )?time",
    "date": r"(?:the )?(?:current |todays )?date",
}
PREFIX = r"(?:(?:please )?(?:check|show|display|tell me|give me|what is|how much|can you show|could you show) |(?:xp|next|pro) )?"


def recover_command(text: str) -> str | None:
    if not isinstance(text, str) or len(text) > 500:
        return None
    text = text.lower().replace("’", "'")
    text = re.sub(r"n't\b", " not", text).replace("'", "")
    text = " ".join(re.findall(r"[a-z0-9]+", text))
    matches = [name for name, pattern in PATTERNS.items()
               if re.fullmatch(PREFIX + "(?:" + pattern + ")", text)]
    return matches[0] if len(matches) == 1 else None
