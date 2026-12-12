
"""Build AURIX V4 contrastive training data."""

from pathlib import Path
from collections import Counter

import pandas as pd

from scripts.contrastive_intents import PAIRS

from aurix.intelligence.features import normalize_text


ROOT = Path(__file__).resolve().parent.parent

DATA = ROOT / "datasets" / "intents"


def main():

    original = pd.read_csv(
        DATA / "v2" / "train.csv"
    )

    protected = set()

    for filename in [
        "validation.csv",
        "test.csv",
        "challenge.csv",
        "v2/final_holdout.csv",
    ]:

        frame = pd.read_csv(DATA / filename)

        protected.update(
            frame["text"].map(normalize_text)
        )

    existing = {
        normalize_text(row.text): row.intent
        for row in original.itertuples(index=False)
    }

    rows = []
    skipped = Counter()

    for language, pairs in PAIRS.items():

        for index, pair in enumerate(pairs):

            intent, positive, negative = pair

            group = (
                f"contrastive:{language}:{index}"
            )

            for text, label in [
                (positive, intent),
                (negative, "unknown"),
            ]:

                normalized = normalize_text(text)

                if normalized in protected:

                    skipped["benchmark_overlap"] += 1
                    continue

                if normalized in existing:

                    if existing[normalized] != label:
                        skipped["label_conflict"] += 1
                    else:
                        skipped["duplicate"] += 1

                    continue

                existing[normalized] = label

                rows.append({
                    "text": text,
                    "intent": label,
                    "language": language,
                    "template_id": group,
                    "source": "contrastive_pair",
                })

    enriched = pd.concat(
        [original, pd.DataFrame(rows)],
        ignore_index=True,
    )

    normalized = enriched["text"].map(
        normalize_text
    )

    assert not normalized.duplicated().any()
    assert not normalized.isin(protected).any()

    output = DATA / "v4"

    output.mkdir(
        parents=True,
        exist_ok=True,
    )

    enriched.to_csv(
        output / "train.csv",
        index=False,
        encoding="utf-8-sig",
    )

    print("=" * 65)
    print("AURIX V4 CONTRASTIVE DATASET")
    print("=" * 65)

    print(f"Original samples: {len(original)}")

    print(f"New samples: {len(rows)}")

    print(f"Final samples: {len(enriched)}")

    print(f"Skipped: {dict(skipped)}")

    print("Normalized duplicates: 0")
    print("Benchmark overlap: 0")

    print("\nNEW SAMPLE DISTRIBUTION")

    print(
        pd.DataFrame(rows)
        .groupby(["intent", "language"])
        .size()
        .unstack(fill_value=0)
        .to_string()
    )

    print("\nFINAL CLASS DISTRIBUTION")

    print(
        enriched["intent"]
        .value_counts()
        .to_string()
    )

    print(f"\nSaved: {output / 'train.csv'}")

    print("V2 and V3 remain unchanged.")


if __name__ == "__main__":
    main()
