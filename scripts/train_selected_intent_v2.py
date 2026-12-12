
"""Train the preferred AURIX v2 development candidate."""

from pathlib import Path
from time import perf_counter

import joblib
import pandas as pd

from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC

from aurix.intelligence.features import (
    build_character_vectorizer,
)


ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = ROOT / "datasets" / "intents"
MODEL_DIR = ROOT / "models" / "intents" / "v2"


def main():

    train = pd.read_csv(
        DATA_DIR / "v2" / "train.csv"
    )

    pipeline = Pipeline([
        (
            "features",
            build_character_vectorizer(),
        ),
        (
            "classifier",
            LinearSVC(
                C=5.0,
                max_iter=10000,
                random_state=42,
            ),
        ),
    ])

    start = perf_counter()

    pipeline.fit(
        train["text"],
        train["intent"],
    )

    elapsed = perf_counter() - start

    output = (
        MODEL_DIR / "character_svm_c5.joblib"
    )

    joblib.dump(
        pipeline,
        output,
        compress=3,
    )

    print("=" * 65)
    print("AURIX V2 SELECTED CANDIDATE")
    print("=" * 65)

    print(f"Training samples: {len(train)}")
    print("Architecture: Character TF-IDF")
    print("Classifier: Linear SVM")
    print("C: 5.0")

    print(
        "Features:",
        len(
            pipeline.named_steps[
                "features"
            ].vocabulary_
        ),
    )

    print(
        "Classes:",
        len(
            pipeline.named_steps[
                "classifier"
            ].classes_
        ),
    )

    print(f"Training time: {elapsed:.4f}s")

    print(
        f"Model size: "
        f"{output.stat().st_size / 1024:.2f} KiB"
    )

    print(f"Model saved: {output}")

    print("Baseline model remains unchanged.")


if __name__ == "__main__":
    main()
