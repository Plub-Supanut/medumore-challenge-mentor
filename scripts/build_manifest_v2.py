import json
import re
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse, parse_qs

BASE = Path(r"C:\Users\Plubs\Documents\MDCU\medumore-challenge-mentor")
MATCHES_PATH = BASE / "data" / "matches.json"
VDO_INDEX_PATH = BASE / "data" / "medumore_vdo_index.json"
HUB_CATALOG_PATH = BASE / "data" / "hub_catalog.json"
GEMINI_DIR = BASE / "transcripts" / "gemini"
NLM_DIR = BASE / "transcripts" / "nlm"
WEB_DIR = BASE / "transcripts" / "web"
META_DIR = BASE / "transcripts" / "medumore_meta"
OUT_MANIFEST = BASE / "transcripts" / "manifest.json"

TOPICS_ORDER = [
    ("Game 2 – Puzzle", "โนโรไวรัส"),
    ("Game 2 – Puzzle", "EF 9 ด้าน"),
    ("Game 2 – Puzzle", "โรคผิวหนัง"),
    ("Game 2 – Puzzle", "โรค SLE"),
    ("Game 2 – Puzzle", "กระตุ้นไมเกรน"),
    ("Game 2 – Puzzle", "อันดับมะเร็ง"),
    ("Game 2 – Puzzle", "RICE"),
    ("Game 2 – Puzzle", "เบอร์สายด่วน"),
    ("Game 2 – Puzzle", "แพ้ยา"),
    ("Game 2 – Puzzle", "โรคทางเดินอาหาร"),
    ("Game 2 – Puzzle", "สัตว์พาหะ"),
    ("Game 2 – Puzzle", "ขาดสารอาหาร"),
    ("Game 4 – Sumo", "ฮอร์โมน"),
    ("Game 4 – Sumo", "โรคทางจิตใจ"),
    ("Game 4 – Sumo", "อวัยวะภายใน"),
    ("Game 4 – Sumo", "โรคติดเชื้อ"),
    ("Game 4 – Sumo", "สารอาหารสำคัญ 2 ข้อ"),
    ("Game 4 – Sumo", "ภาวะเสี่ยงที่เกี่ยวกับระบบหายใจ"),
    ("Game 4 – Sumo", "โรคไม่ติดต่อเรื้อรัง"),
]
TOPIC_TO_GAME = {topic: game for game, topic in TOPICS_ORDER}

MISMATCHED_KEYS = {
    "drive_130rybQSLmWsVVVOdjgruAg_z0oxLPpCq",
    "drive_184meRmQUBwRWpobqccgjRVAXHs8BlRkU",
    "drive_1doi1R4ORWLRfAsqVoL8a32p3vuLknBjZ",
    "drive_1oaqKfusYVh9rFMwhsbw4mrOnL1tOO_SE",
    "drive_1Pj4QO80TriS9UDLezW3-KH96IEFdKf60",
    "drive_1sQEc5XOXJNab87iOlwkd_txEtECGOucx",
    "yt_fERR422e8HM",
    "yt_mnWxxr7wjYg",
}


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


def resolve_transcript(clip_key: str | None, row_id, slug: str | None, is_upgraded: bool = False):
    sources_collected = []
    transcript_path = None
    char_count = 0
    status = "outline_or_gap_only"

    if slug:
        safe_slug = re.sub(r'[<>:"/\\|?*]', "_", slug)
        mpath = META_DIR / f"{safe_slug}.json"
        if mpath.exists():
            sources_collected.append("medumore_meta")

    gpath = GEMINI_DIR / f"{clip_key}.txt" if clip_key else None
    npath = NLM_DIR / f"{clip_key}.txt" if clip_key else None
    wpath_key = WEB_DIR / f"{clip_key}.txt" if clip_key else None
    wpath_row = WEB_DIR / f"row_{row_id}.txt" if isinstance(row_id, int) else None
    wpath_vimeo18 = WEB_DIR / "vimeo_morkhorloa18_39.txt" if clip_key in ("vimeo_morkhorloa18", "vimeo_morkhorloa39") else None

    if gpath and gpath.exists():
        txt = gpath.read_text(encoding="utf-8", errors="ignore")
        char_count = len(txt)
        transcript_path = str(gpath)
        if (not is_upgraded) and (clip_key in MISMATCHED_KEYS or "MISMATCH" in txt[:600].upper() or "ไม่ตรงกับหัวข้อ" in txt[:600]):
            sources_collected.append("gemini_audio_mismatched")
            status = "audio_mismatch_in_sheet"
        else:
            sources_collected.append("gemini_audio_transcript")
            status = "gemini_audio_transcript"
    elif npath and npath.exists():
        txt = npath.read_text(encoding="utf-8", errors="ignore")
        char_count = len(txt)
        transcript_path = str(npath)
        sources_collected.append("nlm_youtube")
        status = "nlm_youtube"
    elif wpath_key and wpath_key.exists():
        txt = wpath_key.read_text(encoding="utf-8", errors="ignore")
        char_count = len(txt)
        transcript_path = str(wpath_key)
        sources_collected.append("web_research")
        status = "web_plus_outline"
    elif wpath_vimeo18 and wpath_vimeo18.exists():
        txt = wpath_vimeo18.read_text(encoding="utf-8", errors="ignore")
        char_count = len(txt)
        transcript_path = str(wpath_vimeo18)
        sources_collected.append("web_research")
        status = "web_plus_outline"
    elif wpath_row and wpath_row.exists():
        txt = wpath_row.read_text(encoding="utf-8", errors="ignore")
        char_count = len(txt)
        transcript_path = str(wpath_row)
        sources_collected.append("web_research")
        status = "web_plus_outline"

    return sources_collected, transcript_path, char_count, status


