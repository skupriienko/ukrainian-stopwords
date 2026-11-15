"""Deterministically build and validate Ukrainian stopword distribution files."""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

VERSION = "2.0.0"

CORE_CATEGORIES: tuple[str, ...] = (
    "negations",
    "prepositions",
    "conjunctions",
    "particles",
    "pronouns",
    "aux_verbs",
    "adverbs_discourse",
)

EXTENDED_ONLY_CATEGORIES: tuple[str, ...] = (
    "numerals",
    "abbreviations_letters",
    "interjections",
    "boilerplate",
)

UNIGRAM_CATEGORIES: tuple[str, ...] = CORE_CATEGORIES + EXTENDED_ONLY_CATEGORIES
PHRASE_CATEGORY = "phrases_multiword"
ALL_CATEGORIES: tuple[str, ...] = UNIGRAM_CATEGORIES + (PHRASE_CATEGORY,)

_UK_UNIGRAM_RE = re.compile(r"^[а-яґєії'-]+$")
_UK_PHRASE_RE = re.compile(r"^[а-яґєії'-]+(?: [а-яґєії'-]+)+$")


def validate_category_file(path: Path, *, is_phrase: bool) -> list[str]:
    """Read and strictly validate a category source file."""
    if not path.is_file():
        raise ValueError(f"Missing category file: {path}")

    raw = path.read_text(encoding="utf-8")
    if not raw.endswith("\n"):
        raise ValueError(f"{path.name}: must end with a trailing newline")

    lines = raw.splitlines()
    if not lines:
        raise ValueError(f"{path.name}: category file must not be empty")

    pattern = _UK_PHRASE_RE if is_phrase else _UK_UNIGRAM_RE
    seen: set[str] = set()
    validated: list[str] = []

    for idx, entry in enumerate(lines, start=1):
        if entry == "":
            raise ValueError(f"{path.name}:{idx}: blank line is not allowed")
        if entry != entry.strip():
            raise ValueError(f"{path.name}:{idx}: leading/trailing whitespace in {entry!r}")
        if unicodedata.normalize("NFC", entry) != entry:
            raise ValueError(f"{path.name}:{idx}: entry {entry!r} is not NFC-normalized")
        if entry != entry.lower():
            raise ValueError(f"{path.name}:{idx}: entry {entry!r} must be lowercase")
        if entry == "ь":
            raise ValueError(f"{path.name}:{idx}: standalone 'ь' is not allowed")
        if not pattern.match(entry):
            raise ValueError(f"{path.name}:{idx}: invalid characters or spacing in {entry!r}")
        if entry in seen:
            raise ValueError(f"{path.name}:{idx}: duplicate entry {entry!r}")
        seen.add(entry)
        validated.append(entry)

    if validated != sorted(validated):
        raise ValueError(f"{path.name}: entries must be sorted in ascending Unicode order")

    return validated


def load_and_validate_categories(repo_root: Path) -> dict[str, list[str]]:
    """Load all category files and enforce zero overlap across unigram categories."""
    cat_dir = repo_root / "data" / "categories"
    found_files = {p.stem for p in cat_dir.glob("*.txt")}
    expected_files = set(ALL_CATEGORIES)
    if found_files != expected_files:
        extra = sorted(found_files - expected_files)
        missing = sorted(expected_files - found_files)
        raise ValueError(f"Category directory mismatch: missing={missing}, unexpected={extra}")

    categories: dict[str, list[str]] = {}
    seen_unigrams: dict[str, str] = {}

    for name in ALL_CATEGORIES:
        is_phrase = name == PHRASE_CATEGORY
        entries = validate_category_file(cat_dir / f"{name}.txt", is_phrase=is_phrase)
        if not is_phrase:
            for word in entries:
                if word in seen_unigrams:
                    raise ValueError(
                        f"Duplicate unigram {word!r} in {name}.txt and {seen_unigrams[word]}.txt"
                    )
                seen_unigrams[word] = name
        categories[name] = entries

    return categories


def build_artifacts(repo_root: Path) -> dict[Path, str]:
    """Compute expected generated file contents keyed by repository-relative Path."""
    categories = load_and_validate_categories(repo_root)

    core_words = sorted({w for name in CORE_CATEGORIES for w in categories[name]})
    extended_words = sorted({w for name in UNIGRAM_CATEGORIES for w in categories[name]})
    phrases = list(categories[PHRASE_CATEGORY])

    payload = {
        "version": VERSION,
        "counts": {
            "core": len(core_words),
            "extended": len(extended_words),
            "phrases": len(phrases),
            "categories": {name: len(entries) for name, entries in categories.items()},
        },
        "categories": categories,
        "tiers": {
            "core": core_words,
            "extended": extended_words,
            "phrases": phrases,
        },
    }
    json_text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"

    extended_repr = repr(extended_words)
    extended_set_repr = "{" + extended_repr[1:-1] + "}"

    return {
        repo_root / "data" / "stopwords_core.txt": "\n".join(core_words) + "\n",
        repo_root / "data" / "stopwords_extended.txt": "\n".join(extended_words) + "\n",
        repo_root / "data" / "phrases_ua.txt": "\n".join(phrases) + "\n",
        repo_root / "data" / "stopwords_ua.json": json_text,
        repo_root / "src" / "ukrainian_stopwords" / "data" / "stopwords_ua.json": json_text,
        repo_root / "stopwords_ua.txt": "\n".join(extended_words),
        repo_root / "stopwords_ua_list.txt": extended_repr,
        repo_root / "stopwords_ua_set.txt": extended_set_repr,
    }


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for building or checking generated stopword artifacts."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify that all generated files are up to date without writing changes.",
    )
    args = parser.parse_args(argv)

    repo_root = Path(__file__).resolve().parent.parent
    artifacts = build_artifacts(repo_root)

    if args.check:
        mismatches: list[Path] = []
        for path, expected in artifacts.items():
            if not path.is_file() or path.read_text(encoding="utf-8") != expected:
                mismatches.append(path.relative_to(repo_root))
        if mismatches:
            print("Generated files are out of date:", ", ".join(str(p) for p in mismatches))
            return 1
        print("All stopword datasets and JSON artifacts are valid and up to date.")
        return 0

    for path, content in artifacts.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    print(f"Built {len(artifacts)} stopword distribution files successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
