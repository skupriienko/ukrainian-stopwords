"""Tests for the ukrainian_stopwords package and generated datasets."""

from __future__ import annotations

import ast
import json
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import build_datasets  # noqa: E402
from ukrainian_stopwords import (  # noqa: E402
    get_phrases,
    get_stopwords,
    list_categories,
    normalize_apostrophes,
    remove_stopwords,
    tokenize_ukrainian,
)


class StopwordsDatasetTest(unittest.TestCase):
    """Validate dataset integrity, build reproducibility, and Python API behavior."""

    def test_build_script_check_passes(self) -> None:
        self.assertEqual(build_datasets.main(["--check"]), 0)

    def test_categories_disjoint_and_valid(self) -> None:
        categories = build_datasets.load_and_validate_categories(REPO_ROOT)
        self.assertEqual(tuple(categories.keys()), build_datasets.ALL_CATEGORIES)
        self.assertEqual(list_categories(), build_datasets.ALL_CATEGORIES)

        seen: set[str] = set()
        for name in build_datasets.UNIGRAM_CATEGORIES:
            words = set(categories[name])
            self.assertFalse(seen & words, f"Overlap found in {name}: {seen & words}")
            seen |= words

    def test_purged_noise_and_polarity_words_absent(self) -> None:
        extended = get_stopwords("extended", apostrophe="ascii")
        purged = [
            "рух",
            "тил",
            "рим",
            "кий",
            "інь",
            "янь",
            "добре",
            "краще",
            "прекрасно",
            "людина",
            "люди",
            "п'я",
            "ф'ю",
            "ь",
        ]
        for word in purged:
            self.assertNotIn(word, extended, f"Purged word {word!r} should not be present")

    def test_core_stopwords_and_numerals_present(self) -> None:
        core = get_stopwords("core", apostrophe="ascii")
        extended = get_stopwords("extended", apostrophe="ascii")
        self.assertLess(len(core), len(extended))
        for word in ("і", "в", "на", "що", "з-під", "зокрема", "наприклад", "відтак", "не"):
            self.assertIn(word, core)
        for num in ("нуль", "тридцять", "сорок", "сто", "перша", "другого", "п'ять"):
            self.assertIn(num, extended)
            self.assertNotIn(num, core)

    def test_apostrophe_variants(self) -> None:
        all_sw = get_stopwords("extended", apostrophe="all")
        self.assertIn("п'ять", all_sw)
        self.assertIn("п\u2019ять", all_sw)
        self.assertIn("п\u02bcять", all_sw)

        typographic_only = get_stopwords("extended", apostrophe="typographic")
        self.assertIn("п\u2019ять", typographic_only)
        self.assertNotIn("п'ять", typographic_only)

        self.assertEqual(normalize_apostrophes("дев\u2019ять і п\u02bcять"), "дев'ять і п'ять")

    def test_keep_negations_preserves_negative_particles(self) -> None:
        negations = ("не", "ні", "ані", "нема", "немає")
        sw_default = get_stopwords("core", keep_negations=False)
        sw_sentiment = get_stopwords("core", keep_negations=True)
        for neg in negations:
            self.assertIn(neg, sw_default)
            self.assertNotIn(neg, sw_sentiment)

    def test_tokenize_and_remove_stopwords(self) -> None:
        text = "Це не погано: дев’ять книг із-під столу!"
        tokens = tokenize_ukrainian(text)
        self.assertEqual(tokens, ["Це", "не", "погано", "дев’ять", "книг", "із-під", "столу"])

        filtered = remove_stopwords(tokens, tier="extended", keep_negations=True)
        self.assertEqual(filtered, ["не", "погано", "книг", "столу"])

    def test_phrases_and_category_selection(self) -> None:
        phrases = get_phrases(apostrophe="all")
        self.assertIn("на відміну від", phrases)
        self.assertIn("у зв\u2019язку з", phrases)
        self.assertIn("до речі", phrases)

        only_neg = get_stopwords(categories=["negations"])
        self.assertEqual(only_neg, frozenset({"не", "ні", "ані", "нема", "немає"}))

        with_phrases = get_stopwords("core", include_phrases=True, apostrophe="ascii")
        self.assertIn("на відміну від", with_phrases)

    def test_invalid_arguments_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            get_stopwords("invalid")  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            get_stopwords(categories=["nonexistent"])
        with self.assertRaises(ValueError):
            get_stopwords(apostrophe="invalid")  # type: ignore[arg-type]

    def test_generated_files_and_legacy_parity(self) -> None:
        json_data = json.loads((REPO_ROOT / "data" / "stopwords_ua.json").read_text("utf-8"))
        legacy_txt = (REPO_ROOT / "stopwords_ua.txt").read_text("utf-8").split("\n")
        legacy_list = ast.literal_eval((REPO_ROOT / "stopwords_ua_list.txt").read_text("utf-8"))
        legacy_set = ast.literal_eval((REPO_ROOT / "stopwords_ua_set.txt").read_text("utf-8"))

        self.assertEqual(legacy_txt, json_data["tiers"]["extended"])
        self.assertEqual(legacy_list, legacy_txt)
        self.assertEqual(legacy_set, set(legacy_txt))
        self.assertEqual(len(legacy_txt), json_data["counts"]["extended"])


if __name__ == "__main__":
    unittest.main()
