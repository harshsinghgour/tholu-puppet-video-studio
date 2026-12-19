#!/usr/bin/env python3
"""
analyze_reference.py - study ANY reference reel before recreating its style.

Outputs (in <out_dir>):
  meta.json            resolution, fps, duration, loudness, tempo, beat grid, scene cuts
  sheet_XX.jpg         timestamped contact sheets (2 fps) -> LOOK at these with your vision
  scene_XX_<t>.png     one full-res keyframe from the middle of every detected shot
  audio.wav            mono 22.05 kHz audio (for beat / lyric timing work)
  edl_skeleton.json    a starter EDL (compose_puppet_reel.py format) with the detected
                       shot boundaries, ready for you to fill in src / lyrics / transitions

Usage:  python analyze_reference.py reference.mp4 [out_dir] [--scene 0.2] [--fps 2]
Needs ffmpeg/ffprobe; librosa optional (tempo + beats).
"""
import json, re, subprocess, sys, argparse
from pathlib import Path

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("out", nargs="?", default=None)
    ap.add_argument("--scene", type=float, default=0.2, help="ffmpeg scene-change threshold")
    ap.add_argument("--fps", type=float, default=2, help="contact sheet sampling rate")
    a = ap.parse_args()
    v = Path(a.video).resolve()
    out = Path(a.out or (v.parent / (v.stem + "_analysis"))).resolve()
    out.mkdir(parents=True, exist_ok=True)

    pr = json.loads(run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(v)]).stdout)
    vs = next(s for s in pr["streams"] if s["codec_type"] == "video")
    dur = float(pr["format"]["duration"])
    num, den = vs["r_frame_rate"].split("/")
    meta = {"file": str(v), "width": vs["width"], "height": vs["height"],
            "fps": round(float(num) / float(den), 3), "duration": round(dur, 3),
            "has_audio": any(s["codec_type"] == "audio" for s in pr["streams"])}

    # scene cuts
    r = run(["ffmpeg", "-hide_banner", "-i", str(v), "-vf", f"select='gt(scene,{a.scene})',showinfo", "-an", "-f", "null", "-"])
    cuts = [round(float(x), 3) for x in re.findall(r"pts_time:\s*([\d.]+)", r.stderr)]
    # fades to black/dark are not 'cuts' - detect them too
    r2 = run(["ffmpeg", "-hide_banner", "-i", str(v), "-vf", "blackdetect=d=0.1:pic_th=0.80:pix_th=0.18", "-an", "-f", "null", "-"])
    darks = [(float(s), float(e)) for s, e in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", r2.stderr)]
    meta["scene_cuts"] = cuts
    meta["dark_dips"] = darks

    # contact sheets
    font = "C\\:/Windows/Fonts/arial.ttf" if Path("C:/Windows/Fonts/arial.ttf").exists() else ""
    dt = f"drawtext=fontfile='{font}':text='%{{pts\\:hms}}':x=5:y=5:fontsize=18:fontcolor=yellow:box=1:boxcolor=black," if font else ""
    run(["ffmpeg", "-v", "error", "-y", "-i", str(v), "-vf", f"fps={a.fps},scale=240:-1,{dt}tile=6x4", str(out / "sheet_%02d.jpg")])

    # one keyframe per shot
    # short dark dips (< 1 s) are dip-to-dark transitions -> treat their midpoint as a boundary.
    # NOTE: wipes (e.g. tree-of-life disc) are gradual and may be missed: check the contact sheets.
    dip_mids = [round((s + e) / 2, 3) for s, e in darks if e - s < 1.0]
    meta["transition_boundaries_from_dips"] = dip_mids
    allb = sorted(set(cuts + dip_mids))
    merged = []
    for b in allb:
        if not merged or b - merged[-1] > 0.4:
            merged.append(b)
    bounds = [0.0] + merged + [dur]
    shots = []
    for k in range(len(bounds) - 1):
        s, e = bounds[k], bounds[k + 1]
        if e - s < 0.15:
            continue
        mid = (s + e) / 2
        name = f"scene_{k:02d}_{mid:06.2f}.png"
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(mid), "-i", str(v), "-frames:v", "1", "-update", "1", str(out / name)])
        shots.append({"start": round(s, 3), "end": round(e, 3), "keyframe": name})
    meta["shots"] = shots

    # audio
    if meta["has_audio"]:
        run(["ffmpeg", "-v", "error", "-y", "-i", str(v), "-vn", "-ac", "1", "-ar", "22050", str(out / "audio.wav")])
        lr = run(["ffmpeg", "-hide_banner", "-i", str(v), "-af", "ebur128=framelog=quiet", "-vn", "-f", "null", "-"]).stderr
        m = re.search(r"I:\s*(-?[\d.]+) LUFS", lr)
        meta["integrated_lufs"] = float(m.group(1)) if m else None
        try:
            import librosa, numpy as np
            y, sr = librosa.load(str(out / "audio.wav"), sr=None)
            tempo, b = librosa.beat.beat_track(y=y, sr=sr)
            beats = librosa.frames_to_time(b, sr=sr)
            meta["tempo_bpm"] = round(float(np.atleast_1d(tempo)[0]), 1)
            meta["beats"] = [round(float(x), 3) for x in beats]
            h, p = librosa.effects.hpss(y)
            meta["harmonic_to_percussive"] = round(float((h ** 2).sum() / max(1e-9, (p ** 2).sum())), 2)
            # cut-on-beat check
            if len(beats):
                meta["cut_offbeat_s"] = [round(float(min(abs(beats - c))), 3) for c in cuts]
        except Exception as ex:
            meta["librosa"] = f"unavailable ({ex.__class__.__name__}) - pip install librosa for tempo/beats"

    (out / "meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")

    skel = {"output": "my_reel.mp4", "width": 1080, "height": 1920, "fps": 30,
            "audio": "song.mp3", "audio_start": 0, "snap_to_beats": True,
            "shots": [{"src": f"shots/{k+1:02d}.png", "start": s["start"], "end": s["end"],
                       "motion": "breathe", "overlays": [], "transition_in": "cut",
                       "_ref_keyframe": s["keyframe"]} for k, s in enumerate(shots)],
            "lyrics": [{"start": 0, "end": 4, "text": "first lyric line\\Nsecond line"}]}
    (out / "edl_skeleton.json").write_text(json.dumps(skel, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: meta[k] for k in meta if k not in ("beats",)}, indent=1, ensure_ascii=False)[:3000])
    print("\nanalysis ->", out, "\nNEXT: open sheet_*.jpg and scene_*.png with your image viewer / vision and write the shot list.")

if __name__ == "__main__":
    main()
