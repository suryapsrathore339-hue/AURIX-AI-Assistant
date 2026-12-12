
"""Optimize the experimental AURIX V3 rejection mechanism."""

import json
from pathlib import Path
from itertools import product
from time import perf_counter

import joblib
import numpy as np
import pandas as pd

from aurix.intelligence.guard import inspect_context


ROOT = Path(__file__).resolve().parent.parent

DATA = ROOT / "datasets" / "intents"
OUTPUT = ROOT / "models" / "intents" / "v3"


def prepare(bundle, dataset, labels):

    X = bundle["extractor"].transform(
        dataset["text"]
    )

    scope = bundle["scope_classifier"]

    supported_index = list(
        scope.classes_
    ).index(1)

    probabilities = scope.predict_proba(
        X
    )[:, supported_index]

    classifier = bundle["intent_classifier"]

    scores = classifier.decision_function(X)

    ranked = np.argsort(scores, axis=1)

    best = ranked[:, -1]
    second = ranked[:, -2]

    indices = np.arange(len(dataset))

    best_scores = scores[indices, best]

    margins = (
        best_scores - scores[indices, second]
    )

    label_map = {
        label: i
        for i, label in enumerate(labels)
    }

    candidates = np.array([
        label_map[label]
        for label in classifier.classes_[best]
    ])

    actual = np.array([
        label_map[label]
        for label in dataset["intent"]
    ])

    guard_mask = np.array([
        inspect_context(text).allowed
        for text in dataset["text"]
    ], dtype=bool)

    return {
        "actual": actual,
        "candidates": candidates,
        "probabilities": probabilities,
        "scores": best_scores,
        "margins": margins,
        "guard": guard_mask,
        "unknown": label_map["unknown"],
        "n_classes": len(labels),
    }


def evaluate(data, scope_t, score_t, margin_t):

    accepted = (
        data["guard"]
        & (data["probabilities"] >= scope_t)
        & (data["scores"] >= score_t)
        & (data["margins"] >= margin_t)
    )

    predicted = np.where(
        accepted,
        data["candidates"],
        data["unknown"],
    )

    actual = data["actual"]

    n = data["n_classes"]

    # Fast confusion matrix using integer encoding.

    matrix = np.bincount(
        actual * n + predicted,
        minlength=n * n,
    ).reshape(n, n)

    tp = np.diag(matrix)

    actual_counts = matrix.sum(axis=1)
    predicted_counts = matrix.sum(axis=0)

    denominator = (
        actual_counts + predicted_counts
    )

    f1 = np.divide(
        2 * tp,
        denominator,
        out=np.zeros(n, dtype=float),
        where=denominator != 0,
    )

    supported = actual != data["unknown"]
    unknown = ~supported

    correct = actual == predicted

    return {
        "accuracy": float(correct.mean()),

        "macro_f1": float(f1.mean()),

        "supported_accuracy": float(
            correct[supported].mean()
        ),

        "unknown_rejection": float(
            correct[unknown].mean()
        ),

        "false_acceptances": int(
            (unknown & accepted).sum()
        ),

        "false_rejections": int(
            (supported & ~accepted).sum()
        ),
    }


