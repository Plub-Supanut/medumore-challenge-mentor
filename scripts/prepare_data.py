import json
import re
from pathlib import Path
from urllib.parse import urlparse, parse_qs

BASE = Path(r"C:\Users\Plubs\Documents\MDCU\medumore-challenge-mentor")
RAW_MATCHES = BASE / "data" / "matches_raw.json"
RAW_SUMMARY = BASE / "data" / "topic_summary_raw.json"
OUT_MATCHES = BASE / "data" / "matches.json"
OUT_SUMMARY = BASE / "data" / "topic_summary.json"


def extract_yt_id(url: str) -> str | None:
    if not url:
        return None
    u = url.strip()
    if "youtu.be/" in u:
        path = urlparse(u).path.strip("/")
        return path.split("/")[0] if path else None
    if "youtube.com" in u:
        qs = parse_qs(urlparse(u).query)
        if "v" in qs and qs["v"]:
            return qs["v"][0]
        m = re.search(r"/(?:embed|shorts|live)/([A-Za-z0-9_-]{6,})", u)
        if m:
            return m.group(1)
    return None


def extract_drive_id(url: str) -> str | None:
    if not url or "drive.google.com" not in url:
        return None
    m = re.search(r"/d/([A-Za-z0-9_-]{10,})", url)
    if m:
        return m.group(1)
    qs = parse_qs(urlparse(url).query)
    if "id" in qs and qs["id"]:
        return qs["id"][0]
    return None


def extract_medumore_slug(url: str) -> str | None:
    if not url or "medumore.org" not in url:
        return None
    path = urlparse(url.strip()).path.strip("/")
    parts = path.split("/")
    if len(parts) >= 2 and parts[0] == "course":
        return parts[1]
    return path.replace("/", "_") if path else None


def main():
    raw = json.loads(RAW_MATCHES.read_text(encoding="utf-8-sig"))
    headers = raw[0]
    rows = []
    for idx, r in enumerate(raw[1:], start=2):
        r = r + [""] * (9 - len(r))
        med_url = r[6].strip()
        vid_url = r[7].strip()
        yt_id = extract_yt_id(vid_url)
        drv_id = extract_drive_id(vid_url)
        med_slug = extract_medumore_slug(med_url)
        rows.append({
            "row": idx,
            "game": r[0].strip(),
            "topic": r[1].strip(),
            "match_level": r[2].strip(),
            "source_sheet": r[3].strip(),
            "title": r[4].strip(),
            "speaker": r[5].strip(),
            "medumore_url": med_url,
            "medumore_slug": med_slug,
            "video_url": vid_url,
            "youtube_id": yt_id,
            "drive_id": drv_id,
            "note": r[8].strip(),
        })

    OUT_MATCHES.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")

    raw_sum = json.loads(RAW_SUMMARY.read_text(encoding="utf-8-sig"))
    OUT_SUMMARY.write_text(json.dumps(raw_sum, ensure_ascii=False, indent=2), encoding="utf-8")

    med_slugs = sorted({x["medumore_slug"] for x in rows if x["medumore_slug"]})
    yt_ids = sorted({x["youtube_id"] for x in rows if x["youtube_id"]})
    drv_ids = sorted({x["drive_id"] for x in rows if x["drive_id"]})
    med_only = sorted({x["medumore_slug"] for x in rows if x["medumore_slug"] and not x["youtube_id"] and not x["drive_id"]})
    nolink = [x for x in rows if not x["medumore_url"] and not x["video_url"]]

    print(f"Rows: {len(rows)}")
    print(f"Unique medumore_slug: {len(med_slugs)} (medumore_only={len(med_only)})")
    print(f"Unique youtube_id: {len(yt_ids)}")
    print(f"Unique drive_id: {len(drv_ids)}")
    print(f"No-link rows: {len(nolink)}")


if __name__ == "__main__":
    main()
