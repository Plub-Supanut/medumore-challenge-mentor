# Release vX.Y.Z — YYYY-MM-DD

> Template for human-written release notes. Copy this file to
> `docs/releases/vX.Y.Z.md`, replace every placeholder, and use it with
> `gh release create --notes-file docs/releases/vX.Y.Z.md`.
> Follow the release checklist in
> [Plub-Supanut/plub-standard](https://github.com/Plub-Supanut/plub-standard/blob/main/GITHUB_STANDARD.md).

## Summary

<!-- 2–4 ประโยค: release นี้คืออะไร ใครได้ประโยชน์ และทำไมต้องอัปเดต -->

## What changed

### Added

<!-- feature ใหม่ที่ผู้ใช้เห็นได้ -->

### Changed

<!-- การเปลี่ยนแปลงพฤติกรรม, UI, ข้อมูล หรือ build -->

### Fixed

<!-- บั๊กที่แก้ พร้อมอ้างอิง issue ถ้ามี -->

## Who it affects

<!-- นักศึกษาแพทย์ / พี่เลี้ยงติว / ผู้ดูแล repo / ผู้ใช้ offline HTML -->

## How to use

### Live GitHub Pages

<https://plub-supanut.github.io/medumore-challenge-mentor/>

### Offline HTML

1. ดาวน์โหลด `MedUMORE-Mentor-Guide.html` จากหน้า Release
2. เปิดไฟล์ในเบราว์เซอร์ — ไม่ต้องติดตั้งหรือเชื่อมต่ออินเทอร์เน็ต

### A4 PDF

1. ดาวน์โหลด `MedUMORE-Mentor-Summary-A4.pdf` จากหน้า Release
2. หรือเปิดหน้าเว็บแล้วกด **พิมพ์ / PDF** (ตั้งค่า A4, margins 12 mm, เปิด background graphics)

## Quality checks

- [ ] `python scripts/build_html.py` — deterministic rebuild
- [ ] `git diff --exit-code -- index.html` — committed output not stale
- [ ] `python scripts/check.py` — 19 topics · 186 Sumo cards · 193 Hub items · required files · no secrets
- [ ] `git diff --check` — no whitespace errors
- [ ] CI green on `main`
- [ ] Manual desktop + mobile spot check (if UI changed)

## Attribution & medical disclaimer

Content is summarised from **คณะแพทยศาสตร์ จุฬาลงกรณ์มหาวิทยาลัย (MDCU)** and
**MedUMORE** programmes `หมอขอเล่า`, `ติดจอ ฬ จุฬา`, and `หมอขอแชร์`.
Official Hub: <https://www.medumore.org/category/hub?home_content_ids=31,9,78>

**content reviewed: YYYY-MM-DD**

> สำหรับเตรียมตัวแข่งขันตอบปัญหาทางการแพทย์และการทบทวนความรู้เท่านั้น ไม่ใช่คำแนะนำทางการแพทย์และไม่สามารถแทนดุลยพินิจแพทย์ได้

See [NOTICE.md](../../NOTICE.md) for full attribution, privacy notes, and the license decision.

## Known limitations

<!-- คลิปที่ดาวน์โหลดไม่ได้, เนื้อหาที่ยังรอตรวจ, ข้อจำกัดของ browser/PDF ฯลฯ -->

## Links

- Repository: <https://github.com/Plub-Supanut/medumore-challenge-mentor>
- Changelog: [CHANGELOG.md](../../CHANGELOG.md)
- Repository standard: <https://github.com/Plub-Supanut/plub-standard/blob/main/GITHUB_STANDARD.md>
- Issues: <https://github.com/Plub-Supanut/medumore-challenge-mentor/issues>
