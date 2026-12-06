import json
import re
import shutil
from pathlib import Path
from urllib.parse import urlparse, parse_qs

BASE = Path(r"C:\Users\Plubs\Documents\MDCU\medumore-challenge-mentor")
MATCHES_PATH = BASE / "data" / "matches.json"
VDO_INDEX_PATH = BASE / "data" / "medumore_vdo_index.json"
QUEUE_PATH = BASE / "data" / "audio_queue.json"
GEMINI_DIR = BASE / "transcripts" / "gemini"
MED_DIR = BASE / "transcripts" / "medumore"
TMP_AUDIO = BASE / "tmp" / "audio"


def get_yt_id(u: str) -> str | None:
    if not u:
        return None
    if "youtu.be/" in u:
        return urlparse(u).path.strip("/").split("/")[0] or None
    if "youtube.com" in u:
        qs = parse_qs(urlparse(u).query)
        if "v" in qs and qs["v"]:
            return qs["v"][0]
        m = re.search(r"/(?:embed|shorts|live)/([A-Za-z0-9_-]{6,})", u)
        if m:
            return m.group(1)
    return None


def main():
    GEMINI_DIR.mkdir(parents=True, exist_ok=True)
    TMP_AUDIO.mkdir(parents=True, exist_ok=True)

    # Remove inaccurate official MedUMORE transcripts per user instruction
    removed = 0
    if MED_DIR.exists():
        for p in MED_DIR.glob("*"):
            if p.is_file():
                p.unlink()
                removed += 1
    print(f"Cleared {removed} inaccurate official MedUMORE files from transcripts/medumore/")

    # Preserve already-verified Gemini Flash test transcript
    old_sample = BASE / "transcripts" / "drive" / "1RlBDyyYvYADMN5KmUVBgyi8hlL6KDOBW.txt"
    new_sample = GEMINI_DIR / "drive_1RlBDyyYvYADMN5KmUVBgyi8hlL6KDOBW.txt"
    if old_sample.exists() and not new_sample.exists():
        shutil.copy2(old_sample, new_sample)
        print("Copied verified sample transcript to transcripts/gemini/drive_1RlBDyyYvYADMN5KmUVBgyi8hlL6KDOBW.txt")

    rows = json.loads(MATCHES_PATH.read_text(encoding="utf-8"))
    vdo_idx = json.loads(VDO_INDEX_PATH.read_text(encoding="utf-8"))
    slug_to_vdo = {x["slug"]: x for x in vdo_idx if x.get("slug")}

    queue = {}
    unlinked = []

    for r in rows:
        did = r.get("drive_id")
        yid = r.get("youtube_id")
        slug = r.get("medumore_slug")

        if did:
            key = f"drive_{did}"
            item = queue.setdefault(key, {
                "clip_key": key,
                "source_type": "drive",
                "drive_id": did,
                "urls": [r["video_url"]],
                "title": r["title"],
                "speaker": r["speaker"],
                "topics": [],
                "games": [],
                "match_levels": [],
                "rows": [],
            })
        elif yid:
            key = f"yt_{yid}"
            item = queue.setdefault(key, {
                "clip_key": key,
                "source_type": "youtube",
                "youtube_id": yid,
                "urls": [f"https://www.youtube.com/watch?v={yid}"],
                "title": r["title"],
                "speaker": r["speaker"],
                "topics": [],
                "games": [],
                "match_levels": [],
                "rows": [],
            })
        elif slug and slug in slug_to_vdo:
            vinfo = slug_to_vdo[slug]
            links = vinfo.get("vdo_links") or []
            yt_found = None
            for u in links:
                yt_found = get_yt_id(u)
                if yt_found:
                    break
            if yt_found:
                key = f"yt_{yt_found}"
                item = queue.setdefault(key, {
                    "clip_key": key,
                    "source_type": "youtube",
                    "youtube_id": yt_found,
                    "urls": [f"https://www.youtube.com/watch?v={yt_found}"],
                    "title": r["title"],
                    "speaker": r["speaker"],
                    "topics": [],
                    "games": [],
                    "match_levels": [],
                    "rows": [],
                })
            elif any("vimeo" in u for u in links):
                safe_slug = vinfo.get("safe_slug") or re.sub(r'[<>:"/\\|?*]', "_", slug)
                key = f"vimeo_{safe_slug}"
                vimeo_urls = [u for u in links if "vimeo" in u]
                item = queue.setdefault(key, {
                    "clip_key": key,
                    "source_type": "vimeo",
                    "medumore_slug": slug,
                    "urls": vimeo_urls,
                    "title": r["title"],
                    "speaker": r["speaker"],
                    "topics": [],
                    "games": [],
                    "match_levels": [],
                    "rows": [],
                })
            else:
                unlinked.append({"row": r["row"], "reason": "medumore_no_video_link", "title": r["title"], "speaker": r["speaker"], "topic": r["topic"], "url": r["medumore_url"]})
                continue
        else:
            unlinked.append({"row": r["row"], "reason": "no_link_or_empty_meta", "title": r["title"], "speaker": r["speaker"], "topic": r["topic"], "url": r["medumore_url"]})
            continue

        if r["topic"] not in item["topics"]:
            item["topics"].append(r["topic"])
        if r["game"] not in item["games"]:
            item["games"].append(r["game"])
        if r["match_level"] not in item["match_levels"]:
            item["match_levels"].append(r["match_level"])
        item["rows"].append(r["row"])

    q_list = list(queue.values())
    QUEUE_PATH.write_text(json.dumps(q_list, ensure_ascii=False, indent=2), encoding="utf-8")
    (BASE / "data" / "unlinked_rows.json").write_text(json.dumps(unlinked, ensure_ascii=False, indent=2), encoding="utf-8")

    by_type = {}
    for x in q_list:
        by_type[x["source_type"]] = by_type.get(x["source_type"], 0) + 1
    print(f"Master audio queue: {len(q_list)} unique clips -> {by_type}")
    print(f"Unlinked / empty-meta rows: {len(unlinked)}")


if __name__ == "__main__":
    main()
