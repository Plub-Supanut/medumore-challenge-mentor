import concurrent.futures
import json
import random
import re
import shutil
import subprocess
import threading
import time
from pathlib import Path

BASE = Path(r"C:\Users\Plubs\Documents\MDCU\medumore-challenge-mentor")
QUEUE_PATH = BASE / "data" / "hub_sync_queue.json"
TMP = BASE / "tmp" / "hub_dl"
AUDIO_DIR = BASE / "tmp" / "audio"
GEMINI_DIR = BASE / "transcripts" / "gemini"
YTDLP = shutil.which("yt-dlp") or "yt-dlp"
FFMPEG = shutil.which("ffmpeg") or "ffmpeg"
LOCK = threading.Lock()


def to_vimeo_player(url: str) -> str:
    m = re.search(r"vimeo\.com/(?:video/)?(\d+)", url)
    if m:
        return f"https://player.vimeo.com/video/{m.group(1)}"
    return url


def download_one(item: dict) -> tuple[str, dict | None]:
    key = item["clip_key"]
    mp3_out = AUDIO_DIR / f"{key}.mp3"
    txt_out = GEMINI_DIR / f"{key}.txt"
    if (txt_out.exists() and txt_out.stat().st_size > 300) or (mp3_out.exists() and mp3_out.stat().st_size > 5000):
        return "skipped", None

    time.sleep(random.uniform(0.15, 0.6))
    urls = item.get("urls") or []
    last_err = ""

    # Try Vimeo links first if any, or iterate all URLs
    ordered_urls = sorted(urls, key=lambda x: (0 if "vimeo" in x else 1))
    for raw_u in ordered_urls:
        is_vimeo = "vimeo" in raw_u
        u = to_vimeo_player(raw_u) if is_vimeo else raw_u
        raw_mp3 = TMP / f"{key}.mp3"
        for leftover in TMP.glob(f"{key}.*"):
            leftover.unlink(missing_ok=True)

        cmd = [
            YTDLP,
            "-f", "bestaudio/best",
            "-x", "--audio-format", "mp3",
            "-N", "6",
            "--no-playlist",
            "--quiet", "--no-warnings",
            "-o", str(TMP / f"{key}.%(ext)s"),
        ]
        if is_vimeo:
            cmd += ["--referer", "https://www.medumore.org/"]
        cmd.append(u)

        p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if p.returncode == 0 and raw_mp3.exists() and raw_mp3.stat().st_size > 5000:
            conv = subprocess.run(
                [FFMPEG, "-y", "-i", str(raw_mp3), "-vn", "-ac", "1", "-ar", "16000", "-b:a", "24k", str(mp3_out)],
                capture_output=True, text=True, encoding="utf-8", errors="replace",
            )
            if raw_mp3.exists():
                raw_mp3.unlink()
            if conv.returncode == 0 and mp3_out.exists() and mp3_out.stat().st_size > 5000:
                with LOCK:
                    print(f"  OK {key} ({mp3_out.stat().st_size} B) - {item['title'][:36]}", flush=True)
                return "ok", None
            last_err = f"ffmpeg failed: {conv.stderr[-200:]}"
        else:
            last_err = f"{u} rc={p.returncode}: {(p.stderr or p.stdout)[-220:]}"
            for leftover in TMP.glob(f"{key}.*"):
                leftover.unlink(missing_ok=True)

    with LOCK:
        print(f"  FAIL {key}: {last_err[:140]}", flush=True)
    return "fail", {**item, "error": last_err}


def main():
    TMP.mkdir(parents=True, exist_ok=True)
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    items = json.loads(QUEUE_PATH.read_text(encoding="utf-8"))
    print(f"Parallel Hub audio queue: {len(items)} clips (5 workers, -N 6)", flush=True)

    ok, skipped, failed = 0, 0, []
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
        for status, err_item in ex.map(download_one, items):
            if status == "ok":
                ok += 1
            elif status == "skipped":
                skipped += 1
            else:
                failed.append(err_item)

    (BASE / "data" / "hub_download_failures.json").write_text(
        json.dumps(failed, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Hub audio done: {ok} converted, {skipped} skipped, {len(failed)} failed", flush=True)


if __name__ == "__main__":
    main()
