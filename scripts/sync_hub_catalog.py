import concurrent.futures
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

BASE = Path(r"C:\Users\Plubs\Documents\MDCU\medumore-challenge-mentor")
MATCHES_PATH = BASE / "data" / "matches.json"
OUT_CATALOG = BASE / "data" / "hub_catalog.json"
OUT_QUEUE = BASE / "data" / "hub_sync_queue.json"

TOPIC_GAME = {
    "โนโรไวรัส": "Game 2 – Puzzle",
    "EF 9 ด้าน": "Game 2 – Puzzle",
    "โรคผิวหนัง": "Game 2 – Puzzle",
    "โรค SLE": "Game 2 – Puzzle",
    "กระตุ้นไมเกรน": "Game 2 – Puzzle",
    "อันดับมะเร็ง": "Game 2 – Puzzle",
    "RICE": "Game 2 – Puzzle",
    "เบอร์สายด่วน": "Game 2 – Puzzle",
    "แพ้ยา": "Game 2 – Puzzle",
    "โรคทางเดินอาหาร": "Game 2 – Puzzle",
    "สัตว์พาหะ": "Game 2 – Puzzle",
    "ขาดสารอาหาร": "Game 2 – Puzzle",
    "ฮอร์โมน": "Game 4 – Sumo",
    "โรคทางจิตใจ": "Game 4 – Sumo",
    "อวัยวะภายใน": "Game 4 – Sumo",
    "โรคติดเชื้อ": "Game 4 – Sumo",
    "สารอาหารสำคัญ 2 ข้อ": "Game 4 – Sumo",
    "ภาวะเสี่ยงที่เกี่ยวกับระบบหายใจ": "Game 4 – Sumo",
    "โรคไม่ติดต่อเรื้อรัง": "Game 4 – Sumo",
}

# Explicit topic mapping for missing หมอขอแชร์ (id=78, TikTok)
TIKTOK_TOPIC_MAP = {
    1: ["โรคผิวหนัง", "สัตว์พาหะ"],
    3: ["โรคติดเชื้อ", "โรคทางเดินอาหาร"],
    5: ["แพ้ยา", "โรคไม่ติดต่อเรื้อรัง"],
    8: ["แพ้ยา", "เบอร์สายด่วน"],
    10: ["โรคทางเดินอาหาร", "โรคติดเชื้อ"],
    11: ["โรคติดเชื้อ", "ภาวะเสี่ยงที่เกี่ยวกับระบบหายใจ"],
    12: ["โรคไม่ติดต่อเรื้อรัง"],
    13: ["อันดับมะเร็ง"],
    17: ["อันดับมะเร็ง", "โรคทางเดินอาหาร"],
    18: ["โรคติดเชื้อ"],
    20: ["แพ้ยา"],
}

