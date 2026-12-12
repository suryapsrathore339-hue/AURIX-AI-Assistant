
"""Train and compare AURIX intent classifiers."""

from pathlib import Path
from time import perf_counter

import joblib
import numpy as np
import pandas as pd

from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
)

from aurix.intelligence.features import (
    build_feature_extractor,
)


SEED = 42

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "datasets" / "intents"
MODEL_DIR = ROOT / "models" / "intents"


def build_models():
    """Return four candidate classifiers."""

    return {
        "logistic_default": LogisticRegression(
            C=1.0,
            max_iter=2000,
            random_state=SEED,
        ),

        "logistic_balanced": LogisticRegression(
            C=1.0,
            max_iter=2000,
            class_weight="balanced",
            random_state=SEED,
        ),

        "svm_default": LinearSVC(
            C=1.0,
            max_iter=5000,
            random_state=SEED,
        ),

        "svm_balanced": LinearSVC(
            C=1.0,
            max_iter=5000,
            class_weight="balanced",
            random_state=SEED,
        ),
    }


def benchmark_latency(pipeline, texts):
    """Measure warm single-command prediction latency."""

    for text in texts[:10]:
        pipeline.predict([text])

    timings = []

    for text in texts:
        start = perf_counter()

        pipeline.predict([text])

        elapsed = (perf_counter() - start) * 1000

        timings.append(elapsed)

    return {
        "mean_latency_ms": float(np.mean(timings)),
        "median_latency_ms": float(np.median(timings)),
        "p95_latency_ms": float(
            np.percentile(timings, 95)
        ),
    }


def evaluate_model(pipeline, validation):

    texts = validation["text"].tolist()
    actual = validation["intent"].to_numpy()

    predicted = pipeline.predict(texts)

    unknown_mask = actual == "unknown"
    supported_mask = actual != "unknown"

    unknown_rejection = np.mean(
        predicted[unknown_mask] == "unknown"
    )

    supported_accuracy = np.mean(
        predicted[supported_mask]
        == actual[supported_mask]
    )

    false_rejection = np.mean(
        predicted[supported_mask] == "unknown"
    )

    results = {
        "accuracy": accuracy_score(actual, predicted),

        "macro_f1": f1_score(
            actual,
            predicted,
            average="macro",
            zero_division=0,
        ),

        "macro_precision": precision_score(
            actual,
            predicted,
            average="macro",
            zero_division=0,
        ),

        "macro_recall": recall_score(
            actual,
            predicted,
            average="macro",
            zero_division=0,
        ),

        "unknown_rejection": float(unknown_rejection),

        "supported_accuracy": float(supported_accuracy),

        "false_rejection": float(false_rejection),
    }

    for language in ("en", "hinglish", "hi"):

        mask = (
            validation["language"].to_numpy()
            == language
        )

        results[f"accuracy_{language}"] = (
            accuracy_score(
                actual[mask],
                predicted[mask],
            )
        )

    results.update(
        benchmark_latency(pipeline, texts)
    )

    return results


def main():

    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    train = pd.read_csv(DATA_DIR / "train.csv")

    validation = pd.read_csv(
        DATA_DIR / "validation.csv"
    )

    models = build_models()

    results = []

    print("=" * 65)
    print("AURIX INTENT MODEL BENCHMARK")
    print("=" * 65)

    print(f"Training samples: {len(train)}")
    print(f"Validation samples: {len(validation)}")
    print(f"Candidate models: {len(models)}")

    # Fit the shared feature extractor only once.
    extractor = build_feature_extractor()

    start = perf_counter()

    X_train = extractor.fit_transform(
        train["text"]
    )

    feature_fit_time = perf_counter() - start

    print(f"Feature dimensions: {X_train.shape[1]}")
    print(
        f"Feature fit time: "
        f"{feature_fit_time:.4f} seconds"
    )

    for name, classifier in models.items():

        print("\n" + "-" * 65)
        print(f"TRAINING: {name}")
        print("-" * 65)

        start = perf_counter()

        classifier.fit(
            X_train,
            train["intent"],
        )

        training_time = perf_counter() - start

        pipeline = Pipeline([
            ("features", extractor),
            ("classifier", classifier),
        ])

        metrics = evaluate_model(
            pipeline,
            validation,
        )

        model_path = MODEL_DIR / f"{name}.joblib"

        joblib.dump(
            pipeline,
            model_path,
            compress=3,
        )

        metrics["model"] = name

        metrics["training_time_seconds"] = (
            training_time
        )

        metrics["model_size_kib"] = (
            model_path.stat().st_size / 1024
        )

        results.append(metrics)

        for key, value in metrics.items():

            if isinstance(value, float):
                print(f"{key}: {value:.4f}")
            else:
                print(f"{key}: {value}")

        print(f"Saved: {model_path}")

    report = pd.DataFrame(results)

    report["meets_targets"] = (
        (report["macro_f1"] >= 0.90)
        & (report["unknown_rejection"] >= 0.95)
        & (report["p95_latency_ms"] < 20)
    )

    report = report.sort_values(
        by=[
            "meets_targets",
            "macro_f1",
            "unknown_rejection",
            "p95_latency_ms",
        ],
        ascending=[False, False, False, True],
    )

    report.to_csv(
        MODEL_DIR / "benchmark_results.csv",
        index=False,
    )

    columns = [
        "model",
        "accuracy",
        "macro_f1",
        "unknown_rejection",
        "supported_accuracy",
        "false_rejection",
        "p95_latency_ms",
        "model_size_kib",
        "meets_targets",
    ]

    print("\n" + "=" * 65)
    print("FINAL VALIDATION COMPARISON")
    print("=" * 65)

    print(
        report[columns].to_string(
            index=False,
            float_format=lambda x: f"{x:.4f}",
        )
    )

    best = report.iloc[0]

    print(f"\nLeading candidate: {best['model']}")
    print(f"Macro F1: {best['macro_f1']:.4f}")
    print(
        f"Unknown rejection: "
        f"{best['unknown_rejection']:.4f}"
    )

    if best["meets_targets"]:
        print("Initial validation targets achieved.")
    else:
        print("Further optimization required.")

    print("\nTest dataset remains untouched.")


if __name__ == "__main__":
    main()
