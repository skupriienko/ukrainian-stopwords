# Specification: `ukrainian-stopwords`

## Purpose
Provide a curated, linguistically categorized Ukrainian stopwords dictionary and zero-dependency Python helper library (`ukrainian_stopwords`) for tokenization, stopword filtering, and multi-word phrase removal without silently corrupting sentiment negations or apostrophe variants.

## Scope & Data Model
- **Source of Truth**: `data/categories/*.txt` (UTF-8, NFC-normalized, sorted).
- **Tiers**:
  - `core`: Strict grammatical stopwords (prepositions, conjunctions, particles, negations, pronouns, auxiliary/modal verbs, deictic & discourse adverbs).
  - `extended`: `core` plus spelled-out numerals, common abbreviations/single letters, interjections, and corpus boilerplate.
  - `phrases`: Multi-word stop phrases (`data/phrases_ua.txt`).
- **Packaged Artifact**: `src/ukrainian_stopwords/data/stopwords_ua.json`.

## Public Python API
- `get_stopwords(tier="extended", *, keep_negations=False, apostrophe="all", include_phrases=False) -> frozenset[str]`
- `get_stopword_phrases(apostrophe="all") -> frozenset[str]`
- `tokenize_ukrainian(text: str) -> list[str]` (preserves internal `'`, `’`, `ʼ`, and hyphens)
- `remove_stopwords(text_or_tokens, *, tier="extended", keep_negations=False, lowercase=False) -> list[str]`

## Invariants & Constraints
1. Zero runtime dependencies (Python `>=3.10` stdlib only).
2. Deterministic, offline operation with no network calls.
3. All apostrophe variants (`'`, `’`, `ʼ`) are supported consistently.
4. `scripts/build_datasets.py --check` verifies parity between `data/categories/*.txt` and generated outputs.
