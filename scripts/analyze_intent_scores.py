
"""Analyze decision scores of the leading AURIX classifier."""

from pathlib import Path

import joblib
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
MODEL_DIR = ROOT / "models" / "intents"
DATA_DIR = ROOT / "datasets" / "intents"


def main():

    pipeline = joblib.load(
        MODEL_DIR / "svm_default.joblib"
    )

    validation = pd.read_csv(
        DATA_DIR / "validation.csv"
    )

    scores = pipeline.decision_function(
        validation["text"]
    )

    classes = pipeline.named_steps[
        "classifier"
    ].classes_

    ranked = np.argsort(scores, axis=1)

    best_indices = ranked[:, -1]
    second_indices = ranked[:, -2]

    rows = np.arange(len(validation))

    best_scores = scores[rows, best_indices]
    second_scores = scores[rows, second_indices]

    report = validation.copy()

    report["predicted"] = classes[best_indices]
    report["second_intent"] = classes[second_indices]
    report["decision_score"] = best_scores
    report["margin"] = best_scores - second_scores

    report["correct"] = (
        report["intent"] == report["predicted"]
    )

    columns = [
        "text",
        "intent",
        "predicted",
        "second_intent",
        "decision_score",
        "margin",
    ]

    print("=" * 65)
    print("AURIX SVM DECISION SCORE ANALYSIS")
    print("=" * 65)

    errors = report[~report["correct"]]

    print(f"\nIncorrect predictions: {len(errors)}")

    print(
        errors[columns].to_string(
            index=False,
            float_format=lambda x: f"{x:.4f}",
        )
    )

    supported_correct = report[
        report["correct"]
        & (report["intent"] != "unknown")
    ]

    unknown_accepted = report[
        (report["intent"] == "unknown")
        & (report["predicted"] != "unknown")
    ]

    print("\nCORRECT SUPPORTED COMMANDS")

    print(
        supported_correct[
            ["decision_score", "margin"]
        ].describe().to_string()
    )

    print("\nINCORRECTLY ACCEPTED UNKNOWN COMMANDS")

    print(
        unknown_accepted[
            ["decision_score", "margin"]
        ].describe().to_string()
    )

    print("\nLOWEST MARGIN SUPPORTED COMMANDS")

    print(
        supported_correct.nsmallest(
            10, "margin"
        )[columns].to_string(
            index=False,
            float_format=lambda x: f"{x:.4f}",
        )
    )

    report.to_csv(
        MODEL_DIR / "validation_decision_scores.csv",
        index=False,
        encoding="utf-8-sig",
    )

    print("\nValidation decision scores saved.")
    print("Test dataset remains untouched.")


if __name__ == "__main__":
    main()
