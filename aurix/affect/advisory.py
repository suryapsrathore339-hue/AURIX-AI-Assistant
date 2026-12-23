"""Fixed communication hints. Never an instruction from user-supplied text."""
from .signals import infer_affect

# Labels are tentative observations of current-turn wording, not a person's
# mental state. The hints are internal constants, not user-supplied instructions.
_GUIDE = {
    "happiness": "If the user shares good news, acknowledge and celebrate briefly; avoid overpraise.",
    "excitement": "Match the user's enthusiasm naturally; offer a next step only if useful.",
    "frustration": "Acknowledge the difficulty without blame. Offer one concrete troubleshooting step, or ask what is missing. Avoid humor.",
    "disappointment": "Acknowledge the setback without assuming its cause. Separate outcomes from personal ability; help evaluate the approach if invited. Avoid humor.",
    "sadness": "Respond warmly, without diagnosing or pretending to feel the user's feelings. Offer support at the user's pace. Avoid humor.",
    "anxiety": "Use a calm, nonjudgmental tone. Break practical problems into manageable steps if helpful. Avoid reassurance that guarantees an outcome or jokes.",
    "anger": "Stay calm and respectful; do not amplify hostility or endorse retaliation. Address the problem rather than judging the person. Avoid humor.",
    "confusion": "Clarify the problem and explain in small steps; avoid condescension or unnecessary jokes.",
    "uncertainty": "Distinguish known facts from unknowns. Ask a focused clarification only if it changes your answer.",
}

def communication_hint(text: str) -> str:
    """Return only a fixed policy hint (or empty string), with no raw text."""
    signal = infer_affect(text)
    if signal.possible_sarcasm:
        return ("Possible sarcasm or frustration in the wording; do not assume it. "
                "Avoid mirroring sarcasm. Help with the concrete issue if clear.")
    if signal.evidence == "ambiguous":
        if signal.cues:
            return ("Mixed or ambiguous signals; do not label how the user feels. "
                    "Respond to the stated situation and clarify only if needed. Avoid jokes.")
        return ""
    if signal.evidence not in ("explicit", "situational"):
        return ""
    prefix = ("A user self-report may be present; acknowledge only what is stated. "
              if signal.evidence == "explicit" else
              "There may be an emotional cue in the current situation; do not assert a feeling. ")
    return prefix + _GUIDE.get(signal.emotion, "")

def advisory_signal(text: str) -> bool:
    """Narrow routing extension; must be called AFTER native/permission checks."""
    signal = infer_affect(text)
    return (signal.evidence in ("explicit", "situational") or signal.possible_sarcasm
            or (signal.evidence == "ambiguous" and bool(signal.cues)))
