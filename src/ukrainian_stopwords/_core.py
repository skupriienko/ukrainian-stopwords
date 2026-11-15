"""Core loading, normalization, and stopword filtering helpers."""

from __future__ import annotations

import json
import re
import unicodedata
from collections.abc import Iterable
from collections.abc import Set as AbstractSet
from functools import lru_cache
from importlib.resources import files
from typing import Literal, TypedDict

Tier = Literal["core", "extended"]
ApostropheStyle = Literal["ascii", "typographic", "modifier", "all"]

_APOSTROPHES: tuple[str, ...] = ("'", "\u2019", "\u02bc")
_APOSTROPHE_MAP: dict[ApostropheStyle, str] = {
    "ascii": "'",
    "typographic": "\u2019",
    "modifier": "\u02bc",
}
_TOKEN_RE = re.compile(
    r"[0-9A-Za-zА-Яа-яҐґЄєІіЇї]+(?:['\u2019\u02bc-][0-9A-Za-zА-Яа-яҐґЄєІіЇї]+)*"
)


class _CountsPayload(TypedDict):
    core: int
    extended: int
    phrases: int
    categories: dict[str, int]


class _TiersPayload(TypedDict):
    core: list[str]
    extended: list[str]
    phrases: list[str]


class _DatasetPayload(TypedDict):
    version: str
    counts: _CountsPayload
    categories: dict[str, list[str]]
    tiers: _TiersPayload


@lru_cache(maxsize=1)
def _load_dataset() -> _DatasetPayload:
    raw = (
        files("ukrainian_stopwords")
        .joinpath("data")
        .joinpath("stopwords_ua.json")
        .read_text(encoding="utf-8")
    )
    return json.loads(raw)


def normalize_apostrophes(text: str, target: str = "'") -> str:
    """Normalize Ukrainian apostrophe variants (', ’, ʼ) and NFC composition."""
    normalized = unicodedata.normalize("NFC", text)
    for variant in _APOSTROPHES:
        if variant != target:
            normalized = normalized.replace(variant, target)
    return normalized


def _expand_apostrophes(words: Iterable[str], style: ApostropheStyle) -> frozenset[str]:
    if style == "all":
        expanded: set[str] = set()
        for word in words:
            if "'" in word:
                for variant in _APOSTROPHES:
                    expanded.add(word.replace("'", variant))
            else:
                expanded.add(word)
        return frozenset(expanded)

    if style not in _APOSTROPHE_MAP:
        raise ValueError(
            f"Unsupported apostrophe style {style!r}; "
            "expected 'ascii', 'typographic', 'modifier', or 'all'."
        )
    replacement = _APOSTROPHE_MAP[style]
    if replacement == "'":
        return frozenset(words)
    return frozenset(w.replace("'", replacement) if "'" in w else w for w in words)


def list_categories() -> tuple[str, ...]:
    """Return all available stopword category names in deterministic order."""
    return tuple(_load_dataset()["categories"].keys())


def get_phrases(*, apostrophe: ApostropheStyle = "all") -> frozenset[str]:
    """Return multi-word Ukrainian stop phrases."""
    phrases = _load_dataset()["tiers"]["phrases"]
    return _expand_apostrophes(phrases, apostrophe)


def get_stopwords(
    tier: Tier = "extended",
    *,
    keep_negations: bool = False,
    include_phrases: bool = False,
    categories: Iterable[str] | None = None,
    apostrophe: ApostropheStyle = "all",
) -> frozenset[str]:
    """Return a frozen set of Ukrainian stopwords.

    Args:
        tier: ``"core"`` for strict grammatical stopwords (~1,428 entries) or
            ``"extended"`` (default) to also include numerals, abbreviations,
            single letters, interjections, and boilerplate words.
        keep_negations: When ``True``, exclude negative particles (``не``, ``ні``,
            ``ані``, ``нема``, ``немає``) so sentiment polarity is preserved.
        include_phrases: When ``True``, include multi-word stop phrases in addition
            to unigrams.
        categories: Optional iterable of specific category names from
            :func:`list_categories` to load instead of ``tier``.
        apostrophe: Which apostrophe style(s) to emit: ``"all"`` (default, includes
            ``'``, ``’``, ``ʼ``), ``"ascii"``, ``"typographic"``, or ``"modifier"``.
    """
    dataset = _load_dataset()
    available = dataset["categories"]

    selected: set[str]
    selected_categories: set[str] = set()
    if categories is not None:
        selected = set()
        for name in categories:
            if name not in available:
                known = ", ".join(available.keys())
                raise ValueError(f"Unknown category {name!r}; expected one of: {known}")
            selected_categories.add(name)
            selected.update(available[name])
    elif tier == "core":
        selected = set(dataset["tiers"]["core"])
    elif tier == "extended":
        selected = set(dataset["tiers"]["extended"])
    else:
        invalid_tier: object = tier
        raise ValueError(f"Unsupported tier {invalid_tier!r}; expected 'core' or 'extended'.")

    if include_phrases and "phrases_multiword" not in selected_categories:
        selected.update(dataset["tiers"]["phrases"])

    if keep_negations:
        selected.difference_update(available["negations"])

    return _expand_apostrophes(selected, apostrophe)


def tokenize_ukrainian(text: str) -> list[str]:
    """Tokenize Ukrainian text while preserving internal apostrophes and hyphens."""
    return _TOKEN_RE.findall(unicodedata.normalize("NFC", text))


def remove_stopwords(
    tokens: Iterable[str],
    *,
    stopwords: AbstractSet[str] | None = None,
    lowercase: bool = True,
    tier: Tier = "extended",
    keep_negations: bool = False,
    apostrophe: ApostropheStyle = "all",
) -> list[str]:
    """Filter stopwords out of an iterable of tokens while preserving token order."""
    active_stopwords = (
        stopwords
        if stopwords is not None
        else get_stopwords(tier, keep_negations=keep_negations, apostrophe=apostrophe)
    )
    if lowercase:
        return [tok for tok in tokens if tok.lower() not in active_stopwords]
    return [tok for tok in tokens if tok not in active_stopwords]
