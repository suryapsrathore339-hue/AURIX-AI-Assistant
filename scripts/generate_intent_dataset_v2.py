
"""Generate enriched AURIX intent training data."""

import random
import re
from collections import Counter
from pathlib import Path

import pandas as pd

from scripts.intent_enrichment import (
    NATURAL_PARAPHRASES,
    HARD_NEGATIVES,
)

from aurix.intelligence.features import normalize_text


ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "datasets" / "intents"
OUTPUT_DIR = DATA_DIR / "v2"

SEED = 42

PREFIXES = {
    "en": ["please", "AURIX"],
    "hinglish": ["zara", "AURIX"],
    "hi": ["कृपया", "ऑरिक्स"],
}

SYNONYMS = {
    "system.cpu": [
        ("processor", "CPU"),
        ("CPU", "processor"),
        ("प्रोसेसर", "सीपीयू"),
        ("सीपीयू", "प्रोसेसर"),
    ],
    "system.ram": [
        ("RAM", "memory"),
        ("memory", "RAM"),
        ("रैम", "मेमोरी"),
        ("मेमोरी", "रैम"),
    ],
    "system.disk": [
        ("hard drive", "disk"),
        ("disk", "hard drive"),
        ("हार्ड ड्राइव", "डिस्क"),
    ],
    "system.info": [
        ("computer", "PC"),
        ("PC", "computer"),
        ("कंप्यूटर", "सिस्टम"),
    ],
}


def introduce_typo(text, rng):
    """Introduce one adjacent-character transposition."""

    words = text.split()

    candidates = [
        index
        for index, word in enumerate(words)
        if word.isascii()
        and word.isalpha()
        and len(word) >= 5
        and word.casefold() != "aurix"
    ]

    if not candidates:
        return None

    index = rng.choice(candidates)
    letters = list(words[index])

    positions = [
        pos
        for pos in range(1, len(letters) - 2)
        if letters[pos] != letters[pos + 1]
    ]

    if not positions:
        return None

    pos = rng.choice(positions)

    letters[pos], letters[pos + 1] = (
        letters[pos + 1],
        letters[pos],
    )

    words[index] = "".join(letters)

    return " ".join(words)


def augment(text, intent, language, rng):

    variants = []

    # Do not wrap greetings in request prefixes.
    if intent != "personality.greeting":

        for prefix in PREFIXES[language]:

            if not normalize_text(text).startswith(
                normalize_text(prefix) + " "
            ):
                variants.append(
                    (f"{prefix} {text}", "prefix")
                )

    # Intent-specific synonym replacement.
    for old, new in SYNONYMS.get(intent, []):

        pattern = (
            r"(?<!\w)"
            + re.escape(old)
            + r"(?!\w)"
        )

        modified = re.sub(
            pattern,
            new,
            text,
            count=1,
            flags=re.IGNORECASE,
        )

        if modified != text:
            variants.append((modified, "synonym"))

    # Conservative spelling augmentation.
    # Hindi Unicode combining marks are not modified.
    if language in {"en", "hinglish"}:

        modified = introduce_typo(text, rng)

        if modified:
            variants.append((modified, "typo"))

    return variants


