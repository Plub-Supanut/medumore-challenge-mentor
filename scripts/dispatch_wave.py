import json
from pathlib import Path

BASE = Path(r"C:\Users\Plubs\Documents\MDCU\medumore-challenge-mentor")
QUEUE = {x["clip_key"]: x for x in json.loads((BASE / "data" / "audio_queue.json").read_text(encoding="utf-8"))}
AUDIO_DIR = BASE / "tmp" / "audio"
GEMINI_DIR = BASE / "transcripts" / "gemini"


def main():
    mp3s = sorted(AUDIO_DIR.glob("*.mp3"))
    done = {p.stem for p in GEMINI_DIR.glob("*.txt") if p.stat().st_size > 300}

    # Cleanup mp3s that are already transcribed
    cleaned = 0
    for p in mp3s:
        if p.stem in done:
            p.unlink()
            cleaned += 1

    ready = [p for p in sorted(AUDIO_DIR.glob("*.mp3")) if p.stem not in done]
    print(f"Transcribed: {len(done)}/{len(QUEUE)} | Cleaned MP3s: {cleaned} | Ready MP3s: {len(ready)}")
    for i in range(0, min(len(ready), 30), 5):
        batch = ready[i:i + 5]
        print(f"\n--- BATCH {i//5 + 1} ---")
        for p in batch:
            k = p.stem
            info = QUEUE.get(k, {})
            topics = ", ".join(info.get("topics", []))
            games = ", ".join(info.get("games", []))
            print(f"* {k} | Title: {info.get('title','')} | Speaker: {info.get('speaker','')} | Topics: {topics} | Games: {games}")


if __name__ == "__main__":
    main()
