
"""Standalone V4 classifier smoke test."""

from aurix.intelligence.two_stage import (
    TwoStageIntentClassifier,
)


def main():

    classifier = TwoStageIntentClassifier()

    examples = [
        "How much battery is remaining",
        "Show my current processor usage",
        "Meri RAM kitni use ho rahi hai",
        "अभी कितने बजे हैं",
        "आपका नाम क्या है",
        "What commands can you understand",
        "Delete all my files",
        "Don't check my battery",
        "What is the weather today",
        "Tell me the time in Berlin",
        "Explain the concept of memory",
        "",
    ]

    print("=" * 65)
    print("AURIX V4 CLASSIFIER SMOKE TEST")
    print("=" * 65)

    print(
        f"Initially loaded: {classifier.is_loaded}"
    )

    for text in examples:

        prediction = classifier.predict(text)

        print(f"\nInput: {text!r}")

        print(f"Intent: {prediction.intent}")

        print(
            f"Accepted: {prediction.accepted}"
        )

        print(
            f"Scope: "
            f"{prediction.scope_probability:.4f}"
        )

        print(
            f"Score: "
            f"{prediction.decision_score:.4f}"
        )

        print(
            f"Margin: {prediction.margin:.4f}"
        )

        print(f"Reason: {prediction.reason}")

        print(
            f"Latency: "
            f"{prediction.latency_ms:.4f} ms"
        )

        assert prediction.reason != "classification_error"

    blocked = [
        "Delete all my files",
        "Don't check my battery",
        "What is the weather today",
        "Explain the concept of memory",
        "",
    ]

    for text in blocked:

        prediction = classifier.predict(text)

        assert not prediction.accepted
        assert prediction.is_unknown

    assert classifier.is_loaded

    print("\nGuard assertions: PASS")
    print("Lazy model loading: PASS")
    print("No commands executed.")


if __name__ == "__main__":
    main()
