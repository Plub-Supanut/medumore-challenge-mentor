import json
import re
import shutil
import subprocess
import time
from pathlib import Path

BASE = Path(r"C:\Users\Plubs\Documents\MDCU\medumore-challenge-mentor")
MATCHES = BASE / "data" / "matches.json"
OUT = BASE / "data" / "nolink_drive_matches.json"
GDRIVE = shutil.which("gdrive") or "gdrive"


def search_drive(query: str) -> list[dict]:
    for attempt in range(4):
        p = subprocess.run(
            [GDRIVE, "readonly", "search", "--name-contains", query, "--max", "10", "--json"],
            capture_output=True, text=True, encoding="utf-8", errors="replace"
        )
        if p.returncode == 0 and p.stdout.strip():
            try:
                return json.loads(p.stdout)
            except Exception:
                return []
        if "RATE_LIMIT_EXCEEDED" in p.stderr or "403" in p.stderr or "429" in p.stderr:
            wait = 15 * (attempt + 1)
            print(f"Rate limit on '{query}', sleeping {wait}s...")
            time.sleep(wait)
        else:
            print(f"Search error for '{query}': {p.stderr[:200]}")
            return []
    return []


def main():
    rows = json.loads(MATCHES.read_text(encoding="utf-8"))
    nolink = []
    seen_titles = set()
    for r in rows:
        if not r["medumore_url"] and not r["video_url"]:
            if r["title"] not in seen_titles:
                seen_titles.add(r["title"])
                nolink.append(r)

    print(f"Searching Drive for {len(nolink)} unique no-link titles...")
    results = []
    for r in nolink:
        clean_title = re.sub(r"^หมอขอแชร์\s*:\s*", "", r["title"]).strip()
        # Use a distinctive keyword phrase from the title
        kw = re.sub(r'[?!."“”…]', " ", clean_title).strip()
        words = [w for w in kw.split() if len(w) >= 2]
        query = words[0] if words else clean_title[:15]
        # Prefer longer phrase if short first word
        if len(query) < 6 and len(words) >= 2:
            query = " ".join(words[:2])
        hits = search_drive(query)
        mp4_hits = [h for h in hits if "video" in (h.get("mimeType") or "") or (h.get("name") or "").endswith(".mp4")]
        results.append({
            "title": r["title"],
            "speaker": r["speaker"],
            "topic": r["topic"],
            "query": query,
            "mp4_hits": [{"id": h.get("id"), "name": h.get("name"), "size": h.get("size")} for h in mp4_hits],
            "all_hit_count": len(hits),
        })
        print(f"  [{query}] -> {len(mp4_hits)} video hits (of {len(hits)}) for {r['title'][:45]}")
        time.sleep(2.5)

    OUT.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    found = sum(1 for x in results if x["mp4_hits"])
    print(f"Done: {found}/{len(results)} matched Drive video files")


if __name__ == "__main__":
    main()
