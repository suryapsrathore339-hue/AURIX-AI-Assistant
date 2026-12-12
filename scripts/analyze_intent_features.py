
"""Analyze AURIX multilingual feature representations."""

from pathlib import Path
from time import perf_counter

import pandas as pd

from aurix.intelligence.features import (
    build_feature_extractor,
    normalize_text,
    tokenize_text,
)


ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "datasets" / "intents"


def main():

    train = pd.read_csv(DATA_DIR / "train.csv")
    validation = pd.read_csv(DATA_DIR / "validation.csv")
    test = pd.read_csv(DATA_DIR / "test.csv")

    extractor = build_feature_extractor()

    start = perf_counter()

    X_train = extractor.fit_transform(train["text"])

    fit_time = perf_counter() - start

    X_validation = extractor.transform(
        validation["text"]
    )

    X_test = extractor.transform(test["text"])

    word_vectorizer = extractor.transformer_list[0][1]
    char_vectorizer = extractor.transformer_list[1][1]

    print("=" * 55)
    print("AURIX FEATURE ENGINEERING REPORT")
    print("=" * 55)

    print(f"Training shape: {X_train.shape}")
    print(f"Validation shape: {X_validation.shape}")
    print(f"Testing shape: {X_test.shape}")

    print(
        f"Word features: "
        f"{len(word_vectorizer.vocabulary_)}"
    )

    print(
        f"Character features: "
        f"{len(char_vectorizer.vocabulary_)}"
    )

    print(f"Total features: {X_train.shape[1]}")
    print(f"Fit time: {fit_time:.4f} seconds")

    total_elements = (
        X_train.shape[0] * X_train.shape[1]
    )

    density = X_train.nnz / total_elements

    sparse_bytes = (
        X_train.data.nbytes
        + X_train.indices.nbytes
        + X_train.indptr.nbytes
    )

    dense_bytes = total_elements * X_train.dtype.itemsize

    print("\nMEMORY EFFICIENCY")
    print(f"Non-zero elements: {X_train.nnz}")
    print(f"Density: {density * 100:.4f}%")
    print(f"Sparsity: {(1 - density) * 100:.4f}%")
    print(f"Sparse memory: {sparse_bytes / 1024**2:.4f} MB")
    print(f"Dense memory: {dense_bytes / 1024**2:.4f} MB")
    print(f"Compression ratio: {dense_bytes / sparse_bytes:.2f}x")

    examples = [
        "check battery status",
        "battery ka status batao",
        "बैटरी की स्थिति बताओ",
        "check batery statuss",
        "CPU ka usage batao",
        "battery mat batao",
    ]

    print("\nMULTILINGUAL FEATURE TEST")

    for text in examples:

        normalized = normalize_text(text)
        tokens = tokenize_text(normalized)

        start = perf_counter()

        vector = extractor.transform([text])

        elapsed = (perf_counter() - start) * 1000

        print(f"\nInput: {text}")
        print(f"Tokens: {tokens}")
        print(f"Active features: {vector.nnz}")
        print(f"Transform latency: {elapsed:.3f} ms")

    assert X_train.shape[1] == X_validation.shape[1]
    assert X_train.shape[1] == X_test.shape[1]

    print("\nAll feature integrity checks passed.")


if __name__ == "__main__":
    main()
