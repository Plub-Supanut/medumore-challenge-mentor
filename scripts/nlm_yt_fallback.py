import json
import re
import subprocess
from pathlib import Path

BASE = Path(r"C:\Users\Plubs\Documents\MDCU\medumore-challenge-mentor")
NLM_DIR = BASE / "transcripts" / "nlm"
NLM_DIR.mkdir(parents=True, exist_ok=True)

VIDEOS = [
    ("yt_MSjhuhA_6Nk", "https://www.youtube.com/watch?v=MSjhuhA_6Nk", "มะเร็งลำไส้ใหญ่และการป้องกัน"),
    ("yt_zqZ6WuHh4Y0", "https://www.youtube.com/watch?v=zqZ6WuHh4Y0", "ยุง พาหะในไทยกับการป้องกัน (ศ. ดร. นพ.เผด็จ สิริยะเสถียร)"),
    ("yt_JD3zWRmrqkg", "https://www.youtube.com/watch?v=JD3zWRmrqkg", "เด็กติดเกม (อ. พญ.ปริชวัน จันทร์ศิริ)"),
    ("yt_MTMtx4Nnhyk", "https://www.youtube.com/watch?v=MTMtx4Nnhyk", "การออกกำลังกายฟื้นฟูปอด (อ. พญ.จิรภา แจ่มไพบูลย์)"),
]


def run_nlm(args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(["nlm"] + args, capture_output=True, text=True, encoding="utf-8", errors="replace")


def main():
    p = run_nlm(["notebook", "create", "MedUMORE YT Fallback"])
    out = p.stdout + "\n" + p.stderr
    m = re.search(r"([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})", out, re.I)
    if not m:
        print("Failed to create notebook:", out)
        return
    nb_id = m.group(1)
    print("Created notebook:", nb_id)

    for key, url, title in VIDEOS:
        print("Adding source:", key, url)
        sp = run_nlm(["source", "add", nb_id, "--url", url, "--wait"])
        if sp.returncode != 0:
            print("  Add failed:", (sp.stdout + sp.stderr)[:300])
            continue
        q = f"สรุปเนื้อหาทั้งหมดจากวิดีโอเรื่อง '{title}' ({url}) เป็นภาษาไทยอย่างละเอียด โดยเก็บตัวเลข สถิติ รายชื่อโรค/เชื้อ/พาหะ อาการ เกณฑ์วินิจฉัย วิธีป้องกัน และข้อควรระวังทุกข้อที่วิทยากรพูดในคลิป"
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
