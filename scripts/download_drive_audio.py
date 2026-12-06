import concurrent.futures
import json
import random
import shutil
import subprocess
import threading
import time
from pathlib import Path

BASE = Path(r"C:\Users\Plubs\Documents\MDCU\medumore-challenge-mentor")
QUEUE_PATH = BASE / "data" / "audio_queue.json"
TMP = BASE / "tmp"
AUDIO_DIR = TMP / "audio"
GEMINI_DIR = BASE / "transcripts" / "gemini"
GDRIVE = shutil.which("gdrive") or "gdrive"
FFMPEG = shutil.which("ffmpeg") or "ffmpeg"
LOCK = threading.Lock()


def download_with_backoff(drive_id: str, out_mp4: Path) -> bool:
    for attempt in range(5):
        p = subprocess.run(
            [GDRIVE, "readonly", "download", drive_id, "--out", str(out_mp4)],
            capture_output=True, text=True, encoding="utf-8", errors="replace"
        )
        if p.returncode == 0 and out_mp4.exists() and out_mp4.stat().st_size > 1024:
            return True
        err = (p.stderr or "") + (p.stdout or "")
        if "RATE_LIMIT_EXCEEDED" in err or "403" in err or "429" in err:
            wait = 20 * (2 ** attempt)
            with LOCK:
                print(f"  Rate limit on {drive_id}, sleeping {wait}s...", flush=True)
            time.sleep(wait)
        else:
            with LOCK:
                print(f"  Error downloading {drive_id}: {err[:250]}", flush=True)
            return False
    return False


SKIP_STALLED_2021 = {
    "1Vp9JV3byzd4hOmP1R77o6SvsvVvjsVWk",
    "1b8Xp-WsPZBdAAtoVitlvK9vpgj1E19tP",
    "1lo8m6don-b6kcJjARGTwE7WipanaPjs2",
    "19OW4P5RMMM5RDX6wOQdq0qjQhtannrP9",
}


def process_one(item: dict) -> tuple[str, dict | None]:
    key = item["clip_key"]
    did = item["drive_id"]
    if did in SKIP_STALLED_2021:
        return "fail", {**item, "error": "stalled_or_404_old_2021_drive_id"}
    txt_path = GEMINI_DIR / f"{key}.txt"
    mp3_path = AUDIO_DIR / f"{key}.mp3"
    if (txt_path.exists() and txt_path.stat().st_size > 300) or (mp3_path.exists() and mp3_path.stat().st_size > 10000):
        return "skipped", None

    time.sleep(random.uniform(0.3, 1.2))
    mp4_path = TMP / f"{did}.mp4"
    if mp4_path.exists():
        mp4_path.unlink(missing_ok=True)

    if not download_with_backoff(did, mp4_path):
        mp4_path.unlink(missing_ok=True)
        return "fail", item

    conv = subprocess.run(
        [FFMPEG, "-y", "-i", str(mp4_path), "-vn", "-ac", "1", "-ar", "16000", "-b:a", "24k", str(mp3_path)],
        capture_output=True, text=True, encoding="utf-8", errors="replace"
    )
    mp4_path.unlink(missing_ok=True)

    if conv.returncode == 0 and mp3_path.exists() and mp3_path.stat().st_size > 10000:
        with LOCK:
            print(f"  OK {key} ({mp3_path.stat().st_size} B) - {item['title'][:36]}", flush=True)
        return "ok", None

    mp3_path.unlink(missing_ok=True)
    return "fail", item


def main():
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    queue = json.loads(QUEUE_PATH.read_text(encoding="utf-8"))
    drive_items = [x for x in queue if x["source_type"] == "drive"]
    print(f"Parallel Drive queue: {len(drive_items)} clips (3 workers)", flush=True)

    ok, skipped, failed = 0, 0, []
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as ex:
        for status, err_item in ex.map(process_one, drive_items):
            if status == "ok":
                ok += 1
                time.sleep(4.0)
            elif status == "skipped":
                skipped += 1
            else:
                failed.append(err_item)
                time.sleep(4.0)

    (BASE / "data" / "drive_failures.json").write_text(json.dumps(failed, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Drive audio done: {ok} converted, {skipped} skipped, {len(failed)} failed", flush=True)


if __name__ == "__main__":
    main()