# Explicit topic mapping for relevant missing หมอขอเล่า (id=31)
MKL_TOPIC_MAP = {
    4538: ["อันดับมะเร็ง", "โรคไม่ติดต่อเรื้อรัง"],  # สารหนู พิษร้ายใกล้ตัว
    4456: ["อวัยวะภายใน", "โรคไม่ติดต่อเรื้อรัง"],  # กลัวเส้นเลือดหัวใจตีบ
    4455: ["อวัยวะภายใน", "โรคไม่ติดต่อเรื้อรัง"],  # ติ่งหูบอกโรคหัวใจ
    4454: ["โรคทางจิตใจ"],  # หนูโอเค สัญญาณใจ
    4161: ["โรคติดเชื้อ", "ภาวะเสี่ยงที่เกี่ยวกับระบบหายใจ"],  # โควิดสายพันธุ์ใหม่ Cicada BA.3.2
    3952: ["ภาวะเสี่ยงที่เกี่ยวกับระบบหายใจ", "โรคไม่ติดต่อเรื้อรัง"],  # ป๊อปเปอร์
    3813: ["อวัยวะภายใน", "เบอร์สายด่วน"],  # เหล้าเถื่อน
    3750: ["โรคติดเชื้อ", "ภาวะเสี่ยงที่เกี่ยวกับระบบหายใจ"],  # วัคซีน RSV ก่อนคลอด
    3716: ["โรคติดเชื้อ", "ภาวะเสี่ยงที่เกี่ยวกับระบบหายใจ"],  # ยาดมสมุนไพร เชื้อรา
    3707: ["โรคติดเชื้อ", "ภาวะเสี่ยงที่เกี่ยวกับระบบหายใจ"],  # โควิด XEC
    3706: ["RICE", "โรคไม่ติดต่อเรื้อรัง"],  # Text Neck Syndrome
    3701: ["โรคผิวหนัง", "สัตว์พาหะ"],  # พยาธิไชผิวหนัง
    3700: ["โรคทางเดินอาหาร", "อวัยวะภายใน"],  # เห็ดป่าพิษร้าย
    3678: ["โรคไม่ติดต่อเรื้อรัง"],  # เปิดแอร์เย็นจัด หน้าเบี้ยว
    3660: ["โรคติดเชื้อ", "โรคผิวหนัง"],  # ไข้อีดำอีแดง
    3601: ["โรคไม่ติดต่อเรื้อรัง"],  # MLD โรคหายาก
    3554: ["RICE", "โรคไม่ติดต่อเรื้อรัง"],  # นวดบิดคอ
    3491: ["อวัยวะภายใน", "โรคไม่ติดต่อเรื้อรัง"],  # เลือดออกที่แกนสมอง
    3484: ["แพ้ยา", "โรคไม่ติดต่อเรื้อรัง"],  # ยาคลายกล้ามเนื้อ สมองเสื่อม
    3421: ["อวัยวะภายใน", "โรคไม่ติดต่อเรื้อรัง"],  # น้ำด่างกับไต
    3406: ["อวัยวะภายใน", "เบอร์สายด่วน"],  # พิษเมทานอล
    3402: ["โรคติดเชื้อ", "ภาวะเสี่ยงที่เกี่ยวกับระบบหายใจ"],  # วัคซีนโควิด XBB เด็ก
    3381: ["ฮอร์โมน"],  # Intersex ภาวะเพศกำกวม
    3343: ["เบอร์สายด่วน", "อวัยวะภายใน"],  # อันตรายจากไซยาไนด์
    3328: ["โรคติดเชื้อ", "สัตว์พาหะ"],  # ตาติดเชื้อปรสิต
    3255: ["เบอร์สายด่วน", "โรคไม่ติดต่อเรื้อรัง"],  # ฮีทสโตรก
    3251: ["แพ้ยา"],  # Acetylcysteine ผิวขาว
    3235: ["อวัยวะภายใน", "แพ้ยา"],  # น้ำยายืดผม ไตวาย
    3222: ["อันดับมะเร็ง", "อวัยวะภายใน"],  # แคดเมียม สารก่อมะเร็ง
    3217: ["โรคติดเชื้อ", "โรคผิวหนัง"],  # แบคทีเรียกินเนื้อคน
    3210: ["แพ้ยา", "โรคทางจิตใจ"],  # ยาลิ้นฟ้า
    3206: ["โรคไม่ติดต่อเรื้อรัง", "ขาดสารอาหาร"],  # ทำ IF เสี่ยงโรคหัวใจ
    3205: ["โรคติดเชื้อ", "โรคผิวหนัง"],  # วัคซีนงูสวัด
    3204: ["โรคติดเชื้อ", "สัตว์พาหะ"],  # วัคซีนไข้เลือดออกเดงกี 4 สายพันธุ์
    3145: ["โรคทางเดินอาหาร", "อันดับมะเร็ง"],  # ขนมปังขึ้นรา
    3130: ["โรคติดเชื้อ"],  # เยาวชนไทยติดเชื้อ HIV
    3027: ["อวัยวะภายใน", "สารอาหารสำคัญ 2 ข้อ"],  # ดื่มน้ำเยอะจนสมองบวม
    3026: ["โรคติดเชื้อ"],  # หนวดกุ้งทิ่มนิ้ว Aeromonas
    3025: ["โรคติดเชื้อ", "โรคทางเดินอาหาร"],  # หมูกระทะ Streptococcus suis
    3024: ["อันดับมะเร็ง", "สารอาหารสำคัญ 2 ข้อ"],  # น้ำตาลเทียม ก่อมะเร็ง
    3023: ["สัตว์พาหะ", "เบอร์สายด่วน"],  # มังกรสีฟ้า
    3021: ["โรคติดเชื้อ", "โรคผิวหนัง"],  # ฝีดาษลิง
    2997: ["ภาวะเสี่ยงที่เกี่ยวกับระบบหายใจ", "เบอร์สายด่วน"],  # ถังก๊าซ CO2
    2983: ["โรคทางเดินอาหาร", "โรคติดเชื้อ"],  # หอยนางรมสด
    2942: ["โรคไม่ติดต่อเรื้อรัง"],  # Bell's Palsy
    2919: ["แพ้ยา"],  # Malignant Hyperthermia
    2837: ["โรคติดเชื้อ"],  # เชื้อราจากพืช
    2793: ["โรคติดเชื้อ", "สัตว์พาหะ"],  # โรควัวบ้า
    2768: ["โรคติดเชื้อ"],  # ไวรัสมาร์บวร์ก
    2758: ["โรคทางจิตใจ", "โรคไม่ติดต่อเรื้อรัง"],  # โรคคาโรชิ
    2709: ["โรคติดเชื้อ", "ภาวะเสี่ยงที่เกี่ยวกับระบบหายใจ"],  # เชื้อไมโคพลาสมา
    2684: ["โรคไม่ติดต่อเรื้อรัง"],  # Stiff-person syndrome
    2667: ["โรคติดเชื้อ", "แพ้ยา"],  # เชื้อดื้อยาคร่าชีวิต
    2572: ["โรคติดเชื้อ", "ภาวะเสี่ยงที่เกี่ยวกับระบบหายใจ"],  # RSV ติดต่อในฤดูฝน
    2571: ["โรคติดเชื้อ", "โรคผิวหนัง"],  # แบคทีเรียกินคนจากน้ำทะเล
    2568: ["โรคติดเชื้อ", "ภาวะเสี่ยงที่เกี่ยวกับระบบหายใจ"],  # ปอดอักเสบอาร์เจนตินา
    2362: ["โรคติดเชื้อ", "โรคผิวหนัง"],  # ไข้หวัดมะเขือเทศ
    2243: ["โรคติดเชื้อ"],  # วัคซีนป้องกันติดเชื้อในกระแสเลือด
}

