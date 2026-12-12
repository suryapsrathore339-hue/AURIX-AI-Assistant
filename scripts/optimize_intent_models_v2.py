
"""Feature ablation and model optimization for AURIX v2."""

from pathlib import Path
from time import perf_counter

import joblib
import numpy as np
import pandas as pd

from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.svm import LinearSVC
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score

from aurix.intelligence.features import (
    build_word_vectorizer,
    build_character_vectorizer,
)

from aurix.intelligence.guard import inspect_command


ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = ROOT / "datasets" / "intents"
MODEL_DIR = ROOT / "models" / "intents" / "v2"

SEED = 42

C_VALUES = [0.1, 0.5, 1.0, 5.0]

ARCHITECTURES = {
    "word_only": (1.0, 0.0),
    "character_only": (0.0, 1.0),
    "hybrid_equal": (1.0, 1.0),
    "hybrid_word_dominant": (2.0, 1.0),
    "hybrid_character_dominant": (1.0, 2.0),
}


def build_features(word_weight, char_weight):

    transformers = []
    weights = {}

    if word_weight > 0:

        transformers.append(
            ("word", build_word_vectorizer())
        )

        weights["word"] = word_weight

    if char_weight > 0:

        transformers.append(
            ("character", build_character_vectorizer())
        )

        weights["character"] = char_weight

    return FeatureUnion(
        transformers,
        transformer_weights=weights,
        n_jobs=1,
    )


def build_classifier(name, c):

    if name == "svm":

        return LinearSVC(
            C=c,
            max_iter=10000,
            random_state=SEED,
        )

    return LogisticRegression(
        C=c,
        max_iter=3000,
        random_state=SEED,
    )


def evaluate(actual, predicted, guard_mask):

    predicted = np.where(
        guard_mask,
        predicted,
        "unknown",
    )

    unknown = actual == "unknown"
    supported = actual != "unknown"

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

        "unknown_rejection": np.mean(
            predicted[unknown] == "unknown"
        ),

        "supported_accuracy": np.mean(
            predicted[supported] == actual[supported]
        ),

        "false_acceptances": int(
            np.sum(predicted[unknown] != "unknown")
        ),

        "false_rejections": int(
            np.sum(predicted[supported] == "unknown")
        ),
    }


def benchmark_latency(pipeline, texts):

    texts = list(texts)

    for text in texts[:10]:
        pipeline.predict([text])

    timings = []

    for text in texts:

        start = perf_counter()

        pipeline.predict([text])

        timings.append(
            (perf_counter() - start) * 1000
        )

    return float(np.percentile(timings, 95))


