import json
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = Path(r"C:\Users\Plubs\Documents\MDCU\medumore-challenge-mentor")
HTML_URI = (BASE / "index.html").as_uri()
PDF_PATH = BASE / "MedUMORE_Challenge_Mentor_Summary.pdf"
MANIFEST_PATH = BASE / "transcripts" / "manifest.json"


def main():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    print("Manifest entries:", manifest["total_rows"], "| Counts:", manifest["status_counts"])
    ha = manifest.get("hub_audit", {})
    print("Hub audit:", ha.get("total_hub_items"), "Hub items |", ha.get("by_category"), "|", ha.get("by_status"))
    tmp_files = [p for p in (BASE / "tmp").rglob("*") if p.is_file()] if (BASE / "tmp").exists() else []
    print("Leftover tmp files:", len(tmp_files))

    errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 900})
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)

        page.goto(HTML_URI, wait_until="networkidle")
        topic_count = page.locator(".topic-card").count()
        sumo_count = page.locator(".sumo-card").count()
        sumo_hub_count = page.locator('.sumo-card[data-hub="true"]').count()
        audit_outside_rows = page.locator("#hub-audit tbody tr").count()
        print(f"Rendered topics: {topic_count} | Sumo cards: {sumo_count} (Hub: {sumo_hub_count}) | Audit outside rows: {audit_outside_rows}")

        # Test Game 2 filter
        page.get_by_text("Game 2 (12)").click()
        vis_g2 = page.locator(".topic-card:not(.hidden)").count()
        # Test Game 4 filter
        page.get_by_text("Game 4 (7)").click()
        vis_g4 = page.locator(".topic-card:not(.hidden)").count()
        # Reset to All
        page.get_by_text("ทั้งหมด (19)").click()

        # Test Hub-only filter
        page.locator("#btn-hub").click()
        vis_hub_topics = page.locator(".topic-card:not(.hidden)").count()
        vis_hub_sumo = page.locator(".sumo-card:not(.hidden)").count()
        page.locator("#btn-hub").click()

        # Test search
        page.fill("#search", "1669")
        vis_search = page.locator(".topic-card:not(.hidden)").count()
        page.fill("#search", "")

        # Test hide answers toggle
        page.locator("#btn-ans").click()
        has_hide = page.evaluate("document.body.classList.contains('hide-answers')")
        page.locator("#btn-ans").click()

        print(f"Filter checks -> G2={vis_g2}, G4={vis_g4}, HubTopics={vis_hub_topics}, HubSumo={vis_hub_sumo}, Search('1669')={vis_search}, HideToggle={has_hide}")
        print(f"JS console/page errors: {len(errors)}")
        if errors:
            print("ERRORS:", errors[:5])

        # Force fresh PDF export with answers revealed and all topics visible
        if PDF_PATH.exists():
            PDF_PATH.unlink()
        page.pdf(
            path=str(PDF_PATH),
            format="A4",
            margin={"top": "12mm", "right": "12mm", "bottom": "12mm", "left": "12mm"},
            print_background=True,
        )
        print(f"Exported fresh PDF via Playwright: {PDF_PATH.stat().st_size} bytes")
        browser.close()


if __name__ == "__main__":
    main()
