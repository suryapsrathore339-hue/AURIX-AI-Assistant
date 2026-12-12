
"""Multilingual intent dataset generator for AURIX."""

import random
import re
import unicodedata
from collections import defaultdict
from pathlib import Path

import pandas as pd

from intent_vocabulary import (
    INTENT_VOCABULARY,
    REQUEST_TEMPLATES,
    NEGATIVE_TEMPLATES,
    UNKNOWN_EXAMPLES,
    DIRECT_INTENTS,
    LANGUAGES,
)

SEED = 42
ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = ROOT / "datasets" / "intents"


def normalize_text(text):
    text = unicodedata.normalize("NFKC", text)
    text = text.casefold().strip()
    text = text.replace("’", "'")
    text = re.sub(r"[.,!?;:।]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def create_sample(text, intent, language, template_id):
    return {
        "text": text.strip(),
        "intent": intent,
        "language": language,
        "template_id": template_id,
        "source": "synthetic",
    }


def generate_positive_samples():
    samples = []

    for intent, vocabulary in INTENT_VOCABULARY.items():
        for language in LANGUAGES:
            for subject_id, subject in enumerate(
                vocabulary[language]
            ):
                is_direct = (
                    intent in DIRECT_INTENTS
                    or any(
                        marker in subject.casefold()
                        for marker in (
                            "kitni", "kitne", "kya hai",
                            "kab se", "sakte ho",
                            "कितनी", "कितने",
                            "क्या", "कौन",
                            "what can you",
                            "dikhao", "करो",
                        )
                    )
                )

                if is_direct:
                    samples.append(
                        create_sample(
                            subject,
                            intent,
                            language,
                            f"{intent}:{language}:direct:{subject_id}",
                        )
                    )
                    continue

                for index, template in enumerate(
                    REQUEST_TEMPLATES[language]
                ):
                    samples.append(
                        create_sample(
                            template.format(subject=subject),
                            intent,
                            language,
                            f"{intent}:{language}:request:{index}",
                        )
                    )

    return samples


def generate_negative_samples():
    samples = []

    for intent, vocabulary in INTENT_VOCABULARY.items():

        if intent in DIRECT_INTENTS:
            continue

        for language in LANGUAGES:
            for subject in vocabulary[language]:
                for index, template in enumerate(
                    NEGATIVE_TEMPLATES[language]
                ):
                    samples.append(
                        create_sample(
                            template.format(subject=subject),
                            "unknown",
                            language,
                            f"unknown:{intent}:{language}:negative:{index}",
                        )
                    )

    for language, examples in UNKNOWN_EXAMPLES.items():
        for index, text in enumerate(examples):
            samples.append(
                create_sample(
                    text,
                    "unknown",
                    language,
                    f"unknown:{language}:manual:{index}",
                )
            )

    return samples


def validate_samples(samples):
    grouped = defaultdict(list)

    for sample in samples:
        key = normalize_text(sample["text"])

        if key:
            grouped[key].append(sample)

    valid = []
    duplicates = 0
    conflicts = 0

    for records in grouped.values():
        labels = {record["intent"] for record in records}

        if len(labels) > 1:
            conflicts += 1
            continue

        valid.append(records[0])
        duplicates += len(records) - 1

    return valid, duplicates, conflicts


def print_statistics(df):
    print("\n" + "=" * 55)
    print("AURIX INTENT DATASET")
    print("=" * 55)

    print(f"Total samples: {len(df)}")
    print(f"Intent classes: {df['intent'].nunique()}")
    print(f"Languages: {df['language'].nunique()}")
    print(f"Template families: {df['template_id'].nunique()}")

    print("\nINTENT DISTRIBUTION")
    print(df["intent"].value_counts().to_string())

    print("\nLANGUAGE DISTRIBUTION")
    print(df["language"].value_counts().to_string())

    print("\nINTENT-LANGUAGE DISTRIBUTION")
    print(pd.crosstab(df["intent"], df["language"]))

    print("\nRANDOM DATASET SAMPLES")
    print(
        df.sample(
            min(10, len(df)),
            random_state=SEED,
        )[["text", "intent", "language"]].to_string(
            index=False
        )
    )


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    positive = generate_positive_samples()
    negative = generate_negative_samples()

    all_samples = positive + negative

    valid, duplicates, conflicts = validate_samples(
        all_samples
    )

    random.Random(SEED).shuffle(valid)

    df = pd.DataFrame(valid)

    output_file = OUTPUT_DIR / "intent_dataset.csv"

    df.to_csv(
        output_file,
        index=False,
        encoding="utf-8-sig",
    )

    print(f"Positive candidates: {len(positive)}")
    print(f"Negative candidates: {len(negative)}")
    print(f"Total generated candidates: {len(all_samples)}")
    print(f"Duplicate records removed: {duplicates}")
    print(f"Conflicting text groups removed: {conflicts}")

    print_statistics(df)

    print(f"\nDataset saved to: {output_file}")


if __name__ == "__main__":
    main()
