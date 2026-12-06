import html
import json
import re
from pathlib import Path

BASE = Path(r"C:\Users\Plubs\Documents\MDCU\medumore-challenge-mentor")
DOSSIER_DIR = BASE / "data" / "dossiers"
MANIFEST_PATH = BASE / "transcripts" / "manifest.json"
OUT_HTML = BASE / "index.html"


def esc(s: str) -> str:
    return html.escape(str(s or ""), quote=True)


def tag_badge(text: str) -> str:
    t = str(text or "")
    t = t.replace("[Hub หลัก]", '<span class="tag tag-hub">Hub หลัก</span>')
    t = t.replace("[Sheet นอก Hub]", '<span class="tag tag-sheet">Sheet นอก Hub</span>')
    t = t.replace("[เสริม high-yield]", '<span class="tag tag-hy">เสริม HY</span>')
    t = t.replace("[จากคลิป]", '<span class="tag tag-hub">จากคลิป</span>')
    return t


def is_hub_text(text: str) -> bool:
    return "[Hub หลัก]" in str(text or "")


def render_g2_topic(t: dict) -> str:
    tid = esc(t["id"])
    mm = "true" if t.get("must_memorize") else "false"
    mm_badge = '<span class="tag tag-mm">จุดต้องจำ</span>' if t.get("must_memorize") else ""
    secs_html = []
    topic_has_hub = False

    for s in t.get("sections", []):
        stype = s.get("type", "list")
        stitle = esc(s.get("title", ""))
        if stype == "table":
            headers = s.get("headers", [])
            rows = s.get("rows", [])
            ths = "".join(f"<th>{esc(h)}</th>" for h in headers)
            trs = []
            for r in rows:
                row_hub = any(is_hub_text(c) for c in r)
                if row_hub:
                    topic_has_hub = True
                tds = "".join(f"<td>{tag_badge(esc(c))}</td>" for c in r)
                trs.append(f'<tr class="searchable" data-hub="{"true" if row_hub else "false"}">{tds}</tr>')
            secs_html.append(
                f'<div class="subsec"><h3>{stitle}</h3>'
                f'<div class="tbl-wrap"><table><thead><tr>{ths}</tr></thead>'
                f'<tbody>{"".join(trs)}</tbody></table></div></div>'
            )
        elif stype == "traps":
            items = []
            for it in s.get("items", []):
                ih = is_hub_text(it)
                if ih:
                    topic_has_hub = True
                items.append(f'<li class="searchable" data-hub="{"true" if ih else "false"}">{tag_badge(esc(it))}</li>')
            secs_html.append(f'<div class="subsec trap-box"><h3>⚠️ {stitle}</h3><ul>{"".join(items)}</ul></div>')
        else:
            items = []
            for it in s.get("items", []):
                ih = is_hub_text(it)
                if ih:
                    topic_has_hub = True
                items.append(f'<li class="searchable" data-hub="{"true" if ih else "false"}">{tag_badge(esc(it))}</li>')
            secs_html.append(f'<div class="subsec"><h3>{stitle}</h3><ul>{"".join(items)}</ul></div>')

    hub_badge = '<span class="tag tag-hub">มีใน Hub</span>' if topic_has_hub else '<span class="tag tag-sheet">เฉพาะ Sheet</span>'
    return f'''
    <section class="topic-card" id="{tid}" data-game="g2" data-mm="{mm}" data-hub="{"true" if topic_has_hub else "false"}">
      <div class="topic-head">
        <div>
          <span class="game-pill g2-pill">Game 2 • วิ่งวิบาก Puzzle</span>
          {hub_badge}
          {mm_badge}
          <h2>{esc(t["topic"])}</h2>
        </div>
      </div>
      <p class="one-liner">{esc(t.get("one_liner", ""))}</p>
      {"".join(secs_html)}
    </section>'''


