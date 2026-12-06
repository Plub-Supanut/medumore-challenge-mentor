# Pull Request

## Summary

<!-- อธิบายสั้น ๆ ว่า PR นี้เปลี่ยนอะไร และเพราะอะไร -->

## Type of change

- [ ] Bug fix (`fix:`)
- [ ] New feature (`feat:`)
- [ ] Documentation / release notes (`docs:`)
- [ ] CI / tooling (`ci:` / `chore:`)
- [ ] Medical content correction

## Checklist

- [ ] `python scripts/build_html.py` รันผ่าน และ `index.html` ถูก rebuild แล้ว
- [ ] `python scripts/check.py` ผ่าน (19 topics · 186 Sumo cards · 193 Hub items)
- [ ] `git diff --check` ผ่าน (ไม่มี trailing whitespace / conflict marker)
- [ ] อัปเดต `CHANGELOG.md` แล้ว (ถ้าการเปลี่ยนแปลงกระทบผู้ใช้)
- [ ] อัปเดต/เพิ่ม `docs/releases/vX.Y.Z.md` แล้ว (ถ้าเป็น release)
- [ ] แนบ screenshot ก่อน/หลัง หากมีการเปลี่ยน UI
- [ ] ไม่มี secret, API key, token หรือ `.env` ใน diff
- [ ] ไม่มีชื่อผู้ป่วย, HN, เลขบัตรประชาชน, อีเมลส่วนตัว หรือ patient data
- [ ] การแก้เนื้อหาทางการแพทย์มีแหล่งอ้างอิง (MedUMORE clip + timestamp หรือแนวทางเวชปฏิบัติ)
- [ ] ไม่แก้ไข `data/dossiers/*.json`, `transcripts/**`, หรือ PDF โดยไม่มีเหตุผลด้านเนื้อหา

## Related issues

<!-- เช่น Closes #12 -->

## Notes for reviewers

<!-- จุดที่ควรตรวจเป็นพิเศษ, ข้อจำกัด, หรือสิ่งที่ยังไม่ได้ทำ -->
