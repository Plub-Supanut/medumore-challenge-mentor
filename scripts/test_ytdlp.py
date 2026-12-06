import shutil
import subprocess
from pathlib import Path

BASE = Path(r"C:\Users\Plubs\Documents\MDCU\medumore-challenge-mentor")
TMP = BASE / "tmp" / "test"
TMP.mkdir(parents=True, exist_ok=True)
YTDLP = shutil.which("yt-dlp") or "yt-dlp"
FFMPEG = shutil.which("ffmpeg") or "ffmpeg"


def test_dl(name: str, urls: list[str], referer: str | None = None):
    for u in urls:
        out_tmpl = str(TMP / f"{name}.%(ext)s")
        cmd = [YTDLP, "-f", "bestaudio/best", "-x", "--audio-format", "mp3", "--no-playlist", "-o", out_tmpl]
        if referer:
            cmd += ["--referer", referer]
        cmd.append(u)
        print(f"Testing {name}: {u}")
        p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        mp3 = TMP / f"{name}.mp3"
        if p.returncode == 0 and mp3.exists():
            small = TMP / f"{name}_24k.mp3"
            subprocess.run([FFMPEG, "-y", "-i", str(mp3), "-vn", "-ac", "1", "-ar", "16000", "-b:a", "24k", str(small)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            mp3.unlink()
            print(f"  SUCCESS {name}: {small.stat().st_size} bytes")
            small.unlink()
            return True
        else:
            print(f"  FAIL {u} (rc={p.returncode}): {p.stderr[-400:]}")
    return False


ok_vim = test_dl("test_vimeo", ["https://vimeo.com/1228675487", "https://vimeo.com/1194280722"], referer="https://www.medumore.org/")
ok_yt = test_dl("test_yt", ["https://www.youtube.com/watch?v=ZVdp4prlcjo"])
print(f"Summary: vimeo={ok_vim}, youtube={ok_yt}")
