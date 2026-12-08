"""Runnable quickstart example for ukrainian-stopwords."""

from ukrainian_stopwords import get_stopwords, remove_stopwords, tokenize_ukrainian


def main() -> None:
    text = "Це не поганий результат, але з-під землі дістали дев’ять старих монет."
    tokens = tokenize_ukrainian(text)
    cleaned_extended = remove_stopwords(tokens, tier="extended")
    cleaned_sentiment = remove_stopwords(tokens, tier="core", keep_negations=True)

    print("Original tokens:", tokens)
    print("Extended (topic modeling):", cleaned_extended)
    print("Core + keep_negations (sentiment):", cleaned_sentiment)
    print("Core stopword count:", len(get_stopwords("core", apostrophe="ascii")))


if __name__ == "__main__":
    main()