def main():

    rng = random.Random(SEED)

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    original = pd.read_csv(DATA_DIR / "train.csv")

    # Preserve existing benchmarks for comparison.
    # They are no longer independent final holdouts.
    protected_texts = set()

    for filename in (
        "validation.csv",
        "test.csv",
        "challenge.csv",
    ):

        benchmark = pd.read_csv(
            DATA_DIR / filename
        )

        protected_texts.update(
            normalize_text(text)
            for text in benchmark["text"]
        )

    records = {}
    conflicts = []
    counters = Counter()

    def add(
        text,
        intent,
        language,
        group,
        source,
    ):

        normalized = normalize_text(text)

        if not normalized:
            counters["empty"] += 1
            return

        if normalized in protected_texts:
            counters["benchmark_overlap"] += 1
            return

        if normalized in records:

            existing = records[normalized]

            if existing["intent"] != intent:

                conflicts.append({
                    "text": normalized,
                    "existing_intent": existing["intent"],
                    "new_intent": intent,
                })

            else:
                counters["duplicates"] += 1

            return

        records[normalized] = {
            "text": normalized,
            "intent": intent,
            "language": language,
            "template_id": group,
            "source": source,
        }

        counters[source] += 1

    # Stage 1: Preserve original training samples.
    for row in original.itertuples(index=False):

        add(
            row.text,
            row.intent,
            row.language,
            row.template_id,
            "original_train",
        )

    # Stage 2: Add natural paraphrases.
    for intent, languages in NATURAL_PARAPHRASES.items():

        for language, examples in languages.items():

            for index, text in enumerate(examples):

                group = (
                    f"v2:{intent}:{language}:{index}"
                )

                add(
                    text,
                    intent,
                    language,
                    group,
                    "natural_paraphrase",
                )

                for modified, method in augment(
                    text,
                    intent,
                    language,
                    rng,
                ):

                    add(
                        modified,
                        intent,
                        language,
                        group,
                        f"natural_{method}",
                    )

    # Stage 3: Add hard negatives.
    for language, examples in HARD_NEGATIVES.items():

        for index, text in enumerate(examples):

            group = (
                f"v2:unknown:{language}:{index}"
            )

            add(
                text,
                "unknown",
                language,
                group,
                "hard_negative",
            )

            for modified, method in augment(
                text,
                "unknown",
                language,
                rng,
            ):

                add(
                    modified,
                    "unknown",
                    language,
                    group,
                    f"negative_{method}",
                )

    # Stage 4: Controlled augmentation of existing data.
    for row in original.itertuples(index=False):

        if row.language not in {"en", "hinglish"}:
            continue

        # Augment only a subset to limit redundancy.
        if rng.random() > 0.35:
            continue

        modified = introduce_typo(row.text, rng)

        if modified:

            add(
                modified,
                row.intent,
                row.language,
                row.template_id,
                "original_typo",
            )

    if conflicts:

        conflict_report = pd.DataFrame(conflicts)

        conflict_report.to_csv(
            OUTPUT_DIR / "conflicts.csv",
            index=False,
            encoding="utf-8-sig",
        )

        raise ValueError(
            f"Detected {len(conflicts)} conflicting labels. "
            "Review conflicts.csv before continuing."
        )

    dataset = pd.DataFrame(records.values())

    dataset = dataset.sample(
        frac=1,
        random_state=SEED,
    ).reset_index(drop=True)

    # Final integrity checks.
    assert not dataset.isna().any().any()

    assert not dataset["text"].duplicated().any()

    assert not (
        set(dataset["text"]) & protected_texts
    )

    assert dataset["intent"].nunique() == 13

    assert dataset["language"].nunique() == 3

    output = OUTPUT_DIR / "train.csv"

    dataset.to_csv(
        output,
        index=False,
        encoding="utf-8-sig",
    )

    print("=" * 65)
    print("AURIX INTENT DATASET V2.0")
    print("=" * 65)

    print(f"Original training samples: {len(original)}")
    print(f"Final training samples: {len(dataset)}")

    growth = (
        (len(dataset) - len(original))
        / len(original)
        * 100
    )

    print(f"Dataset growth: {growth:.2f}%")

    print(
        f"Duplicate samples removed: "
        f"{counters['duplicates']}"
    )

    print(
        f"Benchmark overlaps excluded: "
        f"{counters['benchmark_overlap']}"
    )

    print(f"Conflicting labels: {len(conflicts)}")

    print("\nSOURCE DISTRIBUTION")

    print(
        dataset["source"]
        .value_counts()
        .to_string()
    )

    print("\nINTENT DISTRIBUTION")

    print(
        dataset["intent"]
        .value_counts()
        .to_string()
    )

    print("\nLANGUAGE DISTRIBUTION")

    print(
        dataset["language"]
        .value_counts()
        .to_string()
    )

    print("\nINTENT-LANGUAGE MATRIX")

    print(
        pd.crosstab(
            dataset["intent"],
            dataset["language"],
        ).to_string()
    )

    print(
        f"\nUnique parent groups: "
        f"{dataset['template_id'].nunique()}"
    )

    print(f"\nDataset saved: {output}")

    print("All dataset integrity checks passed.")
    print("Original datasets remain unchanged.")


if __name__ == "__main__":
    main()
