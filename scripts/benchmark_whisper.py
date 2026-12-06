import shutil
import subprocess
import time
from pathlib import Path
from faster_whisper import WhisperModel

GDRIVE = shutil.which("gdrive") or "gdrive"
FFMPEG = shutil.which("ffmpeg") or "ffmpeg"
BASE = Path(r"C:\Users\Plubs\Documents\MDCU\medumore-challenge-mentor")
TMP = BASE / "tmp"
FID = "1RlBDyyYvYADMN5KmUVBgyi8hlL6KDOBW"
MP4 = TMP / f"{FID}.mp4"
WAV = TMP / f"{FID}.wav"

if not MP4.exists() and not WAV.exists():
    print("Downloading sample MP4...")
    subprocess.run([GDRIVE, "readonly", "download", FID, "--out", str(MP4)], check=True)

if not WAV.exists():
    print("Converting to 16kHz mono WAV...")
    subprocess.run([FFMPEG, "-y", "-i", str(MP4), "-vn", "-ac", "1", "-ar", "16000", str(WAV)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if MP4.exists():
        MP4.unlink()

for model_name in ["small", "medium"]:
    t0 = time.time()
    model = WhisperModel(model_name, device="cpu", compute_type="int8")
    t_load = time.time() - t0
    t1 = time.time()
    segments, info = model.transcribe(str(WAV), language="th", vad_filter=True, beam_size=1)
    text_parts = [s.text.strip() for s in segments if s.text.strip()]
    elapsed = time.time() - t1
    dur = info.duration or 1.0
    print(f"=== MODEL={model_name} | load={t_load:.1f}s | audio={dur:.1f}s | transcribe={elapsed:.1f}s | RTF={elapsed/dur:.2f}x ===")
    print(" ".join(text_parts)[:600])
    print()

if WAV.exists():
    WAV.unlink()
