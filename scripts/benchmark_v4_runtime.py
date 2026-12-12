
"""Benchmark AURIX V4 end-to-end classifier latency."""

import json
from pathlib import Path
from time import perf_counter

import joblib
import numpy as np
import pandas as pd

from aurix.intelligence.guard import inspect_context


ROOT = Path(__file__).resolve().parent.parent

MODEL = ROOT / "models" / "intents" / "v4"

DATA = ROOT / "datasets" / "intents"


def predict(bundle, config, text):

    start = perf_counter()

    predicted = "unknown"

    guard = inspect_context(text)

    if not guard.allowed:

        reason = guard.reason

    else:

        X = bundle["extractor"].transform([text])

        scope = bundle["scope_classifier"]

        scope_index = list(scope.classes_).index(1)

        probability = float(
            scope.predict_proba(X)[0, scope_index]
        )

        if probability < config["scope_threshold"]:

            reason = "low_scope_probability"

        else:

            classifier = bundle["intent_classifier"]

            scores = classifier.decision_function(X)[0]

            ranked = np.argsort(scores)

            best = ranked[-1]
            second = ranked[-2]

            score = float(scores[best])

            margin = float(
                scores[best] - scores[second]
            )

            if score < config["score_threshold"]:

                reason = "low_intent_score"

            elif margin < config["margin_threshold"]:

                reason = "low_intent_margin"

            else:

                predicted = str(
                    classifier.classes_[best]
                )

                reason = "accepted"

    latency = (perf_counter() - start) * 1000

    return predicted, reason, latency


def main():

    start = perf_counter()

    bundle = joblib.load(
        MODEL / "best_candidate.joblib"
    )

    load_time = perf_counter() - start

    config = json.loads(
        (MODEL / "threshold_config.json")
        .read_text(encoding="utf-8-sig")
    )

    dataset = pd.read_csv(
        DATA / "v2" / "final_holdout.csv"
    )

    # Warm up before measuring latency.

    for text in dataset["text"].head(20):

        predict(bundle, config, text)

    rows = []

    for repeat in range(5):

        for row in dataset.itertuples(index=False):

            predicted, reason, latency = predict(
                bundle,
                config,
                row.text,
            )

            rows.append({
                "repeat": repeat + 1,
                "text": row.text,
                "language": row.language,
                "actual": row.intent,
                "predicted": predicted,
                "reason": reason,
                "latency_ms": latency,
            })

    report = pd.DataFrame(rows)

    latency = report["latency_ms"].to_numpy()

    first_run = report[report["repeat"] == 1]

    accuracy = float(
        (
            first_run["actual"]
            == first_run["predicted"]
        ).mean()
    )

    print("=" * 65)
    print("AURIX V4 RUNTIME BENCHMARK")
    print("=" * 65)

    print(f"Unique inputs: {len(dataset)}")
    print(f"Total predictions: {len(report)}")
    print(f"Model load time: {load_time:.4f}s")

    print(f"\nAccuracy: {accuracy:.4f}")

    print("\nLATENCY PERFORMANCE")

    print(f"Mean: {latency.mean():.4f} ms")
    print(f"Median: {np.median(latency):.4f} ms")
    print(f"P95: {np.percentile(latency, 95):.4f} ms")
    print(f"P99: {np.percentile(latency, 99):.4f} ms")
    print(f"Maximum: {latency.max():.4f} ms")

    print(
        f"Estimated serial throughput: "
        f"{1000 / latency.mean():.2f} predictions/s"
    )

    print("\nLANGUAGE LATENCY")

    for language, frame in report.groupby("language"):

        values = frame["latency_ms"]

        print(
            f"{language:<10} | "
            f"Mean={values.mean():.4f} ms | "
            f"P95={np.percentile(values, 95):.4f} ms"
        )

    print("\nACCEPTANCE CHECKS")

    print(
        "Prediction consistency with benchmark:",
        "PASS" if abs(
            accuracy - config["dev_accuracy"]
        ) < 1e-9 else "FAIL"
    )

    print(
        "P95 latency target:",
        "PASS" if np.percentile(
            latency, 95
        ) < 20 else "FAIL"
    )

    report.to_csv(
        MODEL / "runtime_benchmark.csv",
        index=False,
        encoding="utf-8-sig",
    )

    print("\nRuntime benchmark saved.")
    print("No model training performed.")


if __name__ == "__main__":
    main()
