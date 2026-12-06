# NOTICE — Attribution, Scope & Medical Disclaimer

**Project:** MedUMORE Challenge Mentor Study Kit
**Repository:** <https://github.com/Plub-Supanut/medumore-challenge-mentor>
**Maintainer:** Plub-Supanut
**Content reviewed:** 2026-12-06

---

## 1. Attribution

### Source institution and programme

เนื้อหาต้นทางมาจาก **คณะแพทยศาสตร์ จุฬาลงกรณ์มหาวิทยาลัย (MDCU)** และโครงการ **MedUMORE** ซึ่งเป็นแหล่งความรู้ทางการแพทย์สำหรับสาธารณชนและนักศึกษาแพทย์

Official Hub ที่ใช้เป็นแหล่งอ้างอิงหลัก:

**<https://www.medumore.org/category/hub?home_content_ids=31,9,78>**

รายการใน Official Hub ที่ตรวจสอบสำหรับโปรเจกต์นี้ (193 รายการ):

| หมวด | จำนวน |
| --- | ---: |
| หมอขอเล่า | 98 |
| ติดจอ ฬ จุฬา | 75 |
| หมอขอแชร์ | 20 |
| **รวม** | **193** |

### Third-party content

- บทบรรยาย วิดีโอ บทความ และสื่อการสอนอื่น ๆ ที่อ้างอิงในโปรเจกต์นี้เป็นลิขสิทธิ์ของ **MDCU** และ/หรือ **วิทยากรเจ้าของเนื้อหาแต่ละท่าน** ตามที่ระบุไว้ในต้นทาง
- โปรเจกต์นี้เป็นงานสรุปและจัดระเบียบเพื่อการทบทวนความรู้ (educational reference project) ไม่ได้อ้างความเป็นเจ้าของหรือตัวแทนของ MDCU, MedUMORE, หรือวิทยากรท่านใด
- ชื่อรายการ โลโก้ และเครื่องหมายการค้าที่ปรากฏเป็นทรัพย์สินของเจ้าของแต่ละราย ใช้เพื่อการอ้างอิงเท่านั้น
- ข้อมูลบางส่วนมาจาก Google Sheet ของทีมงาน (166 แถว), แหล่งวิดีโอสาธารณะ (YouTube / Google Drive / Vimeo) และ metadata จากหน้าเว็บ MedUMORE โดยประมวลผลต่อเป็น manifest และ dossier ภายในโปรเจกต์

### Tools and dependencies

- หน้าเว็บเป็น single-file HTML ที่สร้างด้วย Python standard library (`scripts/build_html.py`) และใช้ฟอนต์ **IBM Plex Sans Thai** / **Sarabun** ผ่าน Google Fonts เมื่อออนไลน์ (ระบบจะ fallback เป็นฟอนต์ระบบเมื่อออฟไลน์)
- ไม่มี analytics, tracker, หรือการเรียก API ภายนอกระหว่างใช้งานหน้าเว็บ

---

## 2. Educational disclaimer

> **ข้อจำกัดความรับผิดชอบ:** เนื้อหาในโปรเจกต์นี้จัดทำ **สำหรับเตรียมตัวแข่งขันตอบปัญหาทางการแพทย์และการทบทวนความรู้เท่านั้น ไม่ใช่คำแนะนำทางการแพทย์และไม่สามารถแทนดุลยพินิจแพทย์ได้**

Additional notes:

- เนื้อหาอาจไม่ครบถ้วน เป็นเพียงสรุปเพื่อการจำ และอาจล้าสมัยเมื่อแนวทางเวชปฏิบัติมีการปรับปรุง
- ผู้ใช้งานต้องตรวจสอบกับ **แหล่งต้นทาง MedUMORE**, ตำรา, แนวทางเวชปฏิบัติล่าสุด และอาจารย์ผู้สอนก่อนนำไปใช้
- การตัดสินใจทางคลินิกทุกกรณีต้องอยู่ภายใต้ดุลยพินิจของแพทย์ผู้รับผิดชอบและบริบทของผู้ป่วยแต่ละราย
- โปรเจกต์นี้ไม่ใช่สื่อทางการของ MDCU หรือ MedUMORE และไม่ได้รับการรับรองจากสถาบันดังกล่าว

---

## 3. Privacy and patient data

- ไม่มีชื่อผู้ป่วย, HN, เลขบัตรประชาชน, วันเกิด, รูปผู้ป่วย, หรือข้อมูลที่ระบุตัวตนได้ในไฟล์ที่ commit
- ไม่มี API key, token, รหัสผ่าน, `.env` หรือ secret ใด ๆ ใน repository
- Transcript ทั้งหมดเป็นข้อความจากสื่อสาธารณะหรือ metadata ของคลิป ไม่ใช่บันทึกทางการแพทย์
- หากพบข้อมูลที่ละเอียดอ่อนหรือไม่เหมาะสม กรุณาแจ้งผ่าน GitHub Issues โดยไม่แนบข้อมูลผู้ป่วย

---

## 4. Reuse and license decision

This is an **educational reference project**, not an open-source content release.

- **Code** (build scripts, CI configuration, HTML/CSS/JS scaffolding): © 2026 Plub-Supanut. No reuse license is granted unless stated otherwise in a future `LICENSE` file.
- **Medical/educational content, lecture summaries, transcripts, and third-party media references**: belong to **MDCU / respective speakers** and are included for study, attribution, and review. They are **not** relicensed by this project.
- You may read, study, and share links to the public repository and GitHub Pages site. Do **not** redistribute third-party lecture content commercially or in a way that removes attribution.
- For permission to reuse MDCU/MedUMORE content, contact the original rights holders.

**Copyright notice:** © 2026 Plub-Supanut (educational reference project; third-party lecture content belongs to MDCU / respective speakers).

---

## 5. Contact

- Bug reports and UI/PDF issues: [GitHub Issues — bug report](https://github.com/Plub-Supanut/medumore-challenge-mentor/issues/new?template=bug_report.yml)
- Medical content corrections: [GitHub Issues — content correction](https://github.com/Plub-Supanut/medumore-challenge-mentor/issues/new?template=content_correction.yml)
- Repository standard: <https://github.com/Plub-Supanut/plub-standard/blob/main/GITHUB_STANDARD.md>