def render_g4_topic(t: dict) -> str:
    tid = esc(t["id"])
    mm = "true" if t.get("must_memorize") else "false"
    mm_badge = '<span class="tag tag-mm">จุดต้องจำ</span>' if t.get("must_memorize") else ""
    cards_html = []
    topic_has_hub = False

    for idx, c in enumerate(t.get("cards", []), 1):
        c_mm = "true" if c.get("must_memorize") else "false"
        src_tag = str(c.get("source_tag", ""))
        if "Hub หลัก" in src_tag:
            src_cls, src_lbl, c_hub = "tag-hub", "Hub หลัก", "true"
            topic_has_hub = True
        elif "Sheet นอก Hub" in src_tag:
            src_cls, src_lbl, c_hub = "tag-sheet", "Sheet นอก Hub", "false"
        elif "จากคลิป" in src_tag:
            src_cls, src_lbl, c_hub = "tag-hub", "จากคลิป", "true"
            topic_has_hub = True
        else:
            src_cls, src_lbl, c_hub = "tag-hy", "เสริม HY", "false"

        c_mm_badge = '<span class="tag tag-mm">ต้องจำ</span>' if c.get("must_memorize") else ""
        clues_li = "".join(f"<li>{esc(re.sub(r'^\d+\.\s*', '', str(cl)))}</li>" for cl in c.get("clues", []))
        pearl = esc(c.get("clip_pearl", ""))
        pearl_html = f'<div class="pearl"><b>เกร็ด/กับดัก:</b> {pearl}</div>' if pearl else ""
        cards_html.append(f'''
        <article class="sumo-card searchable" data-mm="{c_mm}" data-hub="{c_hub}" onclick="this.classList.toggle('revealed')">
          <div class="sumo-top">
            <span class="card-num">#{idx}</span>
            <div class="tags"><span class="tag {src_cls}">{src_lbl}</span>{c_mm_badge}</div>
          </div>
          <ol class="clues">{clues_li}</ol>
          <div class="answer-box">
            <div class="answer-label">คำตอบ: <span class="ans-text">{esc(c.get("answer", ""))}</span></div>
            {pearl_html}
          </div>
        </article>''')

    hub_badge = '<span class="tag tag-hub">มีใน Hub</span>' if topic_has_hub else '<span class="tag tag-sheet">เฉพาะ Sheet</span>'
    return f'''
    <section class="topic-card" id="{tid}" data-game="g4" data-mm="{mm}" data-hub="{"true" if topic_has_hub else "false"}">
      <div class="topic-head">
        <div>
          <span class="game-pill g4-pill">Game 4 • ซูโม่คุณสมบัติ (5 คำใบ้)</span>
          {hub_badge}
          {mm_badge}
          <h2>{esc(t["topic"])}</h2>
        </div>
      </div>
      <p class="one-liner">{esc(t.get("one_liner", ""))}</p>
      <div class="sumo-grid">{"".join(cards_html)}</div>
    </section>'''


