# Changelog

All notable changes to this project will be documented in this file.

## [2.0.1] - 2026-12-08

### Changed
- Updated repository URLs and metadata to `https://github.com/skupriienko/ukrainian-stopwords`.
- Added `docs/spec.md`, `CHANGELOG.md`, and `examples/quickstart.py`.
- Polished `README.md` with pain-first problem framing, technical architecture reference, non-goals, and maintainer details.

## [2.0.0] - 2026-11-15

### Added
- Categorized source-of-truth word lists under `data/categories/*.txt`.
- Zero-dependency `ukrainian_stopwords` Python package (`core`, `extended`, and `phrases` tiers).
- Apostrophe-safe tokenization and `keep_negations` toggle.
