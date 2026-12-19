import json
import subprocess
from pathlib import Path
import numpy as np
from faster_whisper import WhisperModel

DIR = Path.home() / ".gemini" / "antigravity" / "scratch" / "trishul_rahasya"
WAV = DIR / "vo_trishul.wav"
raw = subprocess.check_output(
    ["ffmpeg", "-v", "error", "-ss", "12.5", "-t", "32.5", "-i", str(WAV), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"]
)
audio = np.frombuffer(raw, dtype=np.float32)
m = WhisperModel("small", device="cpu", compute_type="int8")
segs, _ = m.transcribe(audio, language="hi", condition_on_previous_text=False, word_timestamps=True)
res = []
for s in segs:
    res.append({
        "start": round(s.start + 12.5, 3),
        "end": round(s.end + 12.5, 3),
        "text": s.text.strip(),
        "words": [{"w": w.word.strip(), "s": round(w.start + 12.5, 3), "e": round(w.end + 12.5, 3)} for w in (s.words or [])],
    })
(DIR / "vo_mid.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
for s in res:
    print(f"  [{s['start']:6.2f} -> {s['end']:6.2f}] {s['text']}")

# Also print exact word timestamps of the 56.66 -> 69.22 segment from vo_words.json
full = json.loads((DIR / "vo_words.json").read_text(encoding="utf-8"))
print("\n--- LONG SEGMENT WORDS ---")
for s in full["segments"]:
    if s["start"] >= 55.0:
        for w in s["words"]:
            print(f"  {w['s']:6.2f}-{w['e']:6.2f}: {w['w']}")
