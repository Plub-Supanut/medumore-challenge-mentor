# Changelog

All notable changes to **MedUMORE Challenge Mentor Study Kit** are documented in this file.

The format is based on [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Planned

- Review content against the next MedUMORE Challenge season and refresh any outdated clinical facts.
- Add automated accessibility checks for the interactive filters and practice mode.
- Expand the known-limitations notes as more source clips become downloadable.

## [1.0.0] - 2026-12-06

### Added

- **19 study topics** covering the full MedUMORE Challenge study kit:
  - **Game 2 — วิ่งวิบาก Puzzle:** 12 topics (`g2_01`–`g2_12`).
  - **Game 4 — ซูโม่คุณสมบัติ:** 7 topics (`g4_01`–`g4_07`).
- **186 Sumo cards**, each with exactly 5 clues, an answer, a source tag, and an optional clip pearl/trap note.
- **Provenance labels** on every card and row: `[Hub หลัก]`, `[Sheet นอก Hub]`, and `[เสริม high-yield]`, so learners can see why a fact is in scope.
- **193-item Official Hub Cross-Check** in the page footer, including the 98 `หมอขอเล่า`, 75 `ติดจอ ฬ จุฬา`, and 20 `หมอขอแชร์` items, plus the 34 audited out-of-scope clips and their exclusion reasons.
- **Interactive filters and search** on the single-file HTML page:
  - All topics / Game 2 / Game 4.
  - `เฉพาะ Hub ทางการ` (Official Hub only).
  - `เน้นจุดต้องจำ` (must-memorize only).
  - Free-text search across topics, sections, cards, and clues.
- **Hide-answers practice mode** (`ซ่อนคำตอบ (โหมดซ้อม)`) that blurs answers and pearls until a card is tapped; print styles always reveal answers for a complete study PDF.
- **A4 PDF export** through the browser print dialog, plus the pre-rendered `MedUMORE_Challenge_Mentor_Summary.pdf` attached to the release.
- **Offline-ready single-file HTML** (`index.html`) that works without a build step, server, account, analytics, or network calls.
- **GitHub Pages publishing** from the `main` branch root, with `.nojekyll` so `index.html` and the PDF are served byte-for-byte.
- **CI workflow** (`.github/workflows/ci.yml`) that compiles the scripts, rebuilds `index.html`, verifies the committed output is not stale, runs `scripts/check.py`, and checks whitespace on every push to `main`, every pull request, and manual dispatch.
- **`scripts/check.py`**, a fast zero-dependency Python 3.12 checker for dossier counts (19 topics / 186 cards / 5 clues each), manifest totals (336 rows / 193 Hub items), generated HTML markers, required `plub-standard` files, PNG dimensions, and secret patterns.
- **Repository standard files**: `README.md` with the 13-section layout, `CHANGELOG.md`, `NOTICE.md`, `.gitignore`, `.gitattributes`, `.editorconfig`, issue forms, pull request template, and human-written release notes.
- **Release documentation** in `docs/releases/TEMPLATE.md` and `docs/releases/v1.0.0.md`.

### Changed

- `scripts/build_html.py` now resolves the repository root from `__file__` instead of a hard-coded Windows path, so the deterministic build runs identically on Windows and GitHub Actions `ubuntu-latest`.
- Repository metadata, description, homepage, and topics now point to the public GitHub Pages site and the Official Hub cross-check.
- README rewritten to match [`Plub-Supanut/plub-standard`](https://github.com/Plub-Supanut/plub-standard/blob/main/GITHUB_STANDARD.md), including banner, badges, quick links, screenshots, controls, development commands, release policy, attribution, and license decision.

### Fixed

- Removed the machine-specific absolute path from the HTML build, eliminating a source of non-reproducible builds.
- Normalised line endings through `.gitattributes` to prevent CRLF/LF drift between Windows and Linux.
- Removed the obsolete `[จากคลิป]` source tag from the published page and dossiers; every card now uses one of the three documented provenance labels.

### Security

- No secrets, API keys, personal emails, patient names, hospital numbers (HN), or other patient-identifiable data are committed.
- CI runs with `permissions: contents: read` and uses a read-only checkout.

### Documentation

- Added `NOTICE.md` with MDCU/MedUMORE attribution, the educational disclaimer, privacy notes, and the license decision.
- Added release notes for `v1.0.0` with known limitations for the clips that could not be downloaded as audio.

[Unreleased]: https://github.com/Plub-Supanut/medumore-challenge-mentor/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/Plub-Supanut/medumore-challenge-mentor/releases/tag/v1.0.0
