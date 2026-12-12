
"""Optimize AURIX SVM rejection thresholds."""

import json
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd

from sklearn.metrics import accuracy_score, f1_score


ROOT = Path(__file__).resolve().parent.parent
MODEL_DIR = ROOT / "models" / "intents"


def evaluate_thresholds(
    actual,
    predicted,
    scores,
    margins,
    score_threshold,
    margin_threshold,
):

    accepted = (
        (predicted != "unknown")
        & (scores >= score_threshold)
        & (margins >= margin_threshold)
    )

    final = np.where(
        accepted,
        predicted,
        "unknown",
    )

    unknown_mask = actual == "unknown"
    supported_mask = actual != "unknown"

    return {
        "score_threshold": float(score_threshold),
        "margin_threshold": float(margin_threshold),

        "accuracy": float(
            accuracy_score(actual, final)
        ),

        "macro_f1": float(
            f1_score(
                actual,
                final,
                average="macro",
                zero_division=0,
            )
        ),

        "unknown_rejection": float(
            np.mean(final[unknown_mask] == "unknown")
        ),

        "supported_accuracy": float(
            np.mean(
                final[supported_mask]
                == actual[supported_mask]
            )
        ),

        "false_rejection": float(
            np.mean(final[supported_mask] == "unknown")
        ),

        "false_acceptances": int(
            np.sum(final[unknown_mask] != "unknown")
        ),
    }


def main():

    df = pd.read_csv(
        MODEL_DIR / "validation_decision_scores.csv"
    )

    actual = df["intent"].to_numpy()
    predicted = df["predicted"].to_numpy()
    scores = df["decision_score"].to_numpy()
    margins = df["margin"].to_numpy()

    score_thresholds = np.round(
        np.arange(-0.60, 0.81, 0.05),
        2,
    )

    margin_thresholds = np.round(
        np.arange(0.0, 1.51, 0.05),
        2,
    )

    results = []

    start = perf_counter()

    for score_threshold in score_thresholds:

        for margin_threshold in margin_thresholds:

            result = evaluate_thresholds(
                actual,
                predicted,
                scores,
                margins,
                score_threshold,
                margin_threshold,
            )

            results.append(result)

    elapsed = perf_counter() - start

    report = pd.DataFrame(results)

    report["meets_targets"] = (
        (report["macro_f1"] >= 0.90)
        & (report["unknown_rejection"] >= 0.95)
        & (report["supported_accuracy"] >= 0.95)
    )

    report = report.sort_values(
        by=[
            "meets_targets",
            "macro_f1",
            "unknown_rejection",
            "supported_accuracy",
            "false_rejection",
        ],
        ascending=[
            False,
            False,
            False,
            False,
            True,
        ],
    )

    report.to_csv(
        MODEL_DIR / "threshold_benchmark.csv",
        index=False,
    )

    baseline = evaluate_thresholds(
        actual,
        predicted,
        scores,
        margins,
        -np.inf,
        0.0,
    )

    best = report.iloc[0].to_dict()

    print("=" * 65)
    print("AURIX THRESHOLD OPTIMIZATION")
    print("=" * 65)

    print(f"Score candidates: {len(score_thresholds)}")
    print(f"Margin candidates: {len(margin_thresholds)}")
    print(f"Total combinations: {len(report)}")
    print(f"Search time: {elapsed:.4f} seconds")

    print(
        f"Feasible combinations: "
        f"{report['meets_targets'].sum()}"
    )

    print("\nBASELINE VS OPTIMIZED")

    comparison = pd.DataFrame({
        "baseline": baseline,
        "optimized": best,
    })

    print(comparison.to_string())

    print("\nTOP 10 THRESHOLD COMBINATIONS")

    columns = [
        "score_threshold",
        "margin_threshold",
        "macro_f1",
        "unknown_rejection",
        "supported_accuracy",
        "false_acceptances",
    ]

    print(
        report.head(10)[columns].to_string(
            index=False,
            float_format=lambda x: f"{x:.4f}",
        )
    )

    print("\nZERO FALSE ACCEPTANCE CANDIDATES")

    zero_false_acceptance = report[
        report["false_acceptances"] == 0
    ]

    if zero_false_acceptance.empty:
        print("No combination achieved zero false acceptance.")
    else:
        print(
            zero_false_acceptance.head(5)[columns]
            .to_string(
                index=False,
                float_format=lambda x: f"{x:.4f}",
            )
        )

    if not best["meets_targets"]:
        print("\nNo candidate meets all targets.")
        return

    metadata = {
        "model": "svm_default.joblib",
        "score_threshold": float(
            best["score_threshold"]
        ),
        "margin_threshold": float(
            best["margin_threshold"]
        ),
        "validation_macro_f1": float(
            best["macro_f1"]
        ),
        "validation_unknown_rejection": float(
            best["unknown_rejection"]
        ),
        "validation_supported_accuracy": float(
            best["supported_accuracy"]
        ),
        "validation_false_acceptances": int(
            best["false_acceptances"]
        ),
        "selection_dataset": "validation",
        "status": "experimental",
    }

    output = MODEL_DIR / "threshold_config.json"

    output.write_text(
        json.dumps(metadata, indent=4),
        encoding="utf-8",
    )

    print(f"\nThreshold configuration saved: {output}")
    print("Test dataset remains untouched.")


if __name__ == "__main__":
    main()
