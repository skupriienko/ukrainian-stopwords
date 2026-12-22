# Changelog

All notable changes to this project will be documented in this file.

## [2.0.2] - 2026-12-22

- Package 4 unreleased post-v2.0.1 commit(s) (chore(ci): standardize pre-commit v4 gates and 2027 hygiene; chore(ci): configure Dependabot weekly updates; chore: sync remote history preserving v2.0.1 upgrades; Split licensing: MIT for code and CC BY-SA 4.0 for dictionary data) and synchronize pyproject.toml and __version__ to 2.0.2.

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
