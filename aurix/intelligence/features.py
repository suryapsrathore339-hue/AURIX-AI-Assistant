
"""Multilingual TF-IDF feature extraction for AURIX."""

import numpy as np

from sklearn.pipeline import FeatureUnion
from sklearn.feature_extraction.text import TfidfVectorizer

from aurix.intelligence.text_utils import (
    normalize_text as _normalize_text,
    tokenize_text as _tokenize_text,
)


def normalize_text(text: str) -> str:
    """Backward-compatible normalization interface."""

    return _normalize_text(text)


def tokenize_text(text: str) -> list[str]:
    """Backward-compatible tokenization interface."""

    return _tokenize_text(text)


def build_word_vectorizer() -> TfidfVectorizer:
    """Extract word-level unigram and bigram features."""

    return TfidfVectorizer(
        analyzer="word",
        preprocessor=normalize_text,
        tokenizer=tokenize_text,
        token_pattern=None,
        ngram_range=(1, 2),
        min_df=1,
        max_features=5000,
        sublinear_tf=True,
        norm="l2",
        lowercase=False,
        dtype=np.float32,
    )


def build_character_vectorizer() -> TfidfVectorizer:
    """Extract character-level features."""

    return TfidfVectorizer(
        analyzer="char_wb",
        preprocessor=normalize_text,
        ngram_range=(3, 5),
        min_df=2,
        max_features=15000,
        sublinear_tf=True,
        norm="l2",
        lowercase=False,
        dtype=np.float32,
    )


def build_feature_extractor() -> FeatureUnion:
    """Combine word and character TF-IDF features."""

    return FeatureUnion(
        transformer_list=[
            ("word", build_word_vectorizer()),
            ("character", build_character_vectorizer()),
        ],
        transformer_weights={
            "word": 1.0,
            "character": 1.0,
        },
        n_jobs=1,
    )
