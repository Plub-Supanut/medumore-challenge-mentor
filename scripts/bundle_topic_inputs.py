import json
from pathlib import Path

BASE = Path(r"C:\Users\Plubs\Documents\MDCU\medumore-challenge-mentor")
MANIFEST_PATH = BASE / "transcripts" / "manifest.json"
OUT_DIR = BASE / "data" / "topic_inputs"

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


def extract_focused_text(full_text: str, status: str) -> str:
    if status == "audio_mismatch_in_sheet":
        return "[MISMATCHED AUDIO IN SHEET — excluded to prevent topic pollution. Rely on intended title + MedUMORE outline/clinical knowledge.]"
    if len(full_text) <= 5500:
        return full_text
    idx = full_text.find("## Key Medical Facts")
    if idx != -1:
        head = full_text[:2800].strip()
        facts = full_text[idx:].strip()
        return head + "\n\n[...กลางคลิปย่อ...]\n\n" + facts
    return full_text[:4800].strip() + "\n[...truncated...]"


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    rows = manifest["rows"]

    for i, (game, topic) in enumerate(TOPICS_ORDER, 1):
        t_rows = [r for r in rows if r["game"] == game and r["topic"] == topic]
        # Sort [Hub หลัก] FIRST (in_official_hub=True), then [Sheet นอก Hub], keeping hub_new & upgraded prominent
        t_rows.sort(key=lambda r: (
            0 if r.get("in_official_hub") else 1,
            0 if r.get("origin") == "hub_new" else 1,
            0 if r.get("status") in ("gemini_audio_transcript", "nlm_youtube") else 1,
            str(r.get("row")),
        ))

        hub_cnt = sum(1 for r in t_rows if r.get("in_official_hub"))
        sheet_only_cnt = len(t_rows) - hub_cnt
        parts = [f"=== TOPIC {i:02d}: [{game}] {topic} ({len(t_rows)} entries: {hub_cnt} Hub หลัก, {sheet_only_cnt} Sheet นอก Hub) ===\n"]
        seen_keys = set()
        for r in t_rows:
            k = r.get("clip_key") or f"row_{r['row']}"
            if k in seen_keys:
                continue
            seen_keys.add(k)
            tag = "[Hub หลัก]" if r.get("in_official_hub") else "[Sheet นอก Hub]"
            cat = f" ({r['hub_category']})" if r.get("hub_category") else ""
            parts.append(f"--- {tag}{cat} | {r['row']} | {r['match_level']} | {r['title']} | {r['speaker']} | Status: {r['status']} ---")
            if r["transcript_path"] and Path(r["transcript_path"]).exists():
                txt = Path(r["transcript_path"]).read_text(encoding="utf-8", errors="ignore")
                parts.append(extract_focused_text(txt, r["status"]))
            else:
                parts.append("[No transcript file]")
            parts.append("")
        out_path = OUT_DIR / f"topic_{i:02d}.txt"
        out_path.write_text("\n".join(parts), encoding="utf-8")
        print(f"topic_{i:02d}.txt ({topic}): {len(t_rows)} entries ({hub_cnt} Hub, {sheet_only_cnt} Sheet), {len(''.join(parts))} chars")


if __name__ == "__main__":
    main()