MKL_EXCLUDE_REASONS = {
    3316: "ENT barotrauma เหตุการณ์เฉพาะกิจ (เครื่องบินดิ่งวูบ) อยู่นอก 19 หัวข้อ",
    2649: "อัปเดตโควิด XBB ปี 2023 (ซ้ำกับสายพันธุ์ใหม่ที่ใหม่กว่า และนอกกรอบ 19 หัวข้อหลัก)",
    2780: "วัคซีนโควิด Bivalent ปี 2023 (ล้าสมัย/นอกกรอบคำถาม)",
    2673: "วิธีตรวจ ATK ปี 2023 (สาธิตอุปกรณ์/นอก 19 หัวข้อ)",
    2576: "วัคซีนโควิดเด็กเล็ก ปี 2022 (ล้าสมัย/นอกกรอบคำถาม)",
}

# Explicit topic mapping for relevant missing ติดจอ ฬ จุฬา (id=9)
TC_TOPIC_MAP = {
    2819: ["เบอร์สายด่วน", "โรคไม่ติดต่อเรื้อรัง"],  # Heat Stroke
    1166: ["อวัยวะภายใน", "โรคไม่ติดต่อเรื้อรัง"],  # การปลูกถ่ายไต
    1158: ["ภาวะเสี่ยงที่เกี่ยวกับระบบหายใจ"],  # Care Mask
    1157: ["โรคไม่ติดต่อเรื้อรัง"],  # ต้อหิน
    1154: ["EF 9 ด้าน", "โรคทางจิตใจ"],  # ปัญหาเด็กดื้อ
    1150: ["โรคติดเชื้อ", "ภาวะเสี่ยงที่เกี่ยวกับระบบหายใจ"],  # ป้องกันโคโรนา 2019
    1149: ["โรคไม่ติดต่อเรื้อรัง"],  # อาการสั่นที่ไม่ใช่พาร์กินสัน
    1146: ["อวัยวะภายใน", "ขาดสารอาหาร"],  # ทารกตัวเหลือง
    1125: ["สารอาหารสำคัญ 2 ข้อ", "อวัยวะภายใน"],  # ดื่มน้ำอย่างไรให้สุขภาพดี
    1124: ["EF 9 ด้าน"],  # ปัญหาการได้ยินในเด็กส่งผลต่อพัฒนาการ
    1122: ["อวัยวะภายใน", "โรคไม่ติดต่อเรื้อรัง"],  # Atrial Fibrillation
    1121: ["โรคไม่ติดต่อเรื้อรัง", "แพ้ยา"],  # เวียนศีรษะบ้านหมุน
    1120: ["โรคไม่ติดต่อเรื้อรัง", "RICE"],  # ฝึกมือในผู้ป่วย stroke
    1082: ["ฮอร์โมน", "โรคไม่ติดต่อเรื้อรัง"],  # เบาหวานในสตรีตั้งครรภ์
    1017: ["โรคไม่ติดต่อเรื้อรัง", "โรคทางจิตใจ"],  # ศูนย์ดูแลภาวะสมองเสื่อม
    1010: ["ฮอร์โมน", "โรคไม่ติดต่อเรื้อรัง"],  # เบาหวานกับโควิด-19
    166: ["ฮอร์โมน", "โรคไม่ติดต่อเรื้อรัง"],  # อายุแม่เกิน 35 ปี
    165: ["ขาดสารอาหาร", "สารอาหารสำคัญ 2 ข้อ", "โรคไม่ติดต่อเรื้อรัง"],  # โภชนบำบัดผู้ป่วยโรคไต
    163: ["โรคไม่ติดต่อเรื้อรัง", "โรคทางจิตใจ"],  # โรคอัลไซเมอร์
    141: ["อวัยวะภายใน", "โรคไม่ติดต่อเรื้อรัง"],  # เส้นเลือดขอด
    137: ["RICE", "โรคไม่ติดต่อเรื้อรัง"],  # กระดูกสันหลังเสื่อมทับเส้นประสาท
    135: ["RICE", "กระตุ้นไมเกรน"],  # Office Syndrome
    129: ["ขาดสารอาหาร", "สารอาหารสำคัญ 2 ข้อ", "โรคไม่ติดต่อเรื้อรัง"],  # ลดน้ำหนักแบบคีโต หรือ IF
    127: ["โรคทางเดินอาหาร", "โรคติดเชื้อ"],  # Street Food กับปรสิต
    120: ["อวัยวะภายใน", "โรคไม่ติดต่อเรื้อรัง"],  # บำบัดทดแทนไต
    1163: ["ฮอร์โมน"],  # การมีบุตรยาก
}

