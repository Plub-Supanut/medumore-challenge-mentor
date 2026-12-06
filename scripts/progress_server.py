import http.server
import json
import socketserver
import time
from datetime import datetime
from pathlib import Path

BASE = Path(r"C:\Users\Plubs\Documents\MDCU\medumore-challenge-mentor")
QUEUE_PATH = BASE / "data" / "audio_queue.json"
HUB_QUEUE_PATH = BASE / "data" / "hub_sync_queue.json"
MANIFEST_PATH = BASE / "transcripts" / "manifest.json"
GEMINI_DIR = BASE / "transcripts" / "gemini"
WEB_DIR = BASE / "transcripts" / "web"
NLM_DIR = BASE / "transcripts" / "nlm"
DOSSIER_DIR = BASE / "data" / "dossiers"
AUDIO_DIR = BASE / "tmp" / "audio"

START_TIME = time.time()

HTML_PAGE = """<!DOCTYPE html>
<html lang="th">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>MedUMORE Mentor Prep — Live Progress Tracker</title>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Thai:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
  :root { --bg:#0f172a; --card:#1e293b; --border:#334155; --text:#f1f5f9; --muted:#94a3b8; --accent:#38bdf8; --green:#22c55e; --amber:#f59e0b; --red:#ef4444; }
  * { box-sizing:border-box; margin:0; padding:0; }
  body { font-family:'IBM Plex Sans Thai',system-ui,sans-serif; background:var(--bg); color:var(--text); padding:20px; line-height:1.5; }
  .wrap { max-width:1180px; margin:0 auto; }
  header { display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px; margin-bottom:20px; }
  h1 { font-size:1.35rem; font-weight:700; }
  .badge { display:inline-flex; align-items:center; gap:6px; background:#0ea5e922; color:var(--accent); border:1px solid #0ea5e955; padding:4px 12px; border-radius:999px; font-size:0.85rem; font-weight:600; }
  .dot { width:8px; height:8px; border-radius:50%; background:var(--green); animation:pulse 1.4s infinite; }
  @keyframes pulse { 0%,100%{opacity:1} 50%{opacity:0.3} }
  .grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(210px,1fr)); gap:14px; margin-bottom:18px; }
  .card { background:var(--card); border:1px solid var(--border); border-radius:12px; padding:16px; }
  .label { color:var(--muted); font-size:0.82rem; margin-bottom:4px; }
  .val { font-size:1.75rem; font-weight:700; }
  .sub { color:var(--muted); font-size:0.8rem; margin-top:4px; }
  .bar-bg { height:12px; background:#0f172a; border-radius:999px; overflow:hidden; margin-top:10px; border:1px solid var(--border); }
  .bar-fill { height:100%; background:linear-gradient(90deg,#0284c7,#22c55e); transition:width 0.5s ease; }
  .stages { display:flex; flex-wrap:wrap; gap:8px; margin-bottom:18px; }
  .stage { flex:1; min-width:160px; background:var(--card); border:1px solid var(--border); border-radius:10px; padding:10px 12px; font-size:0.85rem; }
  .stage.done { border-color:#22c55e66; background:#22c55e14; }
  .stage.active { border-color:#38bdf888; background:#38bdf814; }
  .cols { display:grid; grid-template-columns:1.25fr 1fr; gap:16px; }
  @media (max-width:850px) { .cols { grid-template-columns:1fr; } }
  h2 { font-size:1.05rem; margin-bottom:12px; color:#e2e8f0; }
  .topic-row { display:grid; grid-template-columns:1fr 64px 110px; align-items:center; gap:10px; padding:6px 0; border-bottom:1px solid #33415555; font-size:0.86rem; }
  .topic-row:last-child { border-bottom:none; }
  .mini-bar { height:7px; background:#0f172a; border-radius:999px; overflow:hidden; }
  .mini-fill { height:100%; background:var(--green); transition:width 0.4s; }
  .feed-item { padding:8px 0; border-bottom:1px solid #33415555; font-size:0.84rem; }
  .feed-item:last-child { border-bottom:none; }
  .feed-title { font-weight:600; color:#f8fafc; }
  .feed-meta { color:var(--muted); font-size:0.78rem; }
  .g-tag { font-size:0.72rem; padding:1px 6px; border-radius:4px; margin-right:6px; background:#334155; color:#cbd5e1; }
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <h1>MedUMORE หมอขอชาเลนจ์ — Live Progress Tracker</h1>
      <div class="sub" id="updated">กำลังเชื่อมต่อ...</div>
    </div>
    <div class="badge"><span class="dot"></span> อัปเดตเรียลไทม์ทุก 2 วินาที</div>
  </header>

  <div class="card" style="margin-bottom:16px;">
    <div style="display:flex;justify-content:space-between;align-items:baseline;">
      <span class="label" style="font-size:0.95rem;color:#e2e8f0;" id="bar-title">ความคืบหน้า Hub Sync ทั้งหมด (Gemini Audio + NLM + Fallback)</span>
      <span style="font-size:1.2rem;font-weight:700;" id="pct-text">0%</span>
    </div>
    <div class="bar-bg"><div class="bar-fill" id="main-bar" style="width:0%"></div></div>
    <div class="sub" id="eta-text" style="margin-top:8px;">-</div>
  </div>

  <div class="grid">
    <div class="card"><div class="label">Hub Sync ครบถ้วน</div><div class="val" id="v-done" style="color:var(--green)">0 / 0</div><div class="sub" id="v-src">-</div></div>
    <div class="card"><div class="label">MP3 คงค้างใน tmp/</div><div class="val" id="v-wait" style="color:var(--accent)">0</div><div class="sub">เคลียร์ไฟล์ชั่วคราวแล้ว</div></div>
    <div class="card"><div class="label">คลังข้อมูลทั้งหมด</div><div class="val" id="v-web" style="color:#a78bfa">0</div><div class="sub" id="v-fail">-</div></div>
    <div class="card"><div class="label">สังเคราะห์ v2 &amp; ปลายทาง</div><div class="val" id="v-dos" style="color:var(--amber)">0 / 4</div><div class="sub" id="v-out">HTML: รอ | PDF: รอ</div></div>
  </div>

  <div class="stages" id="stages"></div>

  <div class="cols">
    <div class="card">
      <h2>ความคืบหน้ารายหัวข้อ Hub Sync (19 หัวข้อ)</h2>
      <div id="topics"></div>
    </div>
    <div class="card">
      <h2>ล่าสุดที่ประมวลผลเสร็จ (15 รายการล่าสุด)</h2>
      <div id="feed"></div>
    </div>
  </div>
</div>
<script>
async function refresh() {
  try {
    const r = await fetch('/api/status?_=' + Date.now());
    const d = await r.json();
    document.getElementById('updated').textContent = 'อัปเดตล่าสุด: ' + d.updated_at + ' | ใช้เวลาไปแล้ว ' + d.elapsed_min + ' นาที';
    document.getElementById('pct-text').textContent = d.pct + '% (' + d.resolved + '/' + d.total_clips + ')';
    document.getElementById('main-bar').style.width = d.pct + '%';
    document.getElementById('eta-text').textContent = d.eta_text;
    document.getElementById('v-done').textContent = d.resolved + ' / ' + d.total_clips;
    document.getElementById('v-src').textContent = `Vimeo: ${d.by_source.vimeo.done}/${d.by_source.vimeo.total} | YT: ${d.by_source.youtube.done}/${d.by_source.youtube.total} | TikTok: ${d.by_source.tiktok.done}/${d.by_source.tiktok.total}`;
    document.getElementById('v-wait').textContent = d.mp3_waiting;
    document.getElementById('v-web').textContent = d.total_gemini_all + ' Gemini (+' + d.nlm_notes + ' NLM / ' + d.web_notes + ' Web)';
    document.getElementById('v-fail').textContent = `Hub Fallback: ${d.hub_nlm} NLM + ${d.hub_web} Web (YT ปิดกั้น/ส่วนตัว)`;
    document.getElementById('v-dos').textContent = d.dossiers_v2 + ' / 4 กลุ่ม (v2)';
    document.getElementById('v-out').textContent = 'HTML v2: ' + (d.html_v2 ? 'พร้อม' : 'รอ') + ' | PDF v2: ' + (d.pdf_v2 ? 'พร้อม' : 'รอ');

    document.getElementById('stages').innerHTML = d.stages.map(s =>
      `<div class="stage ${s.state}"><b>${s.icon} ${s.name}</b><div class="sub">${s.detail}</div></div>`
    ).join('');

    document.getElementById('topics').innerHTML = d.topics.map(t => {
      const p = t.total ? Math.round(t.done * 100 / t.total) : 100;
      const g = t.game.includes('2') ? 'G2' : 'G4';
      return `<div class="topic-row"><div><span class="g-tag">${g}</span>${t.topic}</div><div style="text-align:right">${t.done}/${t.total}</div><div class="mini-bar"><div class="mini-fill" style="width:${p}%"></div></div></div>`;
    }).join('');

    document.getElementById('feed').innerHTML = d.recent.map(x =>
      `<div class="feed-item"><div class="feed-title">${x.title}</div><div class="feed-meta">${x.time} • ${x.kind} • ${x.topic} • ${x.chars.toLocaleString()} ตัวอักษร</div></div>`
    ).join('') || '<div class="sub">ยังไม่มีรายการ</div>';
  } catch (e) {}
}
refresh();
setInterval(refresh, 2000);
</script>
</body>
</html>
"""


