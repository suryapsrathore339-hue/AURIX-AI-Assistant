
"""Lightweight multilingual text processing for AURIX."""

import re
import unicodedata


def normalize_text(text: str) -> str:
    """Normalize text while preserving Hindi characters."""

    text = unicodedata.normalize("NFKC", text)
    text = text.casefold().strip()

    text = text.replace("\u2019", "'")
    text = re.sub(r"[.,!?;:\u0964]+", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def tokenize_text(text: str) -> list[str]:
    """Preserve complete multilingual words."""

    return text.split()
