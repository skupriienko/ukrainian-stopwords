"""Usage examples for ukrainian-stopwords (package API, raw text file, and pandas)."""

from __future__ import annotations

import importlib
import importlib.util
from pathlib import Path
from typing import Any

from ukrainian_stopwords import (
    get_phrases,
    get_stopwords,
    remove_stopwords,
    tokenize_ukrainian,
)


def main() -> None:
    """Demonstrate tokenization, stopword filtering, sentiment mode, and raw file loading."""
    sample = (
        "Це не поганий результат, але з-під землі дістали дев’ять старих монет — "
        "рух транспорту на вокзалі був відкритий ще вчора."
    )

    tokens = tokenize_ukrainian(sample)
    print("Tokens:", tokens)

    # 1. Standard filtering (extended tier, handles ', ’, and ʼ automatically)
    cleaned_extended = remove_stopwords(tokens, tier="extended")
    print("Extended (topic modeling):", cleaned_extended)

    # 2. Sentiment-safe filtering (core tier + keep_negations=True preserves 'не')
    cleaned_sentiment = remove_stopwords(tokens, tier="core", keep_negations=True)
    print("Core + keep_negations (sentiment):", cleaned_sentiment)

    # 3. Loading raw text file directly (O(1) set lookup)
    raw_path = Path(__file__).resolve().parent / "stopwords_ua.txt"
    raw_stopwords = frozenset(raw_path.read_text(encoding="utf-8").splitlines())
    cleaned_raw = [tok for tok in tokens if tok.lower() not in raw_stopwords]
    print("Raw stopwords_ua.txt count:", len(raw_stopwords))
    print("Filtered via raw file:", cleaned_raw)

    # 4. Multi-word stop phrases
    phrases = get_phrases()
    print("Sample multi-word phrases loaded:", len(phrases))

    # 5. Optional pandas DataFrame integration
    if importlib.util.find_spec("pandas") is None:
        return

    pd: Any = importlib.import_module("pandas")
    stop_words_ua = get_stopwords("extended")
    df = pd.DataFrame({"text": [sample]})
    df["tokens_clean"] = df["text"].apply(
        lambda text: remove_stopwords(tokenize_ukrainian(text), stopwords=stop_words_ua)
    )
    print("Pandas output:\n", df[["tokens_clean"]])


if __name__ == "__main__":
    main()