def main():
    rows = json.loads(MATCHES_PATH.read_text(encoding="utf-8"))
    vdo_idx = json.loads(VDO_INDEX_PATH.read_text(encoding="utf-8"))
    hub_catalog = json.loads(HUB_CATALOG_PATH.read_text(encoding="utf-8"))
    slug_to_vdo = {x["slug"]: x for x in vdo_idx if x.get("slug")}

    sheet_row_to_hub = {}
    for item in hub_catalog:
        for sr in item.get("sheet_rows") or []:
            sheet_row_to_hub[sr] = item

    manifest_rows = []
    counts = Counter()

    # 1. All 166 sheet rows
    for r in rows:
        did = r.get("drive_id")
        yid = r.get("youtube_id")
        slug = r.get("medumore_slug")
        clip_key = None

        if did:
            clip_key = f"drive_{did}"
        elif yid:
            clip_key = f"yt_{yid}"
        elif slug and slug in slug_to_vdo:
            vinfo = slug_to_vdo[slug]
            links = vinfo.get("vdo_links") or []
            yt_found = None
            for u in links:
                yt_found = get_yt_id(u)
                if yt_found:
                    break
            if yt_found:
                clip_key = f"yt_{yt_found}"
            elif any("vimeo" in u for u in links):
                safe_slug = vinfo.get("safe_slug") or re.sub(r'[<>:"/\\|?*]', "_", slug)
                clip_key = f"vimeo_{safe_slug}"

        hub_item = sheet_row_to_hub.get(r["row"])
        in_hub = hub_item is not None
        hub_cat = hub_item["hub_category"] if hub_item else None
        hub_id = hub_item["id"] if hub_item else None
        is_upgraded = bool(hub_item and hub_item.get("status") == "in_sheet_upgraded")
        effective_key = hub_item["clip_key"] if (is_upgraded and hub_item.get("clip_key")) else clip_key

        sources_collected, transcript_path, char_count, status = resolve_transcript(
            effective_key, r["row"], slug, is_upgraded=is_upgraded
        )

        counts[status] += 1
        manifest_rows.append({
            "row": r["row"],
            "origin": "sheet",
            "in_official_hub": in_hub,
            "hub_category": hub_cat,
            "hub_id": hub_id,
            "hub_upgraded": is_upgraded,
            "game": r["game"],
            "topic": r["topic"],
            "match_level": r["match_level"],
            "title": r["title"],
            "speaker": r["speaker"],
            "clip_key": effective_key,
            "sources_collected": sources_collected,
            "transcript_path": transcript_path,
            "char_count": char_count,
            "status": status,
        })

    # 2. All 95 in_scope_19_topics new Hub items
    for item in hub_catalog:
        if item.get("status") != "in_scope_19_topics":
            continue
        ck = item.get("clip_key")
        slug = item.get("slug")
        sources_collected, transcript_path, char_count, status = resolve_transcript(
            ck, f"hub_{item['id']}", slug, is_upgraded=True
        )
        for topic in item.get("topics") or []:
            game = TOPIC_TO_GAME.get(topic)
            if not game:
                raise ValueError(f"Unknown topic {topic} in hub item {item['id']}")
            counts[status] += 1
            manifest_rows.append({
                "row": f"hub_{item['id']}",
                "origin": "hub_new",
                "in_official_hub": True,
                "hub_category": item.get("hub_category"),
                "hub_id": item["id"],
                "hub_upgraded": False,
                "game": game,
                "topic": topic,
                "match_level": "Hub ทางการ",
                "title": item["title"],
                "speaker": item.get("speaker") or "",
                "clip_key": ck,
                "hub_url": item.get("url"),
                "sources_collected": sources_collected,
                "transcript_path": transcript_path,
                "char_count": char_count,
                "status": status,
            })

    cat_counts = Counter(x["hub_category"] for x in hub_catalog)
    status_counts_hub = Counter(x["status"] for x in hub_catalog)
    outside_34 = [
        {
            "id": x["id"],
            "hub_category": x["hub_category"],
            "title": x["title"],
            "url": x.get("url", ""),
            "exclude_reason": x.get("exclude_reason", ""),
        }
        for x in hub_catalog
        if x.get("status") == "hub_audited_outside_19_topics"
    ]

    sheet_rows = [r for r in manifest_rows if r["origin"] == "sheet"]
    hub_audit = {
        "hub_url": "https://www.medumore.org/category/hub?home_content_ids=31,9,78",
        "total_hub_items": len(hub_catalog),
        "by_category": dict(cat_counts),
        "by_status": dict(status_counts_hub),
        "sheet_total_rows": len(sheet_rows),
        "sheet_in_official_hub_rows": sum(1 for r in sheet_rows if r["in_official_hub"]),
        "sheet_outside_hub_rows": sum(1 for r in sheet_rows if not r["in_official_hub"]),
        "hub_new_topic_assignments": sum(1 for r in manifest_rows if r["origin"] == "hub_new"),
        "audited_outside_19_topics": outside_34,
    }

    payload = {
        "total_rows": len(manifest_rows),
        "status_counts": dict(counts),
        "hub_audit": hub_audit,
        "rows": manifest_rows,
    }
    OUT_MANIFEST.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Manifest v2 built: {len(manifest_rows)} total entries -> {dict(counts)}")
    print(f"Hub audit: {hub_audit['total_hub_items']} Hub items, {hub_audit['sheet_in_official_hub_rows']}/{hub_audit['sheet_total_rows']} sheet rows in Hub, {len(outside_34)} outside 19 topics")


if __name__ == "__main__":
    main()
