#!/usr/bin/env python3
"""Fast, zero-dependency repository and HTML sanity checks.

Used by CI on every push to ``main`` and every pull request. Exits 0 only when
all checks pass, so it can be used as a release gate.

Run from anywhere:

    python scripts/check.py
"""

from __future__ import annotations

import json
import re
import struct
import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent

DOSSIER_FILES = ("g2_part1.json", "g2_part2.json", "g4_part1.json", "g4_part2.json")
EXPECTED_G2_TOPICS = 12
EXPECTED_G4_TOPICS = 7
EXPECTED_TOTAL_TOPICS = 19
EXPECTED_SUMO_CARDS = 186
EXPECTED_CLUES_PER_CARD = 5

ALLOWED_SOURCE_TAGS = {
    "[Hub หลัก]",
    "[Sheet นอก Hub]",
    "[เสริม high-yield]",
}
FORBIDDEN_TAG = "[จากคลิป]"

EXPECTED_MANIFEST_ROWS = 336
EXPECTED_HUB_ITEMS = 193

REQUIRED_FILES = (
    "README.md",
    "CHANGELOG.md",
    "NOTICE.md",
    ".gitignore",
    ".gitattributes",
    ".editorconfig",
    ".nojekyll",
    "assets/social-preview.png",
    "assets/preview-desktop.png",
    "assets/preview-sumo.png",
    "docs/releases/TEMPLATE.md",
    "docs/releases/v1.0.0.md",
    ".github/workflows/ci.yml",
    ".github/PULL_REQUEST_TEMPLATE.md",
    ".github/ISSUE_TEMPLATE/config.yml",
    ".github/ISSUE_TEMPLATE/bug_report.yml",
    ".github/ISSUE_TEMPLATE/content_correction.yml",
)

# Patterns are assembled at runtime so this file never contains a literal
# credential prefix that the scanner itself would flag.
SECRET_PATTERNS = (
    ("GitHub classic PAT", re.compile("gh" + "p_")),
    ("GitHub OAuth token", re.compile("gh" + "o_")),
    ("Google API key", re.compile("AI" + "za")),
    ("PEM private key", re.compile("BEGIN " + "PRIVATE KEY")),
    ("OpenAI-style key", re.compile("sk-" + r"[A-Za-z0-9]{20,}")),
)


