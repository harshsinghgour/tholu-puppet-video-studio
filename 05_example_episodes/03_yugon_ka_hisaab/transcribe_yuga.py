import json
import math
import subprocess
from pathlib import Path
import numpy as np
import soundfile as sf
from faster_whisper import WhisperModel

DIR = Path.home() / ".gemini" / "antigravity" / "scratch" / "yugon_ka_hisaab"
DIR.mkdir(parents=True, exist_ok=True)
MP3 = Path.home() / "Downloads" / "your_voiceover.mp3"
WAV = DIR / "vo_yuga.wav"
OUT = DIR / "vo_words.json"

subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(MP3), "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(WAV)], check=True)
data, sr = sf.read(WAV)
dur = len(data) / float(sr)
print(f"DURATION={dur:.3f}s")

# Print RMS speech pauses across entire clip so we never miss a single breath gap!
mono = data.mean(axis=1)
win = int(sr * 0.03)
n_f = len(mono) // win
rms = np.array([math.sqrt(float(np.mean(mono[k * win:(k + 1) * win] ** 2)) + 1e-12) for k in range(n_f)])
thr = np.percentile(rms, 90) * 0.08
silent = rms < thr
pauses = []
st = None
for k, is_s in enumerate(silent):
    tt = k * 0.03
    if is_s and st is None:
        st = tt
    elif not is_s and st is not None:
        if tt - st >= 0.22:
            pauses.append((round(st, 2), round(tt, 2), round(tt - st, 2)))
        st = None
print("MAJOR SPEECH PAUSES:")
for p in pauses:
    print(f"  silence {p[0]:5.2f} -> {p[1]:5.2f} ({p[2]:.2f}s)")

raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(WAV), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"])
audio = np.frombuffer(raw, dtype=np.float32)

m = WhisperModel("small", device="cpu", compute_type="int8")
segs, _ = m.transcribe(audio, language="hi", condition_on_previous_text=False, word_timestamps=True)
out = []
for s in segs:
    out.append({
        "start": round(s.start, 3),
        "end": round(s.end, 3),
        "text": s.text.strip(),
        "words": [{"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)} for w in (s.words or [])],
    })

OUT.write_text(json.dumps({"duration": round(dur, 3), "pauses": pauses, "segments": out}, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"SEGMENTS={len(out)}")
for s in out:
    print(f"  [{s['start']:6.2f} -> {s['end']:6.2f}] {s['text']}")
