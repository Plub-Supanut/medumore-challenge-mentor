import json
import re
import subprocess
from pathlib import Path

BASE = Path(r"C:\Users\Plubs\Documents\MDCU\medumore-challenge-mentor")
NLM_DIR = BASE / "transcripts" / "nlm"
NLM_DIR.mkdir(parents=True, exist_ok=True)
FAIL_PATH = BASE / "data" / "hub_download_failures.json"


def run_nlm(args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(["nlm"] + args, capture_output=True, text=True, encoding="utf-8", errors="replace")


def main():
    fails = json.loads(FAIL_PATH.read_text(encoding="utf-8"))
    if not fails:
        print("No failures to recover.")
        return

    p = run_nlm(["notebook", "create", "MedUMORE Hub YT Fallback"])
    out = p.stdout + "\n" + p.stderr
    m = re.search(r"([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})", out, re.I)
    if not m:
        print("Failed to create notebook:", out)
        return
    nb_id = m.group(1)
    print("Created notebook:", nb_id)

    for item in fails:
        key = item["clip_key"]
        title = item["title"]
        url = (item.get("urls") or [""])[0]
        print("Adding source:", key, url)
        sp = run_nlm(["source", "add", nb_id, "--url", url, "--wait"])
        if sp.returncode != 0:
            print("  Add failed:", (sp.stdout + sp.stderr)[:300])
            continue
        q = (
            f"สรุปเนื้อหาทั้งหมดจากวิดีโอเรื่อง '{title}' ({url}) เป็นภาษาไทยอย่างละเอียด "
            f"โดยเก็บตัวเลข สถิติ รายชื่อโรค/ยา อาการ เกณฑ์วินิจฉัย วิธีรับมือ/ป้องกัน และข้อควรระวังทุกข้อที่วิทยากรพูดในคลิป"
        )
        qp = run_nlm(["notebook", "query", nb_id, q])
        ans = (qp.stdout or "").strip()
        if ans:
            txt = f"# {title}\n# Source: [NLM YouTube] {url} | Key: {key}\n\n{ans}\n"
            (NLM_DIR / f"{key}.txt").write_text(txt, encoding="utf-8")
            print(f"  Saved {key}.txt ({len(txt)} chars)")
        else:
            print("  Query empty:", qp.stderr[:250])


if __name__ == "__main__":
    main()