def main():

    start = perf_counter()

    bundle = joblib.load(
        OUTPUT / "two_stage_model.joblib"
    )

    validation = pd.read_csv(
        DATA / "validation.csv"
    )

    challenge = pd.read_csv(
        DATA / "challenge.csv"
    )

    # The former holdout is now development data.
    # It is no longer an independent final test.

    development = pd.read_csv(
        DATA / "v2" / "final_holdout.csv"
    )

    labels = sorted(
        set(
            bundle["intent_classifier"].classes_
        ) | {"unknown"}
    )

    print("=" * 70)
    print("AURIX V3 THRESHOLD OPTIMIZATION")
    print("=" * 70)

    print("\nPrecomputing model outputs...")

    val = prepare(bundle, validation, labels)

    ch = prepare(bundle, challenge, labels)

    dev = prepare(bundle, development, labels)

    scope_values = np.round(
        np.arange(0.10, 0.951, 0.05), 2
    )

    score_values = np.round(
        np.arange(-1.0, 1.001, 0.10), 2
    )

    margin_values = np.round(
        np.arange(0.0, 1.501, 0.05), 2
    )

    combinations = list(product(
        scope_values,
        score_values,
        margin_values,
    ))

    print(f"Combinations: {len(combinations)}")

    results = []

    for scope_t, score_t, margin_t in combinations:

        vm = evaluate(
            val, scope_t, score_t, margin_t
        )

        cm = evaluate(
            ch, scope_t, score_t, margin_t
        )

        dm = evaluate(
            dev, scope_t, score_t, margin_t
        )

        validation_pass = (
            vm["macro_f1"] >= 0.90
            and vm["supported_accuracy"] >= 0.95
            and vm["unknown_rejection"] >= 0.95
        )

        challenge_pass = (
            cm["macro_f1"] >= 0.85
            and cm["supported_accuracy"] >= 0.85
            and cm["unknown_rejection"] >= 0.95
        )

        development_pass = (
            dm["macro_f1"] >= 0.85
            and dm["supported_accuracy"] >= 0.85
            and dm["unknown_rejection"] >= 0.95
        )

        # Quantify the total shortfall when
        # no configuration meets every target.

        shortfall = sum([
            max(0, 0.90 - vm["macro_f1"]),
            max(0, 0.95 - vm["supported_accuracy"]),
            max(0, 0.95 - vm["unknown_rejection"]),

            max(0, 0.85 - cm["macro_f1"]),
            max(0, 0.85 - cm["supported_accuracy"]),
            max(0, 0.95 - cm["unknown_rejection"]),

            max(0, 0.85 - dm["macro_f1"]),
            max(0, 0.85 - dm["supported_accuracy"]),
            max(0, 0.95 - dm["unknown_rejection"]),
        ])

        results.append({
            "scope_threshold": float(scope_t),
            "score_threshold": float(score_t),
            "margin_threshold": float(margin_t),

            "validation_pass": validation_pass,
            "challenge_pass": challenge_pass,
            "development_pass": development_pass,

            "meets_targets": (
                validation_pass
                and challenge_pass
                and development_pass
            ),

            "shortfall": shortfall,

            **{
                f"val_{k}": v
                for k, v in vm.items()
            },

            **{
                f"challenge_{k}": v
                for k, v in cm.items()
            },

            **{
                f"dev_{k}": v
                for k, v in dm.items()
            },
        })

    report = pd.DataFrame(results)

    report = report.sort_values(
        by=[
            "meets_targets",
            "shortfall",
            "dev_macro_f1",
            "dev_unknown_rejection",
            "dev_supported_accuracy",
        ],
        ascending=[
            False,
            True,
            False,
            False,
            False,
        ],
    ).reset_index(drop=True)

    report.to_csv(
        OUTPUT / "threshold_optimization.csv",
        index=False,
    )

    feasible = report[
        report["meets_targets"]
    ]

    print(
        f"\nFeasible configurations: "
        f"{len(feasible)}"
    )

    columns = [
        "scope_threshold",
        "score_threshold",
        "margin_threshold",
        "val_macro_f1",
        "challenge_macro_f1",
        "dev_macro_f1",
        "dev_supported_accuracy",
        "dev_unknown_rejection",
        "dev_false_acceptances",
        "shortfall",
        "meets_targets",
    ]

    print("\nTOP 10 CONFIGURATIONS")

    print(
        report[columns].head(10).to_string(
            index=False,
            float_format=lambda x: f"{x:.4f}",
        )
    )

    best = report.iloc[0]

    config = {
        "model": "two_stage_model.joblib",
        "guard": "guard_v2",

        "scope_threshold": float(
            best["scope_threshold"]
        ),

        "score_threshold": float(
            best["score_threshold"]
        ),

        "margin_threshold": float(
            best["margin_threshold"]
        ),

        "development_macro_f1": float(
            best["dev_macro_f1"]
        ),

        "development_supported_accuracy": float(
            best["dev_supported_accuracy"]
        ),

        "development_unknown_rejection": float(
            best["dev_unknown_rejection"]
        ),

        "meets_development_targets": bool(
            best["meets_targets"]
        ),

        "status": "experimental",
    }

    with open(
        OUTPUT / "threshold_config.json",
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(config, file, indent=4)

    print("\nSELECTED CONFIGURATION")

    print(json.dumps(config, indent=4))

    print(
        f"\nOptimization time: "
        f"{perf_counter() - start:.4f}s"
    )

    if feasible.empty:

        print(
            "No configuration meets all targets."
        )

        print(
            "Selected configuration minimizes "
            "the combined target shortfall."
        )

    else:

        print(
            "Development targets satisfied."
        )

    print("V2 remains unchanged.")


if __name__ == "__main__":
    main()