def main():

    MODEL_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    train = pd.read_csv(
        DATA_DIR / "v2" / "train.csv"
    )

    validation = pd.read_csv(
        DATA_DIR / "validation.csv"
    )

    challenge = pd.read_csv(
        DATA_DIR / "challenge.csv"
    )

    y_train = train["intent"].to_numpy()

    y_val = validation["intent"].to_numpy()
    y_challenge = challenge["intent"].to_numpy()

    val_guard = np.asarray([
        inspect_command(text).allowed
        for text in validation["text"]
    ])

    challenge_guard = np.asarray([
        inspect_command(text).allowed
        for text in challenge["text"]
    ])

    results = []

    best_key = None
    best_name = None

    start = perf_counter()

    print("=" * 70)
    print("AURIX V2 MODEL OPTIMIZATION")
    print("=" * 70)

    print(f"Training samples: {len(train)}")
    print(f"Validation samples: {len(validation)}")
    print(f"Development challenge: {len(challenge)}")
    print("Candidate configurations: 40")

    for architecture, weights in ARCHITECTURES.items():

        print("\n" + "-" * 70)
        print(f"ARCHITECTURE: {architecture}")
        print("-" * 70)

        feature_start = perf_counter()

        extractor = build_features(*weights)

        x_train = extractor.fit_transform(
            train["text"]
        )

        x_val = extractor.transform(
            validation["text"]
        )

        x_challenge = extractor.transform(
            challenge["text"]
        )

        feature_time = (
            perf_counter() - feature_start
        )

        print(f"Dimensions: {x_train.shape[1]}")
        print(f"Feature preparation: {feature_time:.4f}s")

        for classifier_name in ("svm", "logistic"):

            for c in C_VALUES:

                name = (
                    f"{architecture}_"
                    f"{classifier_name}_C{c}"
                )

                classifier = build_classifier(
                    classifier_name,
                    c,
                )

                train_start = perf_counter()

                classifier.fit(x_train, y_train)

                train_time = (
                    perf_counter() - train_start
                )

                pipeline = Pipeline([
                    ("features", extractor),
                    ("classifier", classifier),
                ])

                val_metrics = evaluate(
                    y_val,
                    classifier.predict(x_val),
                    val_guard,
                )

                challenge_metrics = evaluate(
                    y_challenge,
                    classifier.predict(x_challenge),
                    challenge_guard,
                )

                p95 = benchmark_latency(
                    pipeline,
                    challenge["text"],
                )

                record = {
                    "model": name,
                    "architecture": architecture,
                    "classifier": classifier_name,
                    "C": c,
                    "dimensions": x_train.shape[1],
                    "training_seconds": train_time,
                    "p95_latency_ms": p95,
                }

                record.update({
                    f"val_{key}": value
                    for key, value in val_metrics.items()
                })

                record.update({
                    f"challenge_{key}": value
                    for key, value
                    in challenge_metrics.items()
                })

                meets_targets = (
                    challenge_metrics[
                        "unknown_rejection"
                    ] >= 0.95

                    and challenge_metrics[
                        "supported_accuracy"
                    ] >= 0.85

                    and challenge_metrics[
                        "macro_f1"
                    ] >= 0.85

                    and val_metrics["macro_f1"] >= 0.90

                    and p95 < 20
                )

                record["meets_targets"] = meets_targets

                results.append(record)

                # Prefer feasible configurations.
                # Otherwise prioritize unknown rejection,
                # then macro F1 and supported accuracy.
                key = (
                    meets_targets,
                    challenge_metrics["unknown_rejection"],
                    challenge_metrics["macro_f1"],
                    challenge_metrics["supported_accuracy"],
                    val_metrics["macro_f1"],
                    -p95,
                )

                if best_key is None or key > best_key:

                    best_key = key
                    best_name = name

                    joblib.dump(
                        pipeline,
                        MODEL_DIR / "best_candidate.joblib",
                        compress=3,
                    )

                print(
                    f"{name:48s} "
                    f"Val F1={val_metrics['macro_f1']:.4f} | "
                    f"Challenge F1="
                    f"{challenge_metrics['macro_f1']:.4f} | "
                    f"Unknown="
                    f"{challenge_metrics['unknown_rejection']:.4f}"
                )

    report = pd.DataFrame(results)

    report = report.sort_values(
        by=[
            "meets_targets",
            "challenge_unknown_rejection",
            "challenge_macro_f1",
            "challenge_supported_accuracy",
            "val_macro_f1",
            "p95_latency_ms",
        ],
        ascending=[
            False,
            False,
            False,
            False,
            False,
            True,
        ],
    )

    report.to_csv(
        MODEL_DIR / "optimization_results.csv",
        index=False,
    )

    print("\n" + "=" * 70)
    print("TOP 10 MODEL CONFIGURATIONS")
    print("=" * 70)

    columns = [
        "model",
        "val_macro_f1",
        "challenge_accuracy",
        "challenge_macro_f1",
        "challenge_unknown_rejection",
        "challenge_supported_accuracy",
        "p95_latency_ms",
        "meets_targets",
    ]

    print(
        report.head(10)[columns].to_string(
            index=False,
            float_format=lambda x: f"{x:.4f}",
        )
    )

    print("\nBEST CANDIDATE")

    best = report.iloc[0]

    print(best.to_string())

    print(f"\nSelected model: {best_name}")

    print(
        f"Feasible candidates: "
        f"{report['meets_targets'].sum()}/40"
    )

    print(
        f"Total optimization time: "
        f"{perf_counter() - start:.2f} seconds"
    )

    print(f"Results saved: {MODEL_DIR}")

    print("Original model remains unchanged.")
    print("Fresh final holdout evaluation is pending.")


if __name__ == "__main__":
    main()