UPGRADE_COURSES = {
    3745: ["ขาดสารอาหาร", "สารอาหารสำคัญ 2 ข้อ"],
    1155: ["โรคทางจิตใจ"],
    2807: ["ภาวะเสี่ยงที่เกี่ยวกับระบบหายใจ"],
    3221: ["ภาวะเสี่ยงที่เกี่ยวกับระบบหายใจ"],
    1153: ["โรคไม่ติดต่อเรื้อรัง"],
}


def post_form(url: str, params: dict) -> dict:
    data = urllib.parse.urlencode(params).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"User-Agent": "Mozilla/5.0", "Content-Type": "application/x-www-form-urlencoded"},
    )
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode("utf-8"))


def fetch_all_filter(content_type: int, extra: dict) -> list[dict]:
    items = []
    page = 1
    while True:
        params = {
            "filter": "[]",
            "tag": "[]",
            "sort": "null",
            "keyword": "null",
            "is_tag": "2",
            "limit": "50",
            "page": str(page),
            "type": str(content_type),
        }
        params.update(extra)
        res = post_form("https://core.medumore.org/api/mdcu/getCourseFilter", params)
        got = 0
        for grp in res.get("course_data") or []:
            for c in grp.get("data") or []:
                items.append(c)
                got += 1
        if page >= int(res.get("all_page") or 1) or got == 0:
            break
        page += 1
    return items


def norm_title(s: str) -> str:
    s = re.sub(r"หมอขอแชร์|หมอขอเล่า|ติดจอ\s*ฬ|[^\u0E00-\u0E7Fa-zA-Z0-9]", "", s or "")
    return s.lower()


