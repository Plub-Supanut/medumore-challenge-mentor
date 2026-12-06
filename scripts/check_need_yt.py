import json, re
from pathlib import Path
from urllib.parse import urlparse, parse_qs

base = Path(r"C:\Users\Plubs\Documents\MDCU\medumore-challenge-mentor")
idx = json.loads((base / "data" / "medumore_vdo_index.json").read_text(encoding="utf-8"))
yt_dir = base / "transcripts" / "youtube"
existing_yt = {p.stem for p in yt_dir.glob("*.txt")}


def get_yt(u):
    if "youtu.be/" in u:
        return urlparse(u).path.strip("/").split("/")[0]
    if "youtube.com" in u:
        qs = parse_qs(urlparse(u).query)
        if "v" in qs:
            return qs["v"][0]
        m = re.search(r"/(?:embed|shorts|live)/([A-Za-z0-9_-]{6,})", u)
        if m:
            return m.group(1)
    return None


need_yt = []
for r in idx:
    if r.get("has_transcript"):
        continue
    for u in r.get("vdo_links", []):
        yid = get_yt(u)
        if yid and yid not in existing_yt:
            need_yt.append({"slug": r["safe_slug"], "title": r["title"], "yid": yid, "url": u})
            break

print("MedUMORE courses without transcript needing YouTube:", len(need_yt))
(base / "data" / "medumore_need_yt.json").write_text(json.dumps(need_yt, ensure_ascii=False, indent=2), encoding="utf-8")
