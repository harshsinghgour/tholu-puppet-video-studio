import json
import subprocess
from pathlib import Path
import numpy as np
import soundfile as sf
from faster_whisper import WhisperModel

DIR = Path.home() / ".gemini" / "antigravity" / "scratch" / "trishul_rahasya"
WAV = DIR / "vo_trishul.wav"
OUT = DIR / "vo_words.json"

data, sr = sf.read(WAV)
dur = len(data) / float(sr)
print(f"DURATION={dur:.3f}s")

raw = subprocess.check_output(
    ["ffmpeg", "-v", "error", "-i", str(WAV), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"]
)
audio = np.frombuffer(raw, dtype=np.float32)

m = WhisperModel("small", device="cpu", compute_type="int8")
segs, _ = m.transcribe(audio, language="hi", word_timestamps=True)
out = []
for s in segs:
    out.append({
        "start": round(s.start, 3),
        "end": round(s.end, 3),
        "text": s.text.strip(),
        "words": [{"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)} for w in (s.words or [])],
    })

OUT.write_text(json.dumps({"duration": round(dur, 3), "segments": out}, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"SEGMENTS={len(out)}")
for s in out:
    print(f"  [{s['start']:6.2f} -> {s['end']:6.2f}] {s['text']}")
