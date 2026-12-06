import concurrent.futures
import html
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

BASE = Path(r"C:\Users\Plubs\Documents\MDCU\medumore-challenge-mentor")
MATCHES = BASE / "data" / "matches.json"
OUT_DIR = BASE / "transcripts" / "medumore_meta"


def strip_html(s: str) -> str:
    if not s:
        return ""
    s = re.sub(r"<br\s*/?>", "\n", s, flags=re.I)
    s = re.sub(r"</p\s*>", "\n", s, flags=re.I)
    s = re.sub(r"</li\s*>", "\n", s, flags=re.I)
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s)
    lines = [ln.strip() for ln in s.splitlines()]
    return "\n".join(ln for ln in lines if ln)


def encode_url(url: str) -> str:
    parts = urllib.parse.urlsplit(url)
    path = urllib.parse.quote(urllib.parse.unquote(parts.path), safe="/%")
    return urllib.parse.urlunsplit((parts.scheme, parts.netloc, path, parts.query, parts.fragment))


def fetch_one(item: tuple[str, str]) -> dict:
    slug, url = item
    safe_slug = re.sub(r'[<>:"/\\|?*]', "_", urllib.parse.unquote(slug))
    out_file = OUT_DIR / f"{safe_slug}.json"
    if out_file.exists():
        return {"slug": slug, "status": "skipped"}

    enc_url = encode_url(url)
    req = urllib.request.Request(enc_url, headers={"User-Agent": "Mozilla/5.0"})
    last_err = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                raw_html = resp.read().decode("utf-8", "ignore")
            m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', raw_html, re.S)
            if not m:
                return {"slug": slug, "url": url, "status": "no_next_data"}
            nd = json.loads(m.group(1))
            course = nd.get("props", {}).get("pageProps", {}).get("data", {}).get("data", {})
            if not course:
                return {"slug": slug, "url": url, "status": "empty_course_data"}
            tags = [t.get("title") for t in (course.get("tag") or []) if isinstance(t, dict) and t.get("title")]
            record = {
                "id": course.get("id"),
                "slug": course.get("slug") or slug,
                "url": url,
                "title": course.get("title"),
                "subtitle": course.get("subtitle"),
                "speaker_name": course.get("speaker_name"),
                "department_name": course.get("department_name"),
                "duration_sec": course.get("duration") or course.get("course_duration"),
                "lesson_count": course.get("lesson"),
                "tags": tags,
                "key_search": course.get("key_search"),
                "details_text": strip_html(course.get("details") or ""),
                "description_text": strip_html(course.get("description") or ""),
            }
            out_file.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
            return {"slug": slug, "status": "ok"}
        except Exception as e:
            last_err = str(e)
            time.sleep(1.5 * (attempt + 1))
    return {"slug": slug, "url": url, "status": "error", "error": last_err}


def main():
    rows = json.loads(MATCHES.read_text(encoding="utf-8"))
    seen = {}
    for r in rows:
        if r["medumore_slug"] and r["medumore_url"]:
            seen[r["medumore_slug"]] = r["medumore_url"]
    items = list(seen.items())
    print(f"Fetching {len(items)} MedUMORE course pages...")

    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
        for res in ex.map(fetch_one, items):
            results.append(res)

    ok = sum(1 for x in results if x["status"] in ("ok", "skipped"))
    errs = [x for x in results if x["status"] not in ("ok", "skipped")]
    print(f"Done: {ok}/{len(items)} OK/skipped, {len(errs)} errors")
    if errs:
        (BASE / "data" / "medumore_meta_errors.json").write_text(json.dumps(errs, ensure_ascii=False, indent=2), encoding="utf-8")
        for e in errs[:10]:
            print("  ERR:", e)


if __name__ == "__main__":
    main()
