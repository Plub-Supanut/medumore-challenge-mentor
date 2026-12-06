import concurrent.futures
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

BASE = Path(r"C:\Users\Plubs\Documents\MDCU\medumore-challenge-mentor")
META_DIR = BASE / "transcripts" / "medumore_meta"
OUT_DIR = BASE / "transcripts" / "medumore"
INDEX_PATH = BASE / "data" / "medumore_vdo_index.json"


def strip_html(s: str) -> str:
    if not s:
        return ""
    s = re.sub(r"<br\s*/?>", "\n", s, flags=re.I)
    s = re.sub(r"</p\s*>", "\n", s, flags=re.I)
    s = re.sub(r"<[^>]+>", "", s)
    lines = [ln.strip() for ln in s.splitlines()]
    return "\n".join(ln for ln in lines if ln)


def fetch_vdo(meta_path: Path) -> dict:
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    cid = meta.get("id")
    slug = meta.get("slug") or meta_path.stem
    safe_slug = meta_path.stem
    if not cid:
        return {"slug": slug, "id": None, "status": "no_id"}

    url = f"https://core.medumore.org/api/mdcu/course/vdo/{cid}?include_transcripts=true"
    req = urllib.request.Request(
        url,
        data=b"{}",
        headers={"User-Agent": "Mozilla/5.0", "Content-Type": "application/json"},
        method="POST",
    )
    last_err = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                body = json.loads(resp.read().decode("utf-8"))
            eps = body.get("data") or []
            if not isinstance(eps, list):
                eps = []

            all_text_parts = []
            vdo_links = []
            has_article = False
            has_document = False
            total_dur = 0

            for idx, ep in enumerate(eps, 1):
                if not isinstance(ep, dict):
                    continue
                total_dur += int(ep.get("duration") or 0)
                for k in ("vdo", "link", "link_2", "link_3"):
                    val = (ep.get(k) or "").strip()
                    if val and val not in vdo_links:
                        vdo_links.append(val)
                if ep.get("document") or ep.get("ep_document"):
                    has_document = True
                t_text = (ep.get("transcript_text") or "").strip()
                if not t_text and isinstance(ep.get("sync_data"), str) and ep["sync_data"].strip():
                    try:
                        sd = json.loads(ep["sync_data"])
                        segs = sd.get("transcripts") or []
                        t_text = "\n".join(s.get("text", "").strip() for s in segs if s.get("text", "").strip())
                    except Exception:
                        pass
                art = strip_html(ep.get("article_content") or "")
                if art:
                    has_article = True
                ep_title = (ep.get("title") or "").strip()
                chunk = []
                if len(eps) > 1 and ep_title:
                    chunk.append(f"## EP {idx}: {ep_title}")
                if t_text:
                    chunk.append(t_text)
                if art:
                    chunk.append("[Article Content]\n" + art)
                if chunk:
                    all_text_parts.append("\n".join(chunk))

            combined_text = "\n\n".join(all_text_parts).strip()
            if combined_text:
                header = (
                    f"# {meta.get('title', '')}\n"
                    f"# Speaker: {meta.get('speaker_name', '')} | Dept: {meta.get('department_name', '')} | Course ID: {cid}\n"
                    f"# URL: {meta.get('url', '')}\n\n"
                )
                (OUT_DIR / f"{safe_slug}.txt").write_text(header + combined_text, encoding="utf-8")
                (OUT_DIR / f"{safe_slug}.json").write_text(
                    json.dumps({"meta": meta, "episodes": eps}, ensure_ascii=False, indent=2),
                    encoding="utf-8",
                )

            return {
                "slug": slug,
                "safe_slug": safe_slug,
                "id": cid,
                "title": meta.get("title"),
                "ep_count": len(eps),
                "duration_sec": total_dur,
                "has_transcript": bool(combined_text),
                "transcript_chars": len(combined_text),
                "has_article": has_article,
                "has_document": has_document,
                "vdo_links": vdo_links,
                "status": "ok",
            }
        except Exception as e:
            last_err = str(e)
            time.sleep(1.5 * (attempt + 1))

    return {"slug": slug, "safe_slug": safe_slug, "id": cid, "status": "error", "error": last_err}


def main():
    files = sorted(META_DIR.glob("*.json"))
    print(f"Querying MedUMORE VDO API for {len(files)} courses...")
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        for res in ex.map(fetch_vdo, files):
            results.append(res)

    INDEX_PATH.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")

    with_tr = [r for r in results if r.get("has_transcript")]
    no_tr = [r for r in results if not r.get("has_transcript")]
    yt_only = [r for r in no_tr if any("youtu" in u for u in r.get("vdo_links", []))]
    vimeo_only = [r for r in no_tr if not any("youtu" in u for u in r.get("vdo_links", [])) and any("vimeo" in u for u in r.get("vdo_links", []))]
    other = [r for r in no_tr if r not in yt_only and r not in vimeo_only]

    print(f"Total queried: {len(results)}")
    print(f"With official transcript/article: {len(with_tr)}")
    print(f"Without transcript: {len(no_tr)} (YouTube={len(yt_only)}, Vimeo-only={len(vimeo_only)}, Other/Err={len(other)})")


if __name__ == "__main__":
    main()
