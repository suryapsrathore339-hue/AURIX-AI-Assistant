
"""Train AURIX experimental two-stage intent models."""

from pathlib import Path
from time import perf_counter

import joblib
import numpy as np
import pandas as pd

from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC

from aurix.intelligence.features import (
    build_character_vectorizer,
)


ROOT = Path(__file__).resolve().parent.parent

DATA = ROOT / "datasets" / "intents"
OUTPUT = ROOT / "models" / "intents" / "v3"

SEED = 42


def main():

    OUTPUT.mkdir(parents=True, exist_ok=True)

    train = pd.read_csv(
        DATA / "v2" / "train.csv"
    )

    start = perf_counter()

    extractor = build_character_vectorizer()

    X = extractor.fit_transform(
        train["text"]
    )

    y = train["intent"].to_numpy()

    supported = y != "unknown"

    y_scope = supported.astype(np.int32)

    print("=" * 65)
    print("AURIX V3 TWO-STAGE CLASSIFIER")
    print("=" * 65)

    print(f"Training samples: {len(train)}")
    print(f"Supported samples: {supported.sum()}")
    print(f"Unknown samples: {(~supported).sum()}")
    print(f"Feature dimensions: {X.shape[1]}")

    print("\nTRAINING SCOPE CLASSIFIER")

    scope = LogisticRegression(
        C=5.0,
        max_iter=3000,
        random_state=SEED,
    )

    scope_start = perf_counter()

    scope.fit(X, y_scope)

    print(
        f"Scope training time: "
        f"{perf_counter() - scope_start:.4f}s"
    )

    print("\nTRAINING INTENT CLASSIFIER")

    intent = LinearSVC(
        C=5.0,
        max_iter=10000,
        random_state=SEED,
    )

    intent_start = perf_counter()

    intent.fit(
        X[supported],
        y[supported],
    )

    print(
        f"Intent training time: "
        f"{perf_counter() - intent_start:.4f}s"
    )

    assert set(scope.classes_) == {0, 1}
    assert len(intent.classes_) == 12
    assert "unknown" not in intent.classes_

    bundle = {
        "extractor": extractor,
        "scope_classifier": scope,
        "intent_classifier": intent,
        "architecture": "two_stage_shared_tfidf",
        "version": "3.0-experimental",
        "training_samples": len(train),
    }

    path = OUTPUT / "two_stage_model.joblib"

    joblib.dump(
        bundle,
        path,
        compress=3,
    )

    print("\nMODEL SUMMARY")

    print(f"Scope classes: {scope.classes_}")
    print(f"Intent classes: {len(intent.classes_)}")

    print(
        f"Total training time: "
        f"{perf_counter() - start:.4f}s"
    )

    print(
        f"Model size: "
        f"{path.stat().st_size / 1024:.2f} KiB"
    )

    print(f"Model saved: {path}")
    print("V2 model remains unchanged.")


if __name__ == "__main__":
    main()
