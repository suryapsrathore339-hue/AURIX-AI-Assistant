
"""Analyze AURIX V3 development errors."""

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from aurix.intelligence.guard import inspect_context


ROOT = Path(__file__).resolve().parent.parent

MODEL = ROOT / "models" / "intents" / "v3"

DATA = ROOT / "datasets" / "intents"


def main():

    bundle = joblib.load(
        MODEL / "two_stage_model.joblib"
    )

    config = json.loads(
        (MODEL / "threshold_config.json")
        .read_text(encoding="utf-8-sig")
    )

    dataset = pd.read_csv(
        DATA / "v2" / "final_holdout.csv"
    )

    X = bundle["extractor"].transform(
        dataset["text"]
    )

    scope = bundle["scope_classifier"]

    scope_index = list(
        scope.classes_
    ).index(1)

    probabilities = scope.predict_proba(
        X
    )[:, scope_index]

    classifier = bundle["intent_classifier"]

    scores = classifier.decision_function(X)

    ranked = np.argsort(scores, axis=1)

    rows = []

    for i, row in enumerate(
        dataset.itertuples(index=False)
    ):

        best = ranked[i, -1]
        second = ranked[i, -2]

        candidate = classifier.classes_[best]

        score = float(scores[i, best])

        margin = float(
            score - scores[i, second]
        )

        probability = float(probabilities[i])

        guard = inspect_context(row.text)

        predicted = "unknown"

        if not guard.allowed:

            reason = guard.reason

        elif probability < config["scope_threshold"]:

            reason = "low_scope_probability"

        elif score < config["score_threshold"]:

            reason = "low_intent_score"

        elif margin < config["margin_threshold"]:

            reason = "low_intent_margin"

        else:

            predicted = candidate
            reason = "accepted"

        rows.append({
            "text": row.text,
            "language": row.language,
            "actual": row.intent,
            "predicted": predicted,
            "candidate": candidate,
            "scope_probability": probability,
            "score": score,
            "margin": margin,
            "reason": reason,
        })

    report = pd.DataFrame(rows)

    errors = report[
        report["actual"] != report["predicted"]
    ]

    false_acceptances = errors[
        errors["actual"] == "unknown"
    ]

    false_rejections = errors[
        (errors["actual"] != "unknown")
        & (errors["predicted"] == "unknown")
    ]

    wrong_intents = errors[
        (errors["actual"] != "unknown")
        & (errors["predicted"] != "unknown")
    ]

    print("=" * 70)
    print("AURIX V3 DEVELOPMENT ERROR ANALYSIS")
    print("=" * 70)

    print(f"Total errors: {len(errors)}")

    print(
        f"False acceptances: "
        f"{len(false_acceptances)}"
    )

    print(
        f"False rejections: "
        f"{len(false_rejections)}"
    )

    print(
        f"Wrong supported intents: "
        f"{len(wrong_intents)}"
    )

    columns = [
        "text",
        "language",
        "actual",
        "predicted",
        "scope_probability",
        "score",
        "margin",
        "reason",
    ]

    for title, frame in [
        ("FALSE ACCEPTANCES", false_acceptances),
        ("FALSE REJECTIONS", false_rejections),
        ("WRONG SUPPORTED INTENTS", wrong_intents),
    ]:

        print(f"\n{title}")

        print(
            frame[columns].to_string(
                index=False,
                float_format=lambda x: f"{x:.4f}",
            )
        )

    print("\nERRORS BY LANGUAGE")

    print(
        errors.groupby("language")
        .size()
        .to_string()
    )

    print("\nFALSE ACCEPTANCES BY PREDICTED INTENT")

    print(
        false_acceptances["predicted"]
        .value_counts()
        .to_string()
    )

    print("\nREJECTION REASONS")

    print(
        report["reason"]
        .value_counts()
        .to_string()
    )

    report.to_csv(
        MODEL / "development_predictions.csv",
        index=False,
        encoding="utf-8-sig",
    )

    errors.to_csv(
        MODEL / "development_errors.csv",
        index=False,
        encoding="utf-8-sig",
    )

    print("\nAnalysis saved.")
    print("No model training performed.")


if __name__ == "__main__":
    main()
