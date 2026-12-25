"""Normalize punctuation only for exact registered read-only commands."""
from aurix.core.command import PermissionLevel


def normalize_spoken_command(text, registry):
    candidate = text.rstrip('.!?।').strip()
    if candidate == text or not candidate or any(not c.isprintable() for c in text):
        return text
    command = registry.get(candidate)
    if command is not None and command.permission is PermissionLevel.READ_ONLY:
        return candidate
    return text