class HTMLAudit(HTMLParser):
    """Collect class tokens and element ids from the generated page."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.classes: Counter[str] = Counter()
        self.ids: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        for token in (values.get("class") or "").split():
            self.classes[token] += 1
        if values.get("id"):
            self.ids.add(str(values["id"]))


def png_size(path: Path) -> tuple[int, int] | None:
    """Return (width, height) from a PNG IHDR chunk without third-party libs."""
    try:
        with path.open("rb") as handle:
            header = handle.read(24)
    except OSError:
        return None
    if len(header) < 24 or header[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", header[16:24])


def load_json(path: Path, errors: list[str]) -> dict | None:
    try:
        payload = path.read_text(encoding="utf-8")
    except OSError as exc:
        errors.append(f"{path.relative_to(BASE)}: cannot read ({exc})")
        return None
    try:
        data = json.loads(payload)
    except json.JSONDecodeError as exc:
        errors.append(f"{path.relative_to(BASE)}: invalid JSON ({exc})")
        return None
    if not isinstance(data, dict):
        errors.append(f"{path.relative_to(BASE)}: top-level JSON must be an object")
        return None
    return data


def check_dossiers(errors: list[str]) -> tuple[int, int, int]:
    g2_topics = 0
    g4_topics = 0
    sumo_cards = 0

    for name in DOSSIER_FILES:
        path = BASE / "data" / "dossiers" / name
        if not path.is_file():
            errors.append(f"data/dossiers/{name}: missing")
            continue
        raw = path.read_text(encoding="utf-8")
        if FORBIDDEN_TAG in raw:
            errors.append(f"data/dossiers/{name}: contains forbidden tag {FORBIDDEN_TAG}")
        data = load_json(path, errors)
        if data is None:
            continue

        game = str(data.get("game", ""))
        topics = data.get("topics")
        if not isinstance(topics, list):
            errors.append(f"data/dossiers/{name}: 'topics' must be a list")
            continue

        for topic in topics:
            if not isinstance(topic, dict):
                errors.append(f"data/dossiers/{name}: topic entry is not an object")
                continue
            topic_id = topic.get("id", "?")
            if game.startswith("Game 2"):
                g2_topics += 1
            elif game.startswith("Game 4"):
                g4_topics += 1
                cards = topic.get("cards")
                if not isinstance(cards, list):
                    errors.append(f"{name}: topic {topic_id} has no 'cards' list")
                    continue
                for index, card in enumerate(cards, 1):
                    sumo_cards += 1
                    label = f"{name}: topic {topic_id} card {index}"
                    if not isinstance(card, dict):
                        errors.append(f"{label} is not an object")
                        continue
                    clues = card.get("clues")
                    if not isinstance(clues, list) or len(clues) != EXPECTED_CLUES_PER_CARD:
                        errors.append(f"{label} must have exactly {EXPECTED_CLUES_PER_CARD} clues")
                    if not str(card.get("answer", "")).strip():
                        errors.append(f"{label} has an empty answer")
                    if card.get("source_tag") not in ALLOWED_SOURCE_TAGS:
                        errors.append(f"{label} has unexpected source_tag {card.get('source_tag')!r}")
            else:
                errors.append(f"data/dossiers/{name}: unknown game {game!r}")

    if g2_topics != EXPECTED_G2_TOPICS:
        errors.append(f"Game 2 topic count is {g2_topics}, expected {EXPECTED_G2_TOPICS}")
    if g4_topics != EXPECTED_G4_TOPICS:
        errors.append(f"Game 4 topic count is {g4_topics}, expected {EXPECTED_G4_TOPICS}")
    if g2_topics + g4_topics != EXPECTED_TOTAL_TOPICS:
        errors.append(
            f"total topic count is {g2_topics + g4_topics}, expected {EXPECTED_TOTAL_TOPICS}"
        )
    if sumo_cards != EXPECTED_SUMO_CARDS:
        errors.append(f"Sumo card count is {sumo_cards}, expected {EXPECTED_SUMO_CARDS}")

    return g2_topics, g4_topics, sumo_cards


def check_manifest(errors: list[str]) -> tuple[int, int]:
    path = BASE / "transcripts" / "manifest.json"
    if not path.is_file():
        errors.append("transcripts/manifest.json: missing")
        return 0, 0
    data = load_json(path, errors)
    if data is None:
        return 0, 0

    total_rows = data.get("total_rows")
    hub_audit = data.get("hub_audit")
    total_hub = hub_audit.get("total_hub_items") if isinstance(hub_audit, dict) else None

    if total_rows != EXPECTED_MANIFEST_ROWS:
        errors.append(f"manifest total_rows is {total_rows!r}, expected {EXPECTED_MANIFEST_ROWS}")
    if total_hub != EXPECTED_HUB_ITEMS:
        errors.append(
            f"manifest hub_audit.total_hub_items is {total_hub!r}, "
            f"expected {EXPECTED_HUB_ITEMS}"
        )
    rows = data.get("rows")
    if isinstance(rows, list) and len(rows) != EXPECTED_MANIFEST_ROWS:
        errors.append(f"manifest rows length is {len(rows)}, expected {EXPECTED_MANIFEST_ROWS}")
    return int(total_rows or 0), int(total_hub or 0)


def check_html(errors: list[str]) -> tuple[int, int]:
    path = BASE / "index.html"
    if not path.is_file():
        errors.append("index.html: missing")
        return 0, 0

    text = path.read_text(encoding="utf-8")
    if FORBIDDEN_TAG in text:
        errors.append(f"index.html: contains forbidden tag {FORBIDDEN_TAG}")

    audit = HTMLAudit()
    try:
        audit.feed(text)
        audit.close()
    except Exception as exc:  # HTMLParser is lenient; this is a guard only.
        errors.append(f"index.html: could not be parsed ({exc})")

    topic_cards = audit.classes.get("topic-card", 0)
    sumo_cards = audit.classes.get("sumo-card", 0)
    if topic_cards != EXPECTED_TOTAL_TOPICS:
        errors.append(
            f"index.html: {topic_cards} topic cards, expected {EXPECTED_TOTAL_TOPICS}"
        )
    # The generated markup is `class="sumo-card searchable"`, so count the class
    # token rather than a fixed attribute string.
    if sumo_cards != EXPECTED_SUMO_CARDS:
        errors.append(f"index.html: {sumo_cards} sumo cards, expected {EXPECTED_SUMO_CARDS}")
    for element_id in ("hub-audit", "btn-hub"):
        if element_id not in audit.ids:
            errors.append(f'index.html: missing id="{element_id}"')
    return topic_cards, sumo_cards


def check_required_files(errors: list[str]) -> int:
    present = 0
    for relative in REQUIRED_FILES:
        path = BASE / relative
        if not path.is_file():
            errors.append(f"required file missing: {relative}")
            continue
        if relative != ".nojekyll" and path.stat().st_size == 0:
            errors.append(f"required file is empty: {relative}")
            continue
        present += 1

    social = BASE / "assets" / "social-preview.png"
    if social.is_file():
        size = png_size(social)
        if size != (1280, 640):
            errors.append(f"assets/social-preview.png is {size}, expected (1280, 640)")
        if social.stat().st_size > 1024 * 1024:
            errors.append("assets/social-preview.png exceeds GitHub's 1 MB limit")
    return present


def check_secrets(errors: list[str]) -> int:
    scan_files: list[Path] = sorted((BASE / "scripts").glob("*.py"))
    scan_files.extend((BASE / "index.html", BASE / "README.md"))
    docs = BASE / "docs"
    if docs.is_dir():
        scan_files.extend(sorted(docs.rglob("*.md")))

    scanned = 0
    for path in scan_files:
        if not path.is_file():
            continue
        scanned += 1
        text = path.read_text(encoding="utf-8", errors="replace")
        relative = path.relative_to(BASE)
        for line_number, line in enumerate(text.splitlines(), 1):
            for label, pattern in SECRET_PATTERNS:
                if pattern.search(line):
                    errors.append(f"possible secret ({label}) in {relative}:{line_number}")
    return scanned


def main() -> int:
    errors: list[str] = []

    g2_topics, g4_topics, sumo_cards = check_dossiers(errors)
    manifest_rows, hub_items = check_manifest(errors)
    topic_cards, html_sumo = check_html(errors)
    present = check_required_files(errors)
    scanned = check_secrets(errors)

    if errors:
        print("Repository checks FAILED:")
        for message in errors:
            print(f"  - {message}")
        print(f"\n{len(errors)} problem(s) found.")
        return 1

    print("Repository checks passed.")
    print(
        f"  dossiers : {g2_topics + g4_topics} topics "
        f"(Game 2: {g2_topics} / Game 4: {g4_topics}), {sumo_cards} Sumo cards"
    )
    print(
        f"  manifest : {manifest_rows} rows, {hub_items} Official Hub items"
    )
    print(
        f"  HTML     : {topic_cards} topic cards, {html_sumo} Sumo cards, "
        f"hub-audit + btn-hub present"
    )
    print(f"  files    : {present}/{len(REQUIRED_FILES)} required files present")
    print(f"  secrets  : 0 findings in {scanned} scanned text files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