def probe_vdo(cid: int) -> dict:
    url = f"https://core.medumore.org/api/mdcu/course/vdo/{cid}?include_transcripts=false"
    req = urllib.request.Request(
        url,
        data=b"{}",
        headers={"User-Agent": "Mozilla/5.0", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        eps = body.get("data") or []
        links = []
        dur = 0
        for ep in eps:
            if not isinstance(ep, dict):
                continue
            dur += int(ep.get("duration") or 0)
            for k in ("vdo", "link", "link_2", "link_3"):
                v = (ep.get(k) or "").strip()
                if v and v not in links:
                    links.append(v)
        # Prefer youtube or vimeo; detect source_type from links
        if any("vimeo" in u for u in links):
            # Order vimeo links first, then youtube
            source_type = "vimeo"
        elif any("youtu" in u for u in links):
            source_type = "youtube"
        else:
            source_type = "none"
        return {"cid": cid, "ep_count": len(eps), "duration_sec": dur, "source_type": source_type, "vdo_links": links}
    except Exception as e:
        return {"cid": cid, "ep_count": 0, "duration_sec": 0, "source_type": "error", "vdo_links": [], "error": str(e)}


def extract_tiktok_id(url: str) -> str:
    m = re.search(r"/video/(\d+)", url or "")
    return m.group(1) if m else re.sub(r"\W+", "_", url or "")


def main():
    matches = json.loads(MATCHES_PATH.read_text(encoding="utf-8"))
    m_by_slug = {}
    m_by_norm = {}
    for r in matches:
        sl = (r.get("medumore_slug") or "").strip().lower()
        if sl:
            m_by_slug.setdefault(sl, []).append(r)
        nt = norm_title(r.get("title"))
        if nt:
            m_by_norm.setdefault(nt, []).append(r)

    def match_sheet(title: str, slug: str = ""):
        sl = (slug or "").strip().lower()
        if sl and sl in m_by_slug:
            return m_by_slug[sl]
        nt = norm_title(title)
        if nt and nt in m_by_norm:
            return m_by_norm[nt]
        for k, rows in m_by_norm.items():
            if len(k) >= 10 and len(nt) >= 10 and (k in nt or nt in k):
                return rows
        return []

    c31 = fetch_all_filter(17, {"group_id": "6"})
    c9 = fetch_all_filter(12, {"playlist": "1"})
    c78 = post_form("https://core.medumore.org/api/mdcu/homeCourseItem", {"list_arr": "78", "app_locale": "th"})[
        "homeContent"
    ]["data"]

    print(f"Total Hub items: {len(c31)+len(c9)+len(c78)} (หมอขอเล่า={len(c31)}, ติดจอ ฬ={len(c9)}, หมอขอแชร์={len(c78)})")

    # Probe VDO links for all missing c31/c9 + 5 upgrade courses
    to_probe = set(UPGRADE_COURSES.keys())
    for it in c31 + c9:
        if not match_sheet(it.get("title", ""), str(it.get("slug") or "")):
            to_probe.add(int(it["id"]))

    print(f"Probing VDO API (include_transcripts=false) for {len(to_probe)} courses...")
    vdo_map = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        for res in ex.map(probe_vdo, sorted(to_probe)):
            vdo_map[res["cid"]] = res

    catalog = []
    sync_queue = []

    # Process หมอขอเล่า (31) & ติดจอ ฬ (9)
    for cat_name, items, prefix, topic_map in [
        ("หมอขอเล่า", c31, "hub_mkl", MKL_TOPIC_MAP),
        ("ติดจอ ฬ จุฬา", c9, "hub_tc", TC_TOPIC_MAP),
    ]:
        for it in items:
            cid = int(it["id"])
            slug = str(it.get("slug") or "")
            title = (it.get("title") or "").strip()
            speaker = (it.get("speaker_name") or "").strip()
            url = f"https://www.medumore.org/course/{urllib.parse.quote(slug)}" if slug else ""
            sheet_rows = match_sheet(title, slug)
            in_sheet = len(sheet_rows) > 0
            vdo = vdo_map.get(cid)

            if in_sheet:
                topics = sorted({r["topic"] for r in sheet_rows})
                if cid in UPGRADE_COURSES:
                    for t in UPGRADE_COURSES[cid]:
                        if t not in topics:
                            topics.append(t)
                status = "in_sheet_upgraded" if cid in UPGRADE_COURSES else "in_sheet"
                clip_key = f"hub_upg_{cid}" if cid in UPGRADE_COURSES else None
                reason = ""
                if cid in UPGRADE_COURSES and vdo and vdo.get("vdo_links"):
                    sync_queue.append({
                        "clip_key": clip_key,
                        "hub_category": cat_name,
                        "source_type": vdo["source_type"],
                        "urls": vdo["vdo_links"],
                        "title": title,
                        "speaker": speaker,
                        "topics": topics,
                        "games": sorted({TOPIC_GAME[t] for t in topics}),
                        "course_id": cid,
                        "slug": slug,
                        "medumore_url": url,
                        "duration_sec": vdo.get("duration_sec", 0),
                    })
            else:
                if cid in topic_map:
                    topics = topic_map[cid]
                    status = "in_scope_19_topics"
                    reason = ""
                    clip_key = f"{prefix}_{cid}"
                    if vdo and vdo.get("vdo_links"):
                        sync_queue.append({
                            "clip_key": clip_key,
                            "hub_category": cat_name,
                            "source_type": vdo["source_type"],
                            "urls": vdo["vdo_links"],
                            "title": title,
                            "speaker": speaker,
                            "topics": topics,
                            "games": sorted({TOPIC_GAME[t] for t in topics}),
                            "course_id": cid,
                            "slug": slug,
                            "medumore_url": url,
                            "duration_sec": vdo.get("duration_sec", 0),
                        })
                else:
                    topics = []
                    status = "hub_audited_outside_19_topics"
                    clip_key = None
                    if cid in MKL_EXCLUDE_REASONS:
                        reason = MKL_EXCLUDE_REASONS[cid]
                    else:
                        reason = "ติดจอ ฬ เชิงบริการคลินิก/ประชาสัมพันธ์โรงพยาบาล หรือโควิด-19 ช่วงปี 2020-2022 อยู่นอก 19 หัวข้อแข่ง"

            catalog.append({
                "hub_category": cat_name,
                "id": cid,
                "slug": slug,
                "title": title,
                "speaker": speaker,
                "url": url,
                "in_sheet": in_sheet,
                "sheet_rows": [r["row"] for r in sheet_rows],
                "status": status,
                "topics": topics,
                "clip_key": clip_key,
                "vdo_links": (vdo or {}).get("vdo_links", []),
                "duration_sec": (vdo or {}).get("duration_sec", 0),
                "exclude_reason": reason,
            })

    # Process หมอขอแชร์ (78, TikTok)
    for it in c78:
        tid = int(it["id"])
        title = (it.get("title") or "").strip()
        vlink = (it.get("video_link") or "").strip()
        sheet_rows = match_sheet(title, "")
        in_sheet = len(sheet_rows) > 0
        if in_sheet:
            topics = sorted({r["topic"] for r in sheet_rows})
            status = "in_sheet"
            clip_key = None
        else:
            topics = TIKTOK_TOPIC_MAP[tid]
            status = "in_scope_19_topics"
            clip_key = f"tiktok_{extract_tiktok_id(vlink)}"
            sync_queue.append({
                "clip_key": clip_key,
                "hub_category": "หมอขอแชร์",
                "source_type": "tiktok",
                "urls": [vlink],
                "title": title,
                "speaker": "MDCU MedUMORE (หมอขอแชร์)",
                "topics": topics,
                "games": sorted({TOPIC_GAME[t] for t in topics}),
                "course_id": tid,
                "slug": "",
                "medumore_url": vlink,
                "duration_sec": 0,
            })

        catalog.append({
            "hub_category": "หมอขอแชร์",
            "id": tid,
            "slug": "",
            "title": title,
            "speaker": "MDCU MedUMORE",
            "url": vlink,
            "in_sheet": in_sheet,
            "sheet_rows": [r["row"] for r in sheet_rows],
            "status": status,
            "topics": topics,
            "clip_key": clip_key,
            "vdo_links": [vlink],
            "duration_sec": 0,
            "exclude_reason": "",
        })

    OUT_CATALOG.write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")
    OUT_QUEUE.write_text(json.dumps(sync_queue, ensure_ascii=False, indent=2), encoding="utf-8")

    from collections import Counter
    print("Catalog status counts:", Counter(x["status"] for x in catalog))
    print("Sync queue count:", len(sync_queue), "| by category:", Counter(x["hub_category"] for x in sync_queue))
    print("Sync queue by source_type:", Counter(x["source_type"] for x in sync_queue))


if __name__ == "__main__":
    main()