def compute_status() -> dict:
    active_queue_path = HUB_QUEUE_PATH if HUB_QUEUE_PATH.exists() else QUEUE_PATH
    queue = json.loads(active_queue_path.read_text(encoding="utf-8")) if active_queue_path.exists() else []
    old_queue = json.loads(QUEUE_PATH.read_text(encoding="utf-8")) if QUEUE_PATH.exists() else []
    q_map = {x["clip_key"]: x for x in old_queue}
    for x in queue:
        q_map[x["clip_key"]] = x

    gemini_files = {p.stem: p for p in GEMINI_DIR.glob("*.txt") if p.stat().st_size > 300}
    nlm_files = {p.stem: p for p in NLM_DIR.glob("*.txt") if p.stat().st_size > 300} if NLM_DIR.exists() else {}
    web_files = {p.stem: p for p in WEB_DIR.glob("*.txt") if p.stat().st_size > 300} if WEB_DIR.exists() else {}

    mp3_waiting = sum(1 for p in AUDIO_DIR.glob("*.mp3") if p.stem not in gemini_files) if AUDIO_DIR.exists() else 0

    manifest_mtime = MANIFEST_PATH.stat().st_mtime if MANIFEST_PATH.exists() else 0
    dossiers_v2 = 0
    if DOSSIER_DIR.exists():
        for dp in DOSSIER_DIR.glob("*.json"):
            try:
                if "[Hub หลัก]" in dp.read_text(encoding="utf-8", errors="ignore"):
                    dossiers_v2 += 1
            except Exception:
                pass

    html_p = BASE / "index.html"
    pdf_p = BASE / "MedUMORE_Challenge_Mentor_Summary.pdf"
    html_v2 = html_p.exists() and html_p.stat().st_mtime > manifest_mtime and "hub-audit" in html_p.read_text(encoding="utf-8", errors="ignore")
    pdf_v2 = pdf_p.exists() and pdf_p.stat().st_mtime > manifest_mtime and html_v2

    by_source = {
        "drive": {"done": 0, "total": 0},
        "vimeo": {"done": 0, "total": 0},
        "youtube": {"done": 0, "total": 0},
        "tiktok": {"done": 0, "total": 0},
    }
    topic_stats = {}
    hub_gemini = 0
    hub_nlm = 0
    hub_web = 0
    for x in queue:
        src = x["source_type"]
        ck = x["clip_key"]
        resolved = False
        if ck in gemini_files:
            hub_gemini += 1
            resolved = True
        elif ck in nlm_files:
            hub_nlm += 1
            resolved = True
        elif ck in web_files:
            hub_web += 1
            resolved = True

        if src in by_source:
            by_source[src]["total"] += 1
            if resolved:
                by_source[src]["done"] += 1
        g = x["games"][0] if x.get("games") else ""
        for t in x.get("topics", []):
            st = topic_stats.setdefault(t, {"topic": t, "game": g, "done": 0, "total": 0})
            st["total"] += 1
            if resolved:
                st["done"] += 1

    topics_list = sorted(topic_stats.values(), key=lambda z: (z["game"], z["topic"]))

    all_recent = []
    for kind, mapping in [("Gemini Audio", gemini_files), ("NotebookLM", nlm_files), ("MedUMORE Meta/Web", web_files)]:
        for stem, p in mapping.items():
            all_recent.append((p.stat().st_mtime, kind, stem, p))
    all_recent.sort(key=lambda t: t[0], reverse=True)

    recent = []
    for mtime, kind, stem, p in all_recent[:15]:
        info = q_map.get(stem, {})
        ts = datetime.fromtimestamp(mtime).strftime("%H:%M:%S")
        recent.append({
            "key": stem,
            "kind": kind,
            "title": info.get("title") or stem,
            "topic": ", ".join(info.get("topics", [])) or "-",
            "chars": len(p.read_text(encoding="utf-8", errors="ignore")),
            "time": ts,
        })

    total = len(queue)
    resolved_n = hub_gemini + hub_nlm + hub_web
    pct = round(resolved_n * 100 / total, 1) if total else 0
    elapsed_min = round((time.time() - START_TIME) / 60, 1)

    stages = [
        {"name": "1. โหลดและถอดเสียง Hub", "icon": "✅" if resolved_n >= total and total > 0 else "🎙️",
         "state": "done" if resolved_n >= total and total > 0 else "active",
         "detail": f"{hub_gemini} Gemini + {hub_nlm} NLM + {hub_web} Web ({resolved_n}/{total})"},
        {"name": "2. รีบิลด์ Manifest & Bundles", "icon": "✅" if manifest_mtime > 0 else "⏳",
         "state": "done" if manifest_mtime > 0 else "active",
         "detail": "336 รายการ | สอบทาน Hub 193 คลิป"},
        {"name": "3. สังเคราะห์ v2 (4 กลุ่มขนาน)", "icon": "✅" if dossiers_v2 >= 4 else "⚙️",
         "state": "done" if dossiers_v2 >= 4 else "active",
         "detail": f"{dossiers_v2}/4 กลุ่มเสร็จแล้ว"},
        {"name": "4. บิลด์ HTML & Export PDF v2", "icon": "✅" if (html_v2 and pdf_v2) else ("⚙️" if dossiers_v2 >= 4 else "⏸️"),
         "state": "done" if (html_v2 and pdf_v2) else ("active" if dossiers_v2 >= 4 else ""),
         "detail": f"HTML {'OK' if html_v2 else 'รอ'} | PDF {'OK' if pdf_v2 else 'รอ'}"},
    ]

    if html_v2 and pdf_v2:
        eta = "เสร็จสมบูรณ์ 100% — พร้อมเปิดอ่าน index.html และ PDF ชุดใหม่"
    elif dossiers_v2 < 4:
        eta = f"ถอดข้อมูล Hub ครบ {resolved_n}/{total} แล้ว • กำลังสังเคราะห์ 19 หัวข้อ ({dossiers_v2}/4 กลุ่มเสร็จ)"
    else:
        eta = "สังเคราะห์ครบ 4/4 กลุ่มแล้ว • กำลังบิลด์ index.html และ export PDF ชุดใหม่"

    return {
        "updated_at": datetime.now().strftime("%H:%M:%S"),
        "elapsed_min": elapsed_min,
        "total_clips": total,
        "resolved": resolved_n,
        "hub_gemini": hub_gemini,
        "hub_nlm": hub_nlm,
        "hub_web": hub_web,
        "total_gemini_all": len(gemini_files),
        "pct": pct,
        "mp3_waiting": mp3_waiting,
        "web_notes": len(web_files),
        "nlm_notes": len(nlm_files),
        "dossiers_v2": dossiers_v2,
        "html_v2": html_v2,
        "pdf_v2": pdf_v2,
        "by_source": by_source,
        "topics": topics_list,
        "recent": recent,
        "stages": stages,
        "eta_text": eta,
    }


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/api/status"):
            data = json.dumps(compute_status(), ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)
        else:
            body = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(body)

    def log_message(self, fmt, *args):
        pass


class ReuseServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    allow_reuse_address = True


if __name__ == "__main__":
    srv = ReuseServer(("127.0.0.1", 8765), Handler)
    print("Progress tracker listening at http://127.0.0.1:8765/", flush=True)
    srv.serve_forever()
