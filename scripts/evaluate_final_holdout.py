
"""Evaluate the frozen AURIX v2 intent classifier."""

import hashlib
import json
from pathlib import Path
from time import perf_counter

import joblib
import numpy as np
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
)

from aurix.intelligence.guard import inspect_context
from aurix.intelligence.features import normalize_text


ROOT = Path(__file__).resolve().parent.parent

DATA = ROOT / "datasets" / "intents"
MODEL_DIR = ROOT / "models" / "intents" / "v2"

HOLDOUT = DATA / "v2" / "final_holdout.csv"


def sha256(path):

    return hashlib.sha256(
        path.read_bytes()
    ).hexdigest().upper()


def verify_frozen_components():

    manifest = json.loads(
        (MODEL_DIR / "frozen_manifest.json")
        .read_text(encoding="utf-8-sig")
    )

    required = {
        "character_svm_c5.joblib",
        "threshold_config.json",
        "guard.py",
        "features.py",
    }

    verified = set()

    for entry in manifest:

        path = Path(entry["Path"])

        if sha256(path) != entry["Hash"].upper():
            raise RuntimeError(
                f"Frozen component changed: {path}"
            )

        verified.add(path.name)

        print(f"[VERIFIED] {path.name}")

    if not required.issubset(verified):
        raise RuntimeError("Incomplete freeze manifest")


def verify_holdout(dataset):

    assert len(dataset) == 300

    normalized = dataset["text"].map(
        normalize_text
    )

    assert not normalized.duplicated().any()

    for filename in [
        "v2/train.csv",
        "validation.csv",
        "test.csv",
        "challenge.csv",
    ]:

        previous = pd.read_csv(DATA / filename)

        protected = set(
            previous["text"].map(normalize_text)
        )

        assert not normalized.isin(protected).any(), (
            f"Overlap with {filename}"
        )

    print("[VERIFIED] Holdout integrity")


def predict(model, classes, text, config):

    start = perf_counter()

    guard = inspect_context(text)

    candidate = "unknown"
    second_intent = "unknown"

    score = None
    margin = None

    if not guard.allowed:

        predicted = "unknown"
        reason = guard.reason

    else:

        scores = np.asarray(
            model.decision_function([text])
        )[0]

        if not np.isfinite(scores).all():
            raise RuntimeError(
                "Invalid decision scores"
            )

        ranked = np.argsort(scores)

        best = ranked[-1]
        second = ranked[-2]

        candidate = str(classes[best])
        second_intent = str(classes[second])

        score = float(scores[best])

        margin = float(
            scores[best] - scores[second]
        )

        if candidate == "unknown":

            predicted = "unknown"
            reason = "model_unknown"

        elif score < config["score_threshold"]:

            predicted = "unknown"
            reason = "low_score"

        elif margin < config["margin_threshold"]:

            predicted = "unknown"
            reason = "low_margin"

        else:

            predicted = candidate
            reason = "accepted"

    latency = (
        perf_counter() - start
    ) * 1000

    return {
        "predicted": predicted,
        "candidate": candidate,
        "second_intent": second_intent,
        "score": score,
        "margin": margin,
        "reason": reason,
        "latency_ms": latency,
    }


def calculate_metrics(report):

    actual = report["actual"]
    predicted = report["predicted"]

    supported = actual != "unknown"
    unknown = ~supported

    correct = actual == predicted

    return {
        "samples": len(report),

        "correct": int(correct.sum()),

        "accuracy": float(
            accuracy_score(actual, predicted)
        ),

        "macro_f1": float(
            f1_score(
                actual,
                predicted,
                average="macro",
                zero_division=0,
            )
        ),

        "supported_accuracy": float(
            correct[supported].mean()
        ),

        "unknown_rejection": float(
            (predicted[unknown] == "unknown").mean()
        ),

        "false_acceptances": int(
            (unknown & (predicted != "unknown")).sum()
        ),

        "false_rejections": int(
            (supported & (predicted == "unknown")).sum()
        ),

        "wrong_supported_intents": int(
            (
                supported
                & (predicted != "unknown")
                & ~correct
            ).sum()
        ),

        "mean_latency_ms": float(
            report["latency_ms"].mean()
        ),

        "median_latency_ms": float(
            report["latency_ms"].median()
        ),

        "p95_latency_ms": float(
            np.percentile(
                report["latency_ms"], 95
            )
        ),

        "max_latency_ms": float(
            report["latency_ms"].max()
        ),
    }


