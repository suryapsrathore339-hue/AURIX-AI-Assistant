
"""Joint contextual guard and threshold optimization."""

import json
from pathlib import Path
from itertools import product
from time import perf_counter

import joblib
import numpy as np
import pandas as pd

from sklearn.metrics import accuracy_score, f1_score

from aurix.intelligence.guard import (
    inspect_command,
    inspect_context,
)


ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = ROOT / "datasets" / "intents"
MODEL_DIR = ROOT / "models" / "intents" / "v2"

MODEL_PATH = MODEL_DIR / "character_svm_c5.joblib"


def prepare(model, dataset):

    classes = np.asarray(
        model.named_steps["classifier"].classes_
    )

    scores = model.decision_function(
        dataset["text"]
    )

    ranked = np.argsort(scores, axis=1)

    best = ranked[:, -1]
    second = ranked[:, -2]

    indices = np.arange(len(dataset))

    return {
        "actual": dataset["intent"].to_numpy(),
        "candidate": classes[best],
        "score": scores[indices, best],
        "margin": (
            scores[indices, best]
            - scores[indices, second]
        ),
        "guard_v1": np.asarray([
            inspect_command(text).allowed
            for text in dataset["text"]
        ]),
        "guard_v2": np.asarray([
            inspect_context(text).allowed
            for text in dataset["text"]
        ]),
    }


def evaluate(data, guard, score_threshold, margin_threshold):

    accepted = (
        data[guard]
        & (data["candidate"] != "unknown")
        & (data["score"] >= score_threshold)
        & (data["margin"] >= margin_threshold)
    )

    predicted = np.where(
        accepted,
        data["candidate"],
        "unknown",
    )

    actual = data["actual"]

    supported = actual != "unknown"
    unknown = ~supported

    return {
        "accuracy": accuracy_score(
            actual, predicted
        ),
        "macro_f1": f1_score(
            actual,
            predicted,
            average="macro",
            zero_division=0,
        ),
        "unknown_rejection": float(np.mean(
            predicted[unknown] == "unknown"
        )),
        "supported_accuracy": float(np.mean(
            predicted[supported] == actual[supported]
        )),
        "false_acceptances": int(np.sum(
            predicted[unknown] != "unknown"
        )),
        "false_rejections": int(np.sum(
            predicted[supported] == "unknown"
        )),
    }


def main():

    model = joblib.load(MODEL_PATH)

    validation = prepare(
        model,
        pd.read_csv(DATA_DIR / "validation.csv"),
    )

    challenge = prepare(
        model,
        pd.read_csv(DATA_DIR / "challenge.csv"),
    )

    score_values = np.round(
        np.arange(-1.0, 0.81, 0.05),
        2,
    )

    margin_values = np.round(
        np.arange(0.0, 1.51, 0.05),
        2,
    )

    results = []

    start = perf_counter()

    for guard, score, margin in product(
        ("guard_v1", "guard_v2"),
        score_values,
        margin_values,
    ):

        val = evaluate(
            validation,
            guard,
            score,
            margin,
        )

        dev = evaluate(
            challenge,
            guard,
            score,
            margin,
        )

        feasible = (
            val["macro_f1"] >= 0.90
            and val["supported_accuracy"] >= 0.95
            and val["unknown_rejection"] >= 0.95
            and dev["macro_f1"] >= 0.85
            and dev["supported_accuracy"] >= 0.85
            and dev["unknown_rejection"] >= 0.95
        )

        record = {
            "guard": guard,
            "score_threshold": float(score),
            "margin_threshold": float(margin),
            "meets_targets": feasible,
        }

        record.update({
            f"val_{key}": value
            for key, value in val.items()
        })

        record.update({
            f"dev_{key}": value
            for key, value in dev.items()
        })

        results.append(record)

    report = pd.DataFrame(results)

    report = report.sort_values(
        by=[
            "meets_targets",
            "dev_macro_f1",
            "dev_unknown_rejection",
            "dev_supported_accuracy",
            "val_macro_f1",
            "val_unknown_rejection",
        ],
        ascending=False,
    )

    report.to_csv(
        MODEL_DIR / "rejection_optimization.csv",
        index=False,
    )

    best = report.iloc[0]

    print("=" * 70)
    print("AURIX V2 REJECTION OPTIMIZATION")
    print("=" * 70)

    print(f"Configurations: {len(report)}")

    print(
        f"Feasible configurations: "
        f"{report['meets_targets'].sum()}"
    )

    print(
        f"Optimization time: "
        f"{perf_counter() - start:.4f}s"
    )

    columns = [
        "guard",
        "score_threshold",
        "margin_threshold",
        "val_macro_f1",
        "val_unknown_rejection",
        "dev_macro_f1",
        "dev_unknown_rejection",
        "dev_supported_accuracy",
        "meets_targets",
    ]

    print("\nTOP 10 CONFIGURATIONS")

    print(
        report.head(10)[columns].to_string(
            index=False,
            float_format=lambda x: f"{x:.4f}",
        )
    )

    print("\nBEST CONFIGURATION")
    print(best.to_string())

    config = {
        "model": MODEL_PATH.name,
        "guard": str(best["guard"]),
        "score_threshold": float(
            best["score_threshold"]
        ),
        "margin_threshold": float(
            best["margin_threshold"]
        ),
        "development_macro_f1": float(
            best["dev_macro_f1"]
        ),
        "development_unknown_rejection": float(
            best["dev_unknown_rejection"]
        ),
        "development_supported_accuracy": float(
            best["dev_supported_accuracy"]
        ),
        "meets_development_targets": bool(
            best["meets_targets"]
        ),
        "status": "experimental",
        "selection_datasets": [
            "validation.csv",
            "challenge.csv",
        ],
    }

    with open(
        MODEL_DIR / "threshold_config.json",
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            config,
            file,
            indent=4,
        )

    print("\nConfiguration saved.")

    if config["meets_development_targets"]:
        print("All development targets achieved.")
    else:
        print("Further optimization required.")

    print("Fresh holdout evaluation remains pending.")


if __name__ == "__main__":
    main()