def render_hub_audit(manifest: dict) -> str:
    sc = manifest.get("status_counts", {})
    total_rows = manifest.get("total_rows", 0)
    ha = manifest.get("hub_audit", {})
    by_cat = ha.get("by_category", {})
    by_st = ha.get("by_status", {})
    outside = ha.get("audited_outside_19_topics", [])

    outside_rows = []
    for i, item in enumerate(outside, 1):
        outside_rows.append(
            f'<tr><td>{i}</td><td>{esc(item.get("hub_category", ""))}</td>'
            f'<td><a href="{esc(item.get("url", ""))}" target="_blank" rel="noopener">{esc(item.get("title", ""))}</a></td>'
            f'<td>{esc(item.get("exclude_reason", ""))}</td></tr>'
        )

    hub_url = esc(ha.get("hub_url", "https://www.medumore.org/category/hub?home_content_ids=31,9,78"))
    in_sheet_total = by_st.get("in_sheet", 0) + by_st.get("in_sheet_upgraded", 0)

    return f'''
    <footer class="footer-card" id="hub-audit">
      <h3>สรุปการตรวจสอบข้ามแหล่ง (Official Hub vs Google Sheet)</h3>
      <p class="audit-meta">
        แหล่งทางการจากทีมงาน: <a href="{hub_url}" target="_blank" rel="noopener">{hub_url}</a><br>
        <b>Hub ทางการทั้งหมด {ha.get("total_hub_items", 0)} รายการ</b>
        (หมอขอเล่า <b>{by_cat.get("หมอขอเล่า", 0)}</b> | ติดจอ ฬ จุฬา <b>{by_cat.get("ติดจอ ฬ จุฬา", 0)}</b> | หมอขอแชร์ <b>{by_cat.get("หมอขอแชร์", 0)}</b>)<br>
        • ตรงกับชีตเดิม: <b>{in_sheet_total}</b> คลิป ({ha.get("sheet_in_official_hub_rows", 0)}/{ha.get("sheet_total_rows", 0)} แถวชีต; อัปเกรดเสียงจาก Hub สำเร็จ {by_st.get("in_sheet_upgraded", 0)} คลิป)<br>
        • คลิป Hub ใหม่ที่เข้ากรอบ 19 หัวข้อ (ดึงเพิ่ม+ถอดเสียงแล้ว): <b>{by_st.get("in_scope_19_topics", 0)}</b> คลิป ({ha.get("hub_new_topic_assignments", 0)} รายการแมปหัวข้อ)<br>
        • คลิป Hub นอกกรอบ 19 หัวข้อ (ตรวจครบและคัดออก): <b>{len(outside)}</b> คลิป<br>
        • แถวชีตที่อยู่นอก Hub ทางการ (ยังคงเก็บไว้แบบติดป้าย <code>Sheet นอก Hub</code> เช่น โรค SLE): <b>{ha.get("sheet_outside_hub_rows", 0)}/{ha.get("sheet_total_rows", 0)}</b> แถว
      </p>
      <p class="audit-meta" style="margin-top:8px;">
        <b>สถานะแหล่งข้อมูลรวมใน <code>transcripts/manifest.json</code> ({total_rows} รายการ):</b>
        ถอดเสียงจริงด้วย Gemini: <b>{sc.get("gemini_audio_transcript", 0)}</b> |
        NotebookLM YouTube: <b>{sc.get("nlm_youtube", 0)}</b> |
        บทความ/เมตาดาตา MedUMORE: <b>{sc.get("web_plus_outline", 0)}</b> |
        ลิงก์ในชีตชี้ผิดคลิป (คัดออกไม่ให้ปน): <b>{sc.get("audio_mismatch_in_sheet", 0)}</b>
      </p>
      <details class="audit-details">
        <summary>ดูรายชื่อคลิปจาก Hub ทางการที่อยู่นอกกรอบ 19 หัวข้อและถูกคัดออก ({len(outside)} รายการ)</summary>
        <div class="tbl-wrap" style="margin-top:8px;">
          <table>
            <thead><tr><th>#</th><th>หมวด</th><th>ชื่อคลิป/คอร์ส</th><th>เหตุผลที่คัดออก</th></tr></thead>
            <tbody>{"".join(outside_rows)}</tbody>
          </table>
        </div>
      </details>
    </footer>'''


