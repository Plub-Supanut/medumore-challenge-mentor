import json
import time
from pathlib import Path
from youtube_transcript_api import YouTubeTranscriptApi

BASE = Path(r"C:\Users\Plubs\Documents\MDCU\medumore-challenge-mentor")
MATCHES = BASE / "data" / "matches.json"
OUT_DIR = BASE / "transcripts" / "youtube"


def main():
    rows = json.loads(MATCHES.read_text(encoding="utf-8"))
    meta = {}
    for r in rows:
        yid = r.get("youtube_id")
        if yid and yid not in meta:
            meta[yid] = {
                "youtube_id": yid,
                "url": r["video_url"],
                "title": r["title"],
                "speaker": r["speaker"],
                "topic": r["topic"],
                "game": r["game"],
            }

    api = YouTubeTranscriptApi()
    missing = []
    ok = 0
    for yid, info in meta.items():
        txt_path = OUT_DIR / f"{yid}.txt"
        json_path = OUT_DIR / f"{yid}.json"
        if txt_path.exists() and json_path.exists():
            ok += 1
            continue
        try:
            transcript = api.fetch(yid, languages=["th", "en"])
            snippets = [
                {"text": s.text, "start": s.start, "duration": s.duration}
                for s in transcript
            ]
            full_text = "\n".join(s["text"].strip() for s in snippets if s["text"].strip())
            payload = {
                **info,
                "language_code": getattr(transcript, "language_code", None),
                "is_generated": getattr(transcript, "is_generated", None),
                "snippets": snippets,
            }
            json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
            header = f"# {info['title']}\n# Speaker: {info['speaker']} | Topic: {info['topic']} | YouTube: {yid}\n\n"
            txt_path.write_text(header + full_text, encoding="utf-8")
            ok += 1
            time.sleep(0.3)
        except Exception as e:
            missing.append({**info, "error": str(e)})
            print(f"MISSING {yid} ({info['title'][:40]}): {e}")

    (BASE / "data" / "yt_missing.json").write_text(json.dumps(missing, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"YouTube transcripts: {ok}/{len(meta)} OK, {len(missing)} missing")


if __name__ == "__main__":
    main()
