
"""Evaluate the complete AURIX intent intelligence engine."""

from pathlib import Path

import numpy as np
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    f1_score,
    classification_report,
)

from aurix.intelligence.classifier import IntentClassifier
from aurix.intelligence.features import normalize_text


ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "datasets" / "intents"
MODEL_DIR = ROOT / "models" / "intents"


def evaluate(classifier, dataset, name):

    predictions = [
        classifier.predict(text)
        for text in dataset["text"]
    ]

    actual = dataset["intent"].to_numpy()

    predicted = np.asarray([
        result.intent for result in predictions
    ])

    latencies = np.asarray([
        result.latency_ms for result in predictions
    ])

    unknown = actual == "unknown"
    supported = actual != "unknown"

    accuracy = accuracy_score(actual, predicted)

    macro_f1 = f1_score(
        actual,
        predicted,
        average="macro",
        zero_division=0,
    )

    unknown_rejection = np.mean(
        predicted[unknown] == "unknown"
    )

    supported_accuracy = np.mean(
        predicted[supported] == actual[supported]
    )

    false_acceptances = np.sum(
        predicted[unknown] != "unknown"
    )

    false_rejections = np.sum(
        predicted[supported] == "unknown"
    )

    report = dataset.copy()

    report["predicted"] = predicted

    report["candidate"] = [
        result.candidate_intent for result in predictions
    ]

    report["reason"] = [
        result.reason for result in predictions
    ]

    report["decision_score"] = [
        result.decision_score for result in predictions
    ]

    report["margin"] = [
        result.margin for result in predictions
    ]

    report["latency_ms"] = latencies

    print("\n" + "=" * 65)
    print(f"AURIX EVALUATION: {name.upper()}")
    print("=" * 65)

    print(f"Samples: {len(dataset)}")
    print(f"Accuracy: {accuracy:.4f}")
    print(f"Macro F1: {macro_f1:.4f}")
    print(f"Unknown rejection: {unknown_rejection:.4f}")
    print(f"Supported accuracy: {supported_accuracy:.4f}")
    print(f"False acceptances: {false_acceptances}")
    print(f"False rejections: {false_rejections}")

    print(f"Mean latency: {latencies.mean():.4f} ms")
    print(f"P95 latency: {np.percentile(latencies, 95):.4f} ms")

    print("\nLANGUAGE-WISE ACCURACY")

    for language in ("en", "hinglish", "hi"):

        mask = dataset["language"].to_numpy() == language

        print(
            f"{language}: "
            f"{accuracy_score(actual[mask], predicted[mask]):.4f}"
        )

    print("\nREJECTION REASONS")

    print(report["reason"].value_counts().to_string())

    print("\nCLASSIFICATION REPORT")

    print(
        classification_report(
            actual,
            predicted,
            zero_division=0,
        )
    )

    errors = report[report["intent"] != report["predicted"]]

    print("\nINCORRECT PREDICTIONS")

    columns = [
        "text",
        "intent",
        "predicted",
        "candidate",
        "reason",
        "decision_score",
        "margin",
    ]

    if errors.empty:
        print("No incorrect predictions.")
    else:
        print(
            errors[columns].to_string(
                index=False,
                float_format=lambda x: f"{x:.4f}",
            )
        )

    report.to_csv(
        MODEL_DIR / f"{name}_evaluation.csv",
        index=False,
        encoding="utf-8-sig",
    )


def main():

    validation = pd.read_csv(DATA_DIR / "validation.csv")
    test = pd.read_csv(DATA_DIR / "test.csv")
    challenge = pd.read_csv(DATA_DIR / "challenge.csv")

    original = pd.read_csv(DATA_DIR / "intent_dataset.csv")

    original_texts = {
        normalize_text(text)
        for text in original["text"]
    }

    challenge_texts = [
        normalize_text(text)
        for text in challenge["text"]
    ]

    assert len(challenge_texts) == len(set(challenge_texts))

    overlap = set(challenge_texts) & original_texts

    if overlap:
        raise ValueError(
            f"Challenge dataset overlaps original data: {overlap}"
        )

    print("Challenge dataset exact-overlap check passed.")

    classifier = IntentClassifier(
        score_threshold=-0.60,
        margin_threshold=0.30,
    )

    classifier.load_model()

    print("Intent model loaded successfully.")

    for text in validation["text"].head(10):
        classifier.predict(text)

    evaluate(classifier, validation, "validation")
    evaluate(classifier, test, "test")
    evaluate(classifier, challenge, "challenge")

    print("\nAll evaluation reports saved.")


if __name__ == "__main__":
    main()
