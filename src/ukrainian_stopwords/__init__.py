"""Curated Ukrainian stopwords dictionary and lightweight NLP helpers."""

from __future__ import annotations

from ._core import (
    ApostropheStyle,
    Tier,
    get_phrases,
    get_stopwords,
    list_categories,
    normalize_apostrophes,
    remove_stopwords,
    tokenize_ukrainian,
)

__version__ = "2.0.0"

__all__ = [
    "ApostropheStyle",
    "Tier",
    "__version__",
    "get_phrases",
    "get_stopwords",
    "list_categories",
    "normalize_apostrophes",
    "remove_stopwords",
    "tokenize_ukrainian",
]
