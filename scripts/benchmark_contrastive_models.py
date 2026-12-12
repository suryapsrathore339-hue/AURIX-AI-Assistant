
"""Benchmark AURIX V4 contrastive intent models."""

import json
from pathlib import Path
from itertools import product
from time import perf_counter

import joblib
import numpy as np
import pandas as pd

from sklearn.pipeline import FeatureUnion
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC

from aurix.intelligence.features import (
    build_word_vectorizer,
    build_character_vectorizer,
)

from scripts.optimize_two_stage_intent import (
    prepare,
    evaluate,
)


ROOT = Path(__file__).resolve().parent.parent

DATA = ROOT / "datasets" / "intents"
OUTPUT = ROOT / "models" / "intents" / "v4"

SEED = 42

ARCHITECTURES = {
    "word_only": (1, 0),
    "character_only": (0, 1),
    "hybrid_equal": (1, 1),
    "hybrid_word_dominant": (2, 1),
    "hybrid_character_dominant": (1, 2),
}

C_VALUES = [0.5, 1.0, 5.0]


def build_extractor(word_weight, char_weight):

    if char_weight == 0:
        return build_word_vectorizer()

    if word_weight == 0:
        return build_character_vectorizer()

    return FeatureUnion(
        transformer_list=[
            ("word", build_word_vectorizer()),
            ("character", build_character_vectorizer()),
        ],
        transformer_weights={
            "word": word_weight,
            "character": char_weight,
        },
        n_jobs=1,
    )


def calculate_shortfall(vm, cm, dm):

    shortfall = 0.0

    for metrics, targets in [
        (vm, (0.90, 0.95, 0.95)),
        (cm, (0.85, 0.85, 0.95)),
        (dm, (0.85, 0.85, 0.95)),
    ]:

        for key, target in zip(
            [
                "macro_f1",
                "supported_accuracy",
                "unknown_rejection",
            ],
            targets,
        ):

            shortfall += max(
                0.0,
                target - metrics[key],
            )

    return shortfall


