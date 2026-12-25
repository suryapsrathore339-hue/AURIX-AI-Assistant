"""Budgeted lexical relevance and explicit continuity; no embeddings or persistent data."""
import re
import unicodedata

from .working_memory import (
    MAX_PAIRS, MAX_PROMPT_HISTORY_BYTES, MAX_HISTORY_BYTES, turn_size,
)

_STOP = frozenset("""
a an the of to for in on by with and or is are was were be been being
i me my you your we our it its this that these those they them their he she
what why when where who which how can could would should do does did
about explain define tell give example examples please simple simply
compare difference between using use more short shorter simpler
english hindi hinglish devanagari roman script language
kya hai hain ho hota hoti kaise kaam karta karti ka ki ke ko se mein me
mujhe aap aapka aapki iska uska iski uski aur phir samjhao batao
क्या है हैं कैसे का की के को से में मुझे आप इसका उसकी और बताओ समझाओ
""".split())
# A discourse pointer means the latest answer is the anchor. This is a
# deliberate heuristic, not general coreference resolution.
_ANAPHORA = re.compile(
    r"\b(?:it|its|that|this|they|their|them|those|these|iska|iski|uska|uski|isliye)\b"
    r"|इसका|इसकी|उसका|उसकी|इसे|उसे", re.I)
_REWRITE = re.compile(
    r"^\s*(?:(?:in )?(?:english|hindi|hinglish)(?: mein| me)?(?: samjhao)?"
    r"|(?:make|say|explain) (?:it|that) (?:shorter|simpler|in (?:english|hindi|hinglish))"
    r"|summarize (?:it|that|the last answer)|translate (?:it|that))\s*[?.!]*\s*$", re.I)
_CONTINUE = re.compile(
    r"^(?:give (?:me )?(?:an? |another )?(?:simple |practical |short )?example|continue|go on|tell me more|"
    r"explain (?:that|it)|why is that|how so|(?:aur|phir)\b)", re.I)
MAX_SELECTED = 3


def terms(text):
    """NFKC/casefold; retain Unicode combining marks attached to words."""
    value = unicodedata.normalize("NFKC", text).casefold()
    tokens, current = [], []
    for ch in value:
        category = unicodedata.category(ch)
        if category[0] in ("L", "N") or (current and category[0] == "M") or (current and ch in "+#"):
            current.append(ch)
        elif current:
            tokens.append("".join(current))
            current.clear()
    if current:
        tokens.append("".join(current))
    return frozenset(word for word in tokens if word not in _STOP and len(word) >= 2)


def _score(query_terms, question_terms, answer_terms):
    # Stronger weight for user-authored terms than unverified generated text.
    if not query_terms:
        return 0
    return 3 * len(query_terms & question_terms) + len(query_terms & answer_terms)


def select_relevant(query, history, *, byte_budget=MAX_PROMPT_HISTORY_BYTES):
    """Select up to 3 whole pairs; output in original chronological order.

    Explicit rewrites use only the latest pair. Anaphoric continuations anchor
    on the latest pair and optionally include lexically related earlier turns.
    Independent queries select lexical matches only (no default irrelevant history).
    Recency breaks score ties.
    """
    if (type(query) is not str or not query.strip() or len(query) > 2000
            or type(history) is not tuple or len(history) > MAX_PAIRS
            or type(byte_budget) is not int or not 0 <= byte_budget <= MAX_HISTORY_BYTES):
        raise ValueError("Invalid selection request")
    sizes = [turn_size(t) for t in history]
    if not history:
        return ()
    if _REWRITE.fullmatch(query):
        return (history[-1],) if sizes[-1] <= byte_budget else ()
    q = terms(query)
    indexed = [(terms(t.question), terms(t.answer)) for t in history]
    latest = len(history) - 1
    anchored = bool(_ANAPHORA.search(query) or _CONTINUE.search(query))
    # A short referential query needs the last exchange; do not quietly
    # substitute an older unrelated one if that anchor exceeds the budget.
    if anchored and sizes[latest] > byte_budget:
        return ()
    chosen = [latest] if anchored else []
    remaining = byte_budget - (sizes[latest] if anchored else 0)
    if anchored:
        q = q | indexed[latest][0] | indexed[latest][1]
    scores = [(_score(q, qt, at), i) for i, (qt, at) in enumerate(indexed) if i not in chosen]
    for score, index in sorted(scores, reverse=True):
        if score <= 0 or len(chosen) >= MAX_SELECTED:
            break
        if sizes[index] <= remaining:
            chosen.append(index)
            remaining -= sizes[index]
    return tuple(history[index] for index in sorted(chosen))
