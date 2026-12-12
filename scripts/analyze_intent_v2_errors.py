
"""Analyze development errors of the AURIX v2 candidate."""

from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from aurix.intelligence.guard import inspect_command


ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = ROOT / "datasets" / "intents"
MODEL_DIR = ROOT / "models" / "intents" / "v2"


def main():

    model = joblib.load(
        MODEL_DIR / "character_svm_c5.joblib"
    )

    dataset = pd.read_csv(
        DATA_DIR / "challenge.csv"
    )

    classes = np.asarray(
        model.named_steps["classifier"].classes_
    )

    scores = model.decision_function(
        dataset["text"]
    )

    ranked = np.argsort(scores, axis=1)

    rows = []

    for index, row in enumerate(
        dataset.itertuples(index=False)
    ):

        best = ranked[index, -1]
        second = ranked[index, -2]

        candidate = str(classes[best])

        score = float(scores[index, best])

        margin = float(
            scores[index, best]
            - scores[index, second]
        )

        guard = inspect_command(row.text)

        predicted = (
            candidate
            if guard.allowed
            else "unknown"
        )

        rows.append({
            "text": row.text,
            "actual": row.intent,
            "predicted": predicted,
            "candidate": candidate,
            "second_intent": str(classes[second]),
            "score": score,
            "margin": margin,
            "guard_allowed": guard.allowed,
            "guard_reason": guard.reason,
            "correct": predicted == row.intent,
        })

    report = pd.DataFrame(rows)

    errors = report[~report["correct"]]

    false_acceptances = report[
        (report["actual"] == "unknown")
        & (report["predicted"] != "unknown")
    ]

    supported_correct = report[
        (report["actual"] != "unknown")
        & report["correct"]
    ]

    print("=" * 65)
    print("AURIX V2 ERROR ANALYSIS")
    print("=" * 65)

    print(f"Samples: {len(report)}")
    print(f"Correct: {report['correct'].sum()}")
    print(f"Errors: {len(errors)}")

    columns = [
        "text",
        "actual",
        "predicted",
        "second_intent",
        "score",
        "margin",
        "guard_reason",
    ]

    print("\nALL INCORRECT PREDICTIONS")

    print(
        errors[columns].to_string(
            index=False,
            float_format=lambda x: f"{x:.4f}",
        )
    )

    print("\nFALSE ACCEPTANCES")

    print(
        false_acceptances[columns].to_string(
            index=False,
            float_format=lambda x: f"{x:.4f}",
        )
    )

    print("\nCORRECT SUPPORTED SCORE DISTRIBUTION")

    print(
        supported_correct[
            ["score", "margin"]
        ].describe().to_string()
    )

    print("\nFALSE ACCEPTANCE SCORE DISTRIBUTION")

    print(
        false_acceptances[
            ["score", "margin"]
        ].describe().to_string()
    )

    print("\nLOWEST MARGIN CORRECT SUPPORTED COMMANDS")

    print(
        supported_correct
        .nsmallest(10, "margin")[columns]
        .to_string(
            index=False,
            float_format=lambda x: f"{x:.4f}",
        )
    )

    report.to_csv(
        MODEL_DIR / "development_decision_scores.csv",
        index=False,
        encoding="utf-8-sig",
    )

    print("\nAnalysis report saved.")


if __name__ == "__main__":
    main()