def main():

    start = perf_counter()

    OUTPUT.mkdir(
        parents=True,
        exist_ok=True,
    )

    train = pd.read_csv(
        DATA / "v4" / "train.csv"
    )

    validation = pd.read_csv(
        DATA / "validation.csv"
    )

    challenge = pd.read_csv(
        DATA / "challenge.csv"
    )

    development = pd.read_csv(
        DATA / "v2" / "final_holdout.csv"
    )

    y = train["intent"].to_numpy()

    supported = y != "unknown"

    y_scope = supported.astype(np.int32)

    labels = sorted(set(y))

    thresholds = list(product(
        np.round(
            np.arange(0.30, 0.901, 0.10), 2
        ),
        [-1.0, -0.5, 0.0],
        np.round(
            np.arange(0.0, 1.001, 0.10), 2
        ),
    ))

    results = []

    best_rank = None
    best_bundle = None
    best_record = None

    print("=" * 70)
    print("AURIX V4 CONTRASTIVE MODEL BENCHMARK")
    print("=" * 70)

    print(f"Training samples: {len(train)}")

    print(
        f"Thresholds per candidate: "
        f"{len(thresholds)}"
    )

    for name, weights in ARCHITECTURES.items():

        architecture_start = perf_counter()

        print(f"\nARCHITECTURE: {name}")

        extractor = build_extractor(*weights)

        X = extractor.fit_transform(
            train["text"]
        )

        print(f"Feature dimensions: {X.shape[1]}")

        scope_models = {}
        intent_models = {}

        # Train once and reuse across combinations.

        for c in C_VALUES:

            scope = LogisticRegression(
                C=c,
                max_iter=3000,
                random_state=SEED,
            )

            scope.fit(X, y_scope)

            scope_models[c] = scope

            intent = LinearSVC(
                C=c,
                max_iter=10000,
                random_state=SEED,
            )

            intent.fit(
                X[supported],
                y[supported],
            )

            intent_models[c] = intent

        for scope_c, intent_c in product(
            C_VALUES,
            C_VALUES,
        ):

            bundle = {
                "extractor": extractor,
                "scope_classifier": scope_models[scope_c],
                "intent_classifier": intent_models[intent_c],
                "architecture": name,
                "version": "4.0-experimental",
                "training_samples": len(train),
            }

            val = prepare(
                bundle, validation, labels
            )

            ch = prepare(
                bundle, challenge, labels
            )

            dev = prepare(
                bundle, development, labels
            )

            candidate_best = None
            candidate_rank = None

            for scope_t, score_t, margin_t in thresholds:

                vm = evaluate(
                    val, scope_t, score_t, margin_t
                )

                cm = evaluate(
                    ch, scope_t, score_t, margin_t
                )

                dm = evaluate(
                    dev, scope_t, score_t, margin_t
                )

                shortfall = calculate_shortfall(
                    vm, cm, dm
                )

                rank = (
                    shortfall,
                    -dm["macro_f1"],
                    -dm["unknown_rejection"],
                    -dm["supported_accuracy"],
                )

                record = {
                    "architecture": name,
                    "features": X.shape[1],
                    "scope_c": scope_c,
                    "intent_c": intent_c,

                    "scope_threshold": float(scope_t),
                    "score_threshold": float(score_t),
                    "margin_threshold": float(margin_t),

                    "shortfall": shortfall,
                    "meets_targets": shortfall < 1e-12,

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
                }

                results.append(record)

                if (
                    candidate_rank is None
                    or rank < candidate_rank
                ):

                    candidate_rank = rank
                    candidate_best = record

                if best_rank is None or rank < best_rank:

                    best_rank = rank
                    best_bundle = bundle
                    best_record = record

            print(
                f"Scope C={scope_c:<4} "
                f"Intent C={intent_c:<4} | "
                f"F1={candidate_best['dev_macro_f1']:.4f} | "
                f"Supported="
                f"{candidate_best['dev_supported_accuracy']:.4f} | "
                f"Unknown="
                f"{candidate_best['dev_unknown_rejection']:.4f} | "
                f"Shortfall="
                f"{candidate_best['shortfall']:.4f}"
            )

        print(
            f"Architecture time: "
            f"{perf_counter() - architecture_start:.4f}s"
        )

    report = pd.DataFrame(results)

    report = report.sort_values(
        by=[
            "shortfall",
            "dev_macro_f1",
            "dev_unknown_rejection",
            "dev_supported_accuracy",
        ],
        ascending=[
            True,
            False,
            False,
            False,
        ],
    ).reset_index(drop=True)

    report.to_csv(
        OUTPUT / "benchmark_results.csv",
        index=False,
    )

    columns = [
        "architecture",
        "scope_c",
        "intent_c",
        "scope_threshold",
        "score_threshold",
        "margin_threshold",
        "dev_macro_f1",
        "dev_supported_accuracy",
        "dev_unknown_rejection",
        "dev_false_acceptances",
        "shortfall",
    ]

    print("\nBEST CONFIGURATION PER ARCHITECTURE")

    print(
        report.drop_duplicates("architecture")[columns]
        .to_string(
            index=False,
            float_format=lambda x: f"{x:.4f}",
        )
    )

    print("\nTOP 10 OVERALL")

    print(
        report[columns].head(10).to_string(
            index=False,
            float_format=lambda x: f"{x:.4f}",
        )
    )

    model_path = OUTPUT / "best_candidate.joblib"

    joblib.dump(
        best_bundle,
        model_path,
        compress=3,
    )

    config = {
        "model": model_path.name,
        "guard": "guard_v2",
        "status": "experimental",
        **best_record,
    }

    with open(
        OUTPUT / "threshold_config.json",
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(config, file, indent=4)

    print("\nSELECTED CONFIGURATION")

    print(json.dumps(config, indent=4))

    print("\nFINAL BENCHMARK SUMMARY")

    print("Candidate configurations: 45")
    print("Individual classifier fits: 30")

    print(
        f"Threshold configurations: {len(report)}"
    )

    print(
        f"Feasible configurations: "
        f"{report['meets_targets'].sum()}"
    )

    print(
        f"Model size: "
        f"{model_path.stat().st_size / 1024:.2f} KiB"
    )

    print(
        f"Total benchmark time: "
        f"{perf_counter() - start:.4f}s"
    )

    print("V2 and V3 remain unchanged.")


if __name__ == "__main__":
    main()
