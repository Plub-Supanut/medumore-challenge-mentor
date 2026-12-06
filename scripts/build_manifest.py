import json
import re
from pathlib import Path
from urllib.parse import urlparse, parse_qs

BASE = Path(r"C:\Users\Plubs\Documents\MDCU\medumore-challenge-mentor")
MATCHES_PATH = BASE / "data" / "matches.json"
VDO_INDEX_PATH = BASE / "data" / "medumore_vdo_index.json"
GEMINI_DIR = BASE / "transcripts" / "gemini"
NLM_DIR = BASE / "transcripts" / "nlm"
WEB_DIR = BASE / "transcripts" / "web"
META_DIR = BASE / "transcripts" / "medumore_meta"
OUT_MANIFEST = BASE / "transcripts" / "manifest.json"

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


def main():
    rows = json.loads(MATCHES_PATH.read_text(encoding="utf-8"))
    vdo_idx = json.loads(VDO_INDEX_PATH.read_text(encoding="utf-8"))
    slug_to_vdo = {x["slug"]: x for x in vdo_idx if x.get("slug")}

    manifest_rows = []
    counts = {}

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

        sources_collected = []
        transcript_path = None
        char_count = 0
        status = "outline_or_gap_only"

        # Check medumore_meta
        if slug:
            safe_slug = re.sub(r'[<>:"/\\|?*]', "_", slug)
            mpath = META_DIR / f"{safe_slug}.json"
            if mpath.exists():
                sources_collected.append("medumore_meta")

        # Check gemini transcript
        gpath = GEMINI_DIR / f"{clip_key}.txt" if clip_key else None
        npath = NLM_DIR / f"{clip_key}.txt" if clip_key else None
        wpath_row = WEB_DIR / f"row_{r['row']}.txt"
        wpath_key = WEB_DIR / f"{clip_key}.txt" if clip_key else None
        wpath_vimeo18 = WEB_DIR / "vimeo_morkhorloa18_39.txt" if clip_key in ("vimeo_morkhorloa18", "vimeo_morkhorloa39") else None

        if gpath and gpath.exists():
            txt = gpath.read_text(encoding="utf-8", errors="ignore")
            char_count = len(txt)
            transcript_path = str(gpath)
            if clip_key in MISMATCHED_KEYS or "MISMATCH" in txt[:600].upper() or "ไม่ตรงกับหัวข้อ" in txt[:600]:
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
        elif wpath_row.exists():
            txt = wpath_row.read_text(encoding="utf-8", errors="ignore")
            char_count = len(txt)
            transcript_path = str(wpath_row)
            sources_collected.append("web_research")
            status = "web_plus_outline"

        counts[status] = counts.get(status, 0) + 1
        manifest_rows.append({
            "row": r["row"],
            "game": r["game"],
            "topic": r["topic"],
            "match_level": r["match_level"],
            "title": r["title"],
            "speaker": r["speaker"],
            "clip_key": clip_key,
            "sources_collected": sources_collected,
            "transcript_path": transcript_path,
            "char_count": char_count,
            "status": status,
        })

    payload = {
        "total_rows": len(manifest_rows),
        "status_counts": counts,
        "rows": manifest_rows,
    }
    OUT_MANIFEST.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Manifest built: {len(manifest_rows)} rows -> {counts}")


if __name__ == "__main__":
    main()
