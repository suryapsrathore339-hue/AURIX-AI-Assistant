
"""Create reproducible grouped splits for AURIX."""

from pathlib import Path

import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold


SEED = 42

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "datasets" / "intents"


def create_splits(df):

    splitter = StratifiedGroupKFold(
        n_splits=7,
        shuffle=True,
        random_state=SEED,
    )

    folds = []

    for _, indices in splitter.split(
        X=df["text"],
        y=df["intent"],
        groups=df["template_id"],
    ):
        folds.append(indices)

    validation = df.iloc[folds[0]].copy()
    test = df.iloc[folds[1]].copy()

    train = pd.concat(
        [df.iloc[indices] for indices in folds[2:]],
        ignore_index=True,
    )

    return {
        "train": train,
        "validation": validation,
        "test": test,
    }


def validate_splits(splits, original):

    names = list(splits)

    for i, first in enumerate(names):
        for second in names[i + 1:]:

            a = splits[first]
            b = splits[second]

            text_overlap = (
                set(a["text"]) & set(b["text"])
            )

            group_overlap = (
                set(a["template_id"])
                & set(b["template_id"])
            )

            assert not text_overlap, (
                f"Text leakage: {first} / {second}"
            )

            assert not group_overlap, (
                f"Group leakage: {first} / {second}"
            )

    total = sum(len(df) for df in splits.values())

    assert total == len(original), (
        "Dataset size mismatch"
    )

    expected_classes = set(original["intent"])

    for name, df in splits.items():

        assert not df.isna().any().any()

        missing = expected_classes - set(df["intent"])

        assert not missing, (
            f"{name} missing classes: {missing}"
        )

    print("\nAll split integrity checks passed.")


def print_statistics(splits, total):

    print("\n" + "=" * 55)
    print("AURIX DATASET SPLITS")
    print("=" * 55)

    for name, df in splits.items():

        percentage = len(df) / total * 100

        print(f"\n{name.upper()}")
        print(f"Samples: {len(df)}")
        print(f"Percentage: {percentage:.2f}%")
        print(f"Classes: {df['intent'].nunique()}")
        print(f"Languages: {df['language'].nunique()}")
        print(f"Groups: {df['template_id'].nunique()}")

    distribution = pd.DataFrame({
        name: df["intent"].value_counts()
        for name, df in splits.items()
    }).fillna(0).astype(int)

    print("\nCLASS DISTRIBUTION")
    print(distribution.to_string())

    languages = pd.DataFrame({
        name: df["language"].value_counts()
        for name, df in splits.items()
    }).fillna(0).astype(int)

    print("\nLANGUAGE DISTRIBUTION")
    print(languages.to_string())


def main():

    df = pd.read_csv(
        DATA_DIR / "intent_dataset.csv"
    )

    splits = create_splits(df)

    validate_splits(splits, df)

    print_statistics(splits, len(df))

    for name, partition in splits.items():

        output = DATA_DIR / f"{name}.csv"

        partition.to_csv(
            output,
            index=False,
            encoding="utf-8-sig",
        )

        print(f"\nSaved: {output}")


if __name__ == "__main__":
    main()
