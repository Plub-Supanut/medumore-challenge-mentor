# MedUMORE หมอขอชาเลนจ์ — Mentor Study Kit

โพยติวพี่เลี้ยง (Mentor Study Kit) สำหรับ MDCU MedUMORE Challenge — ใช้ติวน้องแบบเร็ว และตรวจสอบแหล่งที่มาของทุกข้อได้

- **Game 2 — วิ่งวิบาก Puzzle:** 12 หัวข้อ
- **Game 4 — ซูโม่คุณสมบัติ:** 7 หัวข้อ
- **รวม 19 หัวข้อ** และ **การ์ดซูโม่ 186 การ์ด**

> สื่อติวภายใน (internal study aid) ไม่ใช่สื่อทางการของ MedUMORE — โปรดตรวจสอบเนื้อหาทางคลินิกก่อนใช้งานจริง

## Official Hub Cross-Check

อ้างอิง Official Hub: <https://www.medumore.org/category/hub?home_content_ids=31,9,78>

| รายการ | จำนวน |
|---|---|
| Official Hub items (ทั้งหมด) | **193** |
| — `หมอขอเล่า` | 98 |
| — `ติดจอ ฬ จุฬา` | 75 |
| — `หมอขอแชร์` | 20 |
| Hub clips ที่ match/upgrade ของเดิม | **64** (จาก 67/166 Google Sheet rows) |
| Hub clips ใหม่ในกรอบ 19 หัวข้อ | **95** (170 topic assignments) |
| Hub clips ที่ audit แล้วอยู่นอก 19 หัวข้อ | **34** |
| Manifest entries ทั้งหมด | **336** |

**แหล่งที่มาใน `transcripts/manifest.json` (336 รายการ):**

| Status | จำนวน |
|---|---|
| `gemini_audio_transcript` | 292 |
| `web_plus_outline` | 34 |
| `audio_mismatch_in_sheet` | 7 |
| `nlm_youtube` | 3 |

## Key Files & Directory Map

| Path | คำอธิบาย |
|---|---|
| `index.html` | Study kit แบบ single-file HTML (ค้นหา / กรอง / พิมพ์ได้) — เปิดในเบราว์เซอร์ได้เลย |
| `MedUMORE_Challenge_Mentor_Summary.pdf` | สรุปฉบับพิมพ์ (printable summary) |
| `data/dossiers/` | Dossier 4 ไฟล์ — `g2_part1.json`, `g2_part2.json`, `g4_part1.json`, `g4_part2.json` (19 topics + 186 sumo cards) |
| `data/topic_inputs/` | ข้อความรวมต่อหัวข้อ `topic_01.txt` … `topic_19.txt` (bundle สำหรับ synthesize) |
| `transcripts/manifest.json` | Manifest 336 entries + `hub_audit` — แหล่งที่มา/สถานะของทุกคลิป |
| `transcripts/gemini/`, `web/`, `nlm/`, `youtube/`, `medumore_meta/` | Raw transcripts และ metadata แยกตามแหล่ง |
| `scripts/` | Pipeline: fetch → transcribe → manifest → bundle → build → verify |

## Rebuild

```bash
python scripts/build_manifest_v2.py    # rebuild transcripts/manifest.json
python scripts/bundle_topic_inputs.py  # rebuild data/topic_inputs/topic_01..19.txt
python scripts/build_html.py           # regenerate index.html จาก dossiers + manifest
python scripts/verify_outputs.py       # ตรวจสอบ output และ counts
python scripts/progress_server.py      # local progress server
```

## Repository Hygiene

Repo นี้ไม่เก็บไฟล์สื่อหรือไฟล์ชั่วคราว — ดู `.gitignore` (`tmp/`, `__pycache__/`, `*.pyc`, `*.mp3`, `*.mp4`, `.env`, `.env.*`, `.DS_Store`, `Thumbs.db`)