def main():
    g2_1 = json.loads((DOSSIER_DIR / "g2_part1.json").read_text(encoding="utf-8"))
    g2_2 = json.loads((DOSSIER_DIR / "g2_part2.json").read_text(encoding="utf-8"))
    g4_1 = json.loads((DOSSIER_DIR / "g4_part1.json").read_text(encoding="utf-8"))
    g4_2 = json.loads((DOSSIER_DIR / "g4_part2.json").read_text(encoding="utf-8"))
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    g2_topics = g2_1["topics"] + g2_2["topics"]
    g4_topics = g4_1["topics"] + g4_2["topics"]

    toc_g2 = "".join(f'<a href="#{esc(t["id"])}" class="toc-link" data-game="g2">{esc(t["topic"])}</a>' for t in g2_topics)
    toc_g4 = "".join(f'<a href="#{esc(t["id"])}" class="toc-link" data-game="g4">{esc(t["topic"])}</a>' for t in g4_topics)

    body_g2 = "".join(render_g2_topic(t) for t in g2_topics)
    body_g4 = "".join(render_g4_topic(t) for t in g4_topics)
    audit_html = render_hub_audit(manifest)

    ha = manifest.get("hub_audit", {})
    total_hub = ha.get("total_hub_items", 193)
    total_sheet = ha.get("sheet_total_rows", 166)

    page = f'''<!DOCTYPE html>
<html lang="th">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>โพยติวพี่เลี้ยง — MedUMORE หมอขอชาเลนจ์ (Game 2 & Game 4)</title>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Thai:wght@400;500;600;700&family=Sarabun:wght@400;600;700&display=swap" rel="stylesheet">
<style>
  :root {{
    --bg: #faf8f5; --surface: #ffffff; --ink: #1e293b; --muted: #64748b;
    --border: #e2e8f0; --g2: #0f766e; --g2-bg: #f0fdfa;
    --g4: #be123c; --g4-bg: #fff1f2; --hy: #b45309; --hy-bg: #fef3c7;
    --mm: #7c3aed; --mm-bg: #f5f3ff;
    --hub: #065f46; --hub-bg: #d1fae5; --hub-bd: #6ee7b7;
    --sheet: #1d4ed8; --sheet-bg: #dbeafe; --sheet-bd: #93c5fd;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: 'IBM Plex Sans Thai', 'Sarabun', system-ui, sans-serif; background: var(--bg); color: var(--ink); line-height: 1.55; }}
  .topbar {{ position: sticky; top: 0; z-index: 40; background: rgba(255,255,255,0.96); backdrop-filter: blur(8px); border-bottom: 1px solid var(--border); padding: 10px 18px; }}
  .topbar-inner {{ max-width: 1320px; margin: 0 auto; display: flex; flex-wrap: wrap; gap: 10px; align-items: center; justify-content: space-between; }}
  .brand {{ font-weight: 700; font-size: 1.05rem; color: #0f172a; }}
  .brand small {{ font-weight: 500; color: var(--muted); font-size: 0.78rem; display: block; }}
  .controls {{ display: flex; flex-wrap: wrap; gap: 7px; align-items: center; }}
  .btn {{ border: 1px solid var(--border); background: #fff; color: var(--ink); padding: 6px 11px; border-radius: 8px; font-size: 0.83rem; font-weight: 600; cursor: pointer; font-family: inherit; }}
  .btn.active {{ background: #0f172a; color: #fff; border-color: #0f172a; }}
  .btn-hub.active {{ background: var(--hub); border-color: var(--hub); color: #fff; }}
  .btn-print {{ background: #0f766e; color: #fff; border-color: #0f766e; }}
  .search {{ border: 1px solid #cbd5e1; border-radius: 8px; padding: 6px 11px; font-size: 0.86rem; min-width: 190px; font-family: inherit; }}
  .layout {{ max-width: 1320px; margin: 0 auto; display: grid; grid-template-columns: 240px 1fr; gap: 20px; padding: 18px; }}
  .sidebar {{ position: sticky; top: 76px; align-self: start; max-height: calc(100vh - 96px); overflow-y: auto; background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 14px; }}
  .toc-group {{ font-size: 0.76rem; font-weight: 700; text-transform: uppercase; color: var(--muted); margin: 10px 0 6px; }}
  .toc-group:first-child {{ margin-top: 0; }}
  .toc-link {{ display: block; padding: 4px 8px; border-radius: 6px; text-decoration: none; color: var(--ink); font-size: 0.85rem; }}
  .toc-link:hover {{ background: #f1f5f9; }}
  .main {{ min-width: 0; display: flex; flex-direction: column; gap: 18px; }}
  .legend-bar {{ background: var(--surface); border: 1px solid var(--border); border-radius: 11px; padding: 10px 14px; font-size: 0.83rem; color: #334155; display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }}
  .topic-card {{ background: var(--surface); border: 1px solid var(--border); border-radius: 14px; padding: 18px 20px; box-shadow: 0 1px 2px rgba(15,23,42,0.03); }}
  .topic-head {{ display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 6px; }}
  .topic-head h2 {{ font-size: 1.25rem; margin-top: 6px; color: #0f172a; }}
  .one-liner {{ color: #334155; font-size: 0.92rem; margin-bottom: 12px; padding-left: 10px; border-left: 3px solid #cbd5e1; }}
  .game-pill {{ display: inline-block; font-size: 0.74rem; font-weight: 700; padding: 2px 9px; border-radius: 999px; margin-right: 4px; }}
  .g2-pill {{ background: var(--g2-bg); color: var(--g2); border: 1px solid #99f6e4; }}
  .g4-pill {{ background: var(--g4-bg); color: var(--g4); border: 1px solid #fecdd3; }}
  .tag {{ display: inline-block; font-size: 0.72rem; font-weight: 600; padding: 1px 7px; border-radius: 5px; margin-left: 4px; vertical-align: middle; white-space: nowrap; }}
  .tag-hub {{ background: var(--hub-bg); color: var(--hub); border: 1px solid var(--hub-bd); }}
  .tag-sheet {{ background: var(--sheet-bg); color: var(--sheet); border: 1px solid var(--sheet-bd); }}
  .tag-hy {{ background: var(--hy-bg); color: var(--hy); }}
  .tag-mm {{ background: var(--mm-bg); color: var(--mm); border: 1px solid #ddd6fe; }}
  .subsec {{ margin-top: 14px; }}
  .subsec h3 {{ font-size: 0.98rem; margin-bottom: 8px; color: #0f172a; }}
  .tbl-wrap {{ overflow-x: auto; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.87rem; }}
  th, td {{ border: 1px solid var(--border); padding: 7px 9px; text-align: left; vertical-align: top; }}
  th {{ background: #f8fafc; font-weight: 700; color: #0f172a; }}
  ul {{ padding-left: 20px; font-size: 0.9rem; }}
  li {{ margin-bottom: 4px; }}
  .trap-box {{ background: #fffbeb; border: 1px solid #fde68a; border-radius: 10px; padding: 10px 14px; }}
  .sumo-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(310px, 1fr)); gap: 12px; margin-top: 10px; }}
  .sumo-card {{ border: 1px solid var(--border); border-radius: 11px; padding: 12px 14px; background: #fcfcfd; cursor: pointer; break-inside: avoid; }}
  .sumo-top {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }}
  .card-num {{ font-weight: 700; font-size: 0.82rem; color: var(--muted); }}
  .clues {{ padding-left: 18px; font-size: 0.86rem; color: #1e293b; }}
  .clues li {{ margin-bottom: 3px; }}
  .answer-box {{ margin-top: 10px; padding-top: 8px; border-top: 1px dashed #cbd5e1; }}
  .answer-label {{ font-weight: 700; font-size: 0.95rem; color: var(--g4); }}
  body.hide-answers .sumo-card:not(.revealed) .ans-text,
  body.hide-answers .sumo-card:not(.revealed) .pearl {{ filter: blur(6px); user-select: none; }}
  body.hide-answers .sumo-card:not(.revealed) .answer-label::after {{ content: " (แตะเพื่อเฉลย)"; font-size: 0.75rem; color: var(--muted); font-weight: 500; }}
  .pearl {{ font-size: 0.82rem; color: #475569; margin-top: 4px; }}
  .footer-card {{ background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 18px 20px; font-size: 0.86rem; color: #334155; }}
  .footer-card h3 {{ font-size: 1rem; color: #0f172a; margin-bottom: 8px; }}
  .footer-card a {{ color: #0f766e; text-decoration: none; }}
  .footer-card a:hover {{ text-decoration: underline; }}
  .audit-meta {{ line-height: 1.65; }}
  .audit-details {{ margin-top: 12px; border-top: 1px solid var(--border); padding-top: 10px; }}
  .audit-details summary {{ cursor: pointer; font-weight: 600; color: #0f172a; }}
  .hidden {{ display: none !important; }}
  @media (max-width: 900px) {{
    .layout {{ grid-template-columns: 1fr; padding: 12px; }}
    .sidebar {{ position: static; max-height: none; display: flex; flex-wrap: wrap; gap: 6px; }}
    .toc-group {{ width: 100%; margin: 6px 0 2px; }}
    .toc-link {{ background: #f8fafc; border: 1px solid var(--border); }}
  }}
  @media print {{
    .topbar, .sidebar {{ display: none !important; }}
    .layout {{ display: block; padding: 0; }}
    .topic-card {{ border: 1px solid #cbd5e1; box-shadow: none; margin-bottom: 14px; page-break-inside: auto; }}
    .subsec tr, .trap-box, .sumo-card {{ break-inside: avoid; page-break-inside: avoid; }}
    .footer-card {{ border: 1px solid #cbd5e1; page-break-inside: avoid; }}
    body.hide-answers .sumo-card .ans-text,
    body.hide-answers .sumo-card .pearl {{ filter: none !important; }}
    body.hide-answers .sumo-card .answer-label::after {{ content: "" !important; }}
  }}
</style>
</head>
<body>
<header class="topbar">
  <div class="topbar-inner">
    <div class="brand">
      โพยติวพี่เลี้ยง — MedUMORE หมอขอชาเลนจ์
      <small>Game 2 (12 หัวข้อ) + Game 4 (7 หัวข้อ) | สอบทานครบ {total_hub} คลิป Hub ทางการ + {total_sheet} แถวชีต</small>
    </div>
    <div class="controls">
      <button class="btn active" onclick="setGame('all', this)">ทั้งหมด (19)</button>
      <button class="btn" onclick="setGame('g2', this)">Game 2 (12)</button>
      <button class="btn" onclick="setGame('g4', this)">Game 4 (7)</button>
      <button class="btn btn-hub" id="btn-hub" onclick="toggleHub()">เฉพาะ Hub ทางการ</button>
      <button class="btn" id="btn-ans" onclick="toggleAnswers()">ซ่อนคำตอบ (โหมดซ้อม)</button>
      <button class="btn" id="btn-mm" onclick="toggleMM()">เน้นจุดต้องจำ</button>
      <input class="search" id="search" type="search" placeholder="ค้นหาคำสำคัญ เช่น 1669, EF, โนโร..." oninput="applyFilter()">
      <button class="btn btn-print" onclick="window.print()">พิมพ์ / PDF</button>
    </div>
  </div>
</header>

<div class="layout">
  <aside class="sidebar">
    <div class="toc-group">Game 2 • วิ่งวิบาก Puzzle</div>
    {toc_g2}
    <div class="toc-group">Game 4 • ซูโม่คุณสมบัติ</div>
    {toc_g4}
    <div class="toc-group">ตรวจสอบแหล่งข้อมูล</div>
    <a href="#hub-audit" class="toc-link">Hub Cross-Check ({total_hub} คลิป)</a>
  </aside>
  <main class="main">
    <div class="legend-bar">
      <b>ป้ายแหล่งข้อมูล:</b>
      <span><span class="tag tag-hub">Hub หลัก</span> อยู่ในคอร์ส Hub ทางการ (หมอขอเล่า / ติดจอ ฬ / หมอขอแชร์)</span>
      <span><span class="tag tag-sheet">Sheet นอก Hub</span> อยู่ในชีตทีมงานแต่ไม่อยู่ในหน้า Hub</span>
      <span><span class="tag tag-hy">เสริม HY</span> ความรู้การแพทย์มาตรฐานเสริมให้ครบจุดออกสอบ</span>
    </div>
    {body_g2}
    {body_g4}
    {audit_html}
  </main>
</div>

<script>
let activeGame = 'all';
let mmOnly = false;
let hubOnly = false;

function setGame(g, btn) {{
  activeGame = g;
  document.querySelectorAll('.controls .btn').forEach(b => {{
    if (b.textContent.startsWith('ทั้งหมด') || b.textContent.startsWith('Game ')) b.classList.remove('active');
  }});
  btn.classList.add('active');
  applyFilter();
}}

function toggleHub() {{
  hubOnly = !hubOnly;
  document.getElementById('btn-hub').classList.toggle('active', hubOnly);
  applyFilter();
}}

function toggleAnswers() {{
  document.body.classList.toggle('hide-answers');
  const b = document.getElementById('btn-ans');
  b.classList.toggle('active');
  b.textContent = document.body.classList.contains('hide-answers') ? 'แสดงคำตอบทั้งหมด' : 'ซ่อนคำตอบ (โหมดซ้อม)';
}}

function toggleMM() {{
  mmOnly = !mmOnly;
  document.getElementById('btn-mm').classList.toggle('active', mmOnly);
  applyFilter();
}}

function applyFilter() {{
  const q = document.getElementById('search').value.trim().toLowerCase();
  document.querySelectorAll('.topic-card').forEach(sec => {{
    const gOk = activeGame === 'all' || sec.dataset.game === activeGame;
    const mmOk = !mmOnly || sec.dataset.mm === 'true';
    const hubSecOk = !hubOnly || sec.dataset.hub === 'true';

    let visibleItems = 0;
    const searchables = sec.querySelectorAll('.searchable');
    searchables.forEach(el => {{
      const elHubOk = !hubOnly || el.dataset.hub === 'true';
      const elTextOk = !q || el.textContent.toLowerCase().includes(q) || sec.querySelector('h2').textContent.toLowerCase().includes(q);
      const showEl = elHubOk && elTextOk;
      el.classList.toggle('hidden', !showEl);
      if (showEl) visibleItems++;
    }});

    sec.querySelectorAll('.subsec').forEach(sub => {{
      const subItems = sub.querySelectorAll('.searchable');
      if (subItems.length > 0) {{
        const anyVis = Array.from(subItems).some(el => !el.classList.contains('hidden'));
        sub.classList.toggle('hidden', !anyVis);
      }}
    }});

    const textMatch = !q || sec.textContent.toLowerCase().includes(q);
    const showSec = gOk && mmOk && hubSecOk && textMatch && (searchables.length === 0 || visibleItems > 0);
    sec.classList.toggle('hidden', !showSec);
  }});
}}
</script>
</body>
</html>'''

    OUT_HTML.write_text(page, encoding="utf-8")
    print(f"Built {OUT_HTML} ({len(page)} chars)")


if __name__ == "__main__":
    main()