def main():

    print("=" * 70)
    print("AURIX FINAL FROZEN HOLDOUT EVALUATION")
    print("=" * 70)

    verify_frozen_components()

    holdout_hash = sha256(HOLDOUT)

    config = json.loads(
        (MODEL_DIR / "threshold_config.json")
        .read_text(encoding="utf-8")
    )

    assert config["status"] == "frozen_for_holdout"
    assert config["guard"] == "guard_v2"
    assert config["score_threshold"] == -1.0
    assert config["margin_threshold"] == 0.20
    assert config["model"] == "character_svm_c5.joblib"

    dataset = pd.read_csv(HOLDOUT)

    verify_holdout(dataset)

    model_path = MODEL_DIR / config["model"]

    start = perf_counter()

    model = joblib.load(model_path)

    load_time = perf_counter() - start

    classes = np.asarray(
        model.named_steps["classifier"].classes_
    )

    assert set(classes) == set(dataset["intent"])

    print(f"\nModel load time: {load_time:.4f}s")

    print(
        f"Model size: "
        f"{model_path.stat().st_size / 1024:.2f} KiB"
    )

    print(f"Holdout SHA256: {holdout_hash}")

    # Warm up using development data only.

    warmup = pd.read_csv(
        DATA / "validation.csv"
    )

    for text in warmup["text"].head(20):

        predict(model, classes, text, config)

    rows = []

    for row in dataset.itertuples(index=False):

        result = predict(
            model,
            classes,
            row.text,
            config,
        )

        rows.append({
            "text": row.text,
            "actual": row.intent,
            "language": row.language,
            **result,
        })

    report = pd.DataFrame(rows)

    report["correct"] = (
        report["actual"] == report["predicted"]
    )

    metrics = calculate_metrics(report)

    print("\nOVERALL PERFORMANCE")

    for key, value in metrics.items():

        if isinstance(value, float):
            print(f"{key:30s}: {value:.4f}")
        else:
            print(f"{key:30s}: {value}")

    print("\nLANGUAGE PERFORMANCE")

    language_results = []

    for language, group in report.groupby("language"):

        result = calculate_metrics(group)

        language_results.append({
            "language": language,
            **result,
        })

    language_report = pd.DataFrame(
        language_results
    )

    print(
        language_report[[
            "language",
            "samples",
            "accuracy",
            "macro_f1",
            "supported_accuracy",
            "unknown_rejection",
            "p95_latency_ms",
        ]].to_string(
            index=False,
            float_format=lambda x: f"{x:.4f}",
        )
    )

    print("\nCLASSIFICATION REPORT")

    print(
        classification_report(
            report["actual"],
            report["predicted"],
            labels=classes,
            digits=4,
            zero_division=0,
        )
    )

    matrix = pd.DataFrame(
        confusion_matrix(
            report["actual"],
            report["predicted"],
            labels=classes,
        ),
        index=classes,
        columns=classes,
    )

    errors = report[~report["correct"]]

    print("\nINCORRECT PREDICTIONS")

    print(
        errors[[
            "text",
            "language",
            "actual",
            "predicted",
            "score",
            "margin",
            "reason",
        ]].to_string(
            index=False,
            float_format=lambda x: f"{x:.4f}",
        )
    )

    print("\nREJECTION REASONS")

    print(
        report["reason"]
        .value_counts()
        .to_string()
    )

    targets = {
        "macro_f1": metrics["macro_f1"] >= 0.85,

        "supported_accuracy":
            metrics["supported_accuracy"] >= 0.85,

        "unknown_rejection":
            metrics["unknown_rejection"] >= 0.95,

        "p95_latency":
            metrics["p95_latency_ms"] < 20.0,
    }

    print("\nACCEPTANCE CRITERIA")

    for name, passed in targets.items():

        status = "PASS" if passed else "FAIL"

        print(f"[{status}] {name}")

    # Verify components again after evaluation.

    print("\nPOST-EVALUATION INTEGRITY")

    verify_frozen_components()

    assert sha256(HOLDOUT) == holdout_hash

    report.to_csv(
        MODEL_DIR / "final_holdout_results.csv",
        index=False,
        encoding="utf-8-sig",
    )

    errors.to_csv(
        MODEL_DIR / "final_holdout_errors.csv",
        index=False,
        encoding="utf-8-sig",
    )

    language_report.to_csv(
        MODEL_DIR / "final_language_metrics.csv",
        index=False,
    )

    matrix.to_csv(
        MODEL_DIR / "final_confusion_matrix.csv"
    )

    summary = {
        "metrics": metrics,
        "targets": targets,
        "all_targets_passed": all(targets.values()),
        "model_load_seconds": load_time,
        "holdout_sha256": holdout_hash,
        "evaluation_type": "assistant_authored_holdout",
        "configuration": config,
    }

    with open(
        MODEL_DIR / "final_evaluation_summary.json",
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(summary, file, indent=4)

    print("\n" + "=" * 70)

    if all(targets.values()):

        print("ALL FINAL PERFORMANCE TARGETS PASSED")

    else:

        print("ONE OR MORE FINAL TARGETS NOT MET")

    print("Frozen components remain unchanged.")
    print("Evaluation reports saved.")
    print("=" * 70)


if __name__ == "__main__":
    main()
