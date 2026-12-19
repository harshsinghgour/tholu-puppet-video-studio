#!/usr/bin/env python3
"""
Tholu Puppet Reel Studio — Unified Production CLI
Subcommands:
  transcribe      Convert MP3 -> 48kHz WAV, detect RMS speech pauses, run faster-whisper
  mix-bgm         Synthesize devotional/shaiva/cosmic BGM + temple bells, sidechain-duck under VO
  compose-covers  Render HarfBuzz 3D metallic gold Devanagari typography onto Nano Banana 9:16 & 16:9 art
  verify-mp4      Verify ffmpeg streams and extract live MP4 frames for visual QA
"""
import argparse
import json
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter
from scipy.signal import butter, filtfilt

FONT_DIR = Path.home() / ".gemini" / "config" / "skills" / "puppet-bhajan-reel" / "resources" / "fonts"
DOWNLOADS = Path.home() / "Downloads"


# ==============================================================================
# 1. TRANSCRIBE + RMS PAUSE DETECTOR (WINDOWS PYAV-SAFE!)
# ==============================================================================
def cmd_transcribe(args):
    from faster_whisper import WhisperModel

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    wav = out_dir / "vo.wav"
    out_json = out_dir / "vo_words.json"

    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(args.mp3), "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(wav)],
        check=True,
    )
    data, sr = sf.read(wav)
    dur = len(data) / float(sr)

    # RMS silence pause detection (centisecond-accurate fallback if Whisper drops a phrase)
    mono = data.mean(axis=1) if data.ndim > 1 else data
    win = int(sr * 0.03)
    n_f = len(mono) // win
    rms = np.array([math.sqrt(float(np.mean(mono[k * win:(k + 1) * win] ** 2)) + 1e-12) for k in range(n_f)])
    thr = np.percentile(rms, 90) * 0.08
    silent = rms < thr
    pauses, st = [], None
    for k, is_s in enumerate(silent):
        tt = k * 0.03
        if is_s and st is None:
            st = tt
        elif not is_s and st is not None:
            if tt - st >= 0.20:
                pauses.append({"start": round(st, 2), "end": round(tt, 2), "dur": round(tt - st, 2)})
            st = None

    raw = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(wav), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"]
    )
    audio = np.frombuffer(raw, dtype=np.float32)

    model = WhisperModel(args.model, device="cpu", compute_type="int8")
    segs, _ = model.transcribe(audio, language=args.language, condition_on_previous_text=False, word_timestamps=True)
    out_segs = []
    for s in segs:
        out_segs.append({
            "start": round(s.start, 3),
            "end": round(s.end, 3),
            "text": s.text.strip(),
            "words": [{"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)} for w in (s.words or [])],
        })

    payload = {"duration": round(dur, 3), "wav": str(wav), "pauses": pauses, "segments": out_segs}
    out_json.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"SUCCESS: duration={dur:.3f}s | segments={len(out_segs)} | pauses={len(pauses)} -> {out_json}")


# ==============================================================================
# 2. PROCEDURAL RAGA BGM SYNTH + SMOOTH RMS SIDECHAIN DUCKING
# ==============================================================================
def cmd_mix_bgm(args):
    vo, sr = sf.read(args.wav)
    if vo.ndim == 1:
        vo = np.stack([vo, vo], axis=1)
    n_samples = len(vo)
    dur = n_samples / float(sr)
    t = np.arange(n_samples, dtype=np.float64) / float(sr)
    L = np.zeros(n_samples, dtype=np.float64)
    R = np.zeros(n_samples, dtype=np.float64)

    raga = args.raga
    if raga == "shaiva":
        drone_hz = [(73.42, 0.34, 0.12), (110.0, 0.22, -0.15), (146.83, 0.20, 0.18), (220.0, 0.11, -0.11)]
        scale = [293.66, 311.13, 349.23, 440.00, 466.16, 587.33]
        bell_f, pulse_dt, pulse_type = 587.33, 0.48, "damaru"
    elif raga == "cosmic":
        drone_hz = [(69.30, 0.34, 0.14), (103.83, 0.22, -0.12), (138.59, 0.20, 0.16), (207.65, 0.11, -0.10)]
        scale = [277.18, 311.13, 329.63, 415.30, 440.00, 554.37]
        bell_f, pulse_dt, pulse_type = 554.37, 0.75, "clock"
    else:  # devotional (warm D-major Bansuri + Tanpura)
        drone_hz = [(73.42, 0.32, 0.10), (110.0, 0.22, -0.12), (146.83, 0.20, 0.14), (220.0, 0.10, -0.09)]
        scale = [293.66, 329.63, 369.99, 440.00, 493.88, 587.33]
        bell_f, pulse_dt, pulse_type = 587.33, 0.62, "manjira"

    # Tanpura Drone
    drone = np.zeros(n_samples, dtype=np.float64)
    for freq, amp, det in drone_hz:
        lfo = 0.78 + 0.22 * np.sin(2 * np.pi * (0.13 + abs(det) * 0.45) * t)
        drone += amp * lfo * (
            0.66 * np.sin(2 * np.pi * freq * t)
            + 0.24 * np.sin(2 * np.pi * (2 * freq + det) * t)
            + 0.10 * np.sin(2 * np.pi * (3 * freq) * t)
        )
    b, a = butter(2, 650.0 / (sr * 0.5), btype="low")
    drone = filtfilt(b, a, drone)
    L += drone * 0.42
    R += drone * 0.40

    # Soaring Devotional Bansuri Melody
    flute = np.zeros(n_samples, dtype=np.float64)
    pattern = [0, 2, 3, 2, 1, 0, 3, 4, 5, 3, 2, 3, 5, 4, 3, 0]
    cur, idx = 0.35, 0
    while cur < dur - 2.0:
        nd = min(4.2, dur - cur - 0.5)
        f0 = scale[pattern[idx % len(pattern)]]
        i0, i1 = int(cur * sr), min(n_samples, int((cur + nd) * sr))
        nt = np.arange(i1 - i0, dtype=np.float64) / float(sr)
        u = nt / max(0.05, nd)
        env = np.sin(np.pi * np.clip(u, 0, 1)) ** 1.15
        vib = 1.0 + 0.006 * np.sin(2 * np.pi * 5.1 * nt) * np.clip(u * 3.0, 0, 1)
        ph = 2 * np.pi * np.cumsum(f0 * vib) / float(sr)
        flute[i0:i1] += (0.72 * np.sin(ph) + 0.20 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)) * env * 0.23
        cur += nd + 0.35
        idx += 1
    bf, af = butter(2, [220.0 / (sr * 0.5), 2350.0 / (sr * 0.5)], btype="band")
    flute = filtfilt(bf, af, flute)
    L += flute * 0.88
    R += flute * 1.04

    # Subtle Percussion Pulse
    perc = np.zeros(n_samples, dtype=np.float64)
    bt = 0.5
    while bt < dur - 1.5:
        i0 = int(bt * sr)
        ln = int(0.13 * sr)
        if i0 + ln < n_samples:
            dt_a = np.arange(ln, dtype=np.float64) / float(sr)
            if pulse_type == "damaru":
                ph = 2 * np.pi * np.cumsum(185.0 * np.exp(-dt_a * 14.0) + 118.0) / float(sr)
                perc[i0:i0 + ln] += np.sin(ph) * np.exp(-dt_a * 26.0) * 0.11
            elif pulse_type == "clock":
                perc[i0:i0 + ln] += (0.7 * np.sin(2 * np.pi * 112.0 * dt_a) * np.exp(-dt_a * 28.0)
                                     + 0.3 * np.sin(2 * np.pi * 1661.2 * dt_a) * np.exp(-dt_a * 42.0)) * 0.10
            else:
                perc[i0:i0 + ln] += np.sin(2 * np.pi * 2350.0 * dt_a) * np.exp(-dt_a * 32.0) * 0.06
        bt += pulse_dt
    L += perc * 0.90
    R += perc * 0.90

    # Sacred Temple Bell Swells
    bells = [float(x.strip()) for x in args.bells.split(",") if x.strip()]
    for bt in bells:
        if 0 <= bt < dur:
            i0 = int(bt * sr)
            ln = min(n_samples - i0, int(4.2 * sr))
            dt_a = np.arange(ln, dtype=np.float64) / float(sr)
            bell = (
                0.55 * np.sin(2 * np.pi * bell_f * dt_a) * np.exp(-dt_a * 1.15)
                + 0.30 * np.sin(2 * np.pi * (bell_f * 2.005) * dt_a) * np.exp(-dt_a * 1.85)
                + 0.15 * np.sin(2 * np.pi * (bell_f * 3.005) * dt_a) * np.exp(-dt_a * 2.8)
            ) * 0.24
            L[i0:i0 + ln] += bell
            R[i0:i0 + ln] += bell * 0.94

    bgm = np.stack([L, R], axis=1)
    vo_mono = vo.mean(axis=1)
    be, ae = butter(2, 4.5 / (sr * 0.5), btype="low")
    env = np.clip(filtfilt(be, ae, np.abs(vo_mono)), 0.0, 1.0)
    env_n = env / max(1e-5, np.percentile(env, 95))
    duck = 0.58 - 0.34 * np.clip(env_n, 0.0, 1.0)

    mix = vo * 0.96 + bgm * duck[:, None] * 0.44
    peak = float(np.max(np.abs(mix)))
    if peak > 0.88:
        mix *= 0.88 / peak
    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    sf.write(out_p, mix.astype(np.float32), sr)
    print(f"SUCCESS: Mixed {raga} BGM ({dur:.3f}s, peak={np.max(np.abs(mix)):.3f}) -> {out_p}")


# ==============================================================================
# 3. HARFBUZZ 3D METALLIC GOLD DEVANAGARI COVER & THUMBNAIL COMPOSITOR
# ==============================================================================
def _render_libass_mask(text: str, W: int, H: int, font_size: int, cx: int, cy: int) -> np.ndarray:
    """CRITICAL: Spacing=0 and Bold=-1 preserves 100% HarfBuzz Devanagari shaping (ZERO dotted circles!)."""
    work = Path(tempfile.mkdtemp(prefix="tholu_mask_"))
    try:
        for f in FONT_DIR.iterdir():
            shutil.copy(f, work / f.name)
        ass_str = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Mask,Noto Sans Devanagari,{font_size},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,5,10,10,10,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:00:01.00,Mask,,0,0,0,,{{\\an5\\pos({cx},{cy})}}{text}
"""
        (work / "mask.ass").write_text(ass_str, encoding="utf-8")
        out_png = work / "mask.png"
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=black:s={W}x{H}:d=0.1",
             "-vf", "ass=mask.ass:fontsdir=.", "-frames:v", "1", str(out_png)],
            cwd=str(work), check=True,
        )
        return np.array(Image.open(out_png).convert("L"), dtype=np.float32) / 255.0
    finally:
        shutil.rmtree(work, ignore_errors=True)


def _composite_text(
    canvas: Image.Image, text: str, font_size: int, cx: int, cy: int,
    fill_top, fill_mid, fill_bot, stroke_px=8, stroke_col=(20, 8, 2),
    glow_col=(255, 165, 30), glow_strength=0.55, shadow_offset=(0, 10), shadow_blur=16, pill=None,
) -> Image.Image:
    W, H = canvas.size
    mask = _render_libass_mask(text, W, H, font_size, cx, cy)
    ys, xs = np.where(mask > 0.15)
    if len(ys) == 0:
        return canvas
    y0, y1, x0, x1 = int(ys.min()), int(ys.max()), int(xs.min()), int(xs.max())

    if pill is not None:
        px, py, rad = pill.get("pad_x", 44), pill.get("pad_y", 14), pill.get("radius", 24)
        box = [x0 - px, y0 - py, x1 + px, y1 + py]
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([box[0], box[1] + 8, box[2], box[3] + 8], radius=rad, fill=(0, 0, 0, 190))
        canvas = Image.alpha_composite(canvas, sh.filter(ImageFilter.GaussianBlur(14)))

        pm = Image.new("L", (W, H), 0)
        ImageDraw.Draw(pm).rounded_rectangle(box, radius=rad, fill=255)
        grad = np.zeros((H, W, 4), dtype=np.uint8)
        ph = max(1, box[3] - box[1])
        ct, cb = np.array(pill.get("bg_top", (205, 34, 18)), np.float32), np.array(pill.get("bg_bot", (112, 12, 8)), np.float32)
        for yy in range(max(0, box[1]), min(H, box[3] + 1)):
            u = (yy - box[1]) / float(ph)
            grad[yy, max(0, box[0]):min(W, box[2] + 1), :3] = (ct * (1 - u) + cb * u).astype(np.uint8)
            grad[yy, max(0, box[0]):min(W, box[2] + 1), 3] = 242
        p_img = Image.fromarray(grad)
        p_img.putalpha(Image.fromarray((np.array(pm) * 0.96).astype(np.uint8)))
        canvas = Image.alpha_composite(canvas, p_img)

        rim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(rim).rounded_rectangle(box, radius=rad, outline=(255, 214, 96, 245), width=4)
        canvas = Image.alpha_composite(canvas, rim)

    if glow_strength > 0:
        gb = cv2.GaussianBlur((mask * 255).astype(np.uint8), (0, 0), sigmaX=20, sigmaY=20).astype(np.float32) / 255.0
        gr = np.zeros((H, W, 4), dtype=np.uint8)
        gr[..., 0], gr[..., 1], gr[..., 2] = glow_col
        gr[..., 3] = np.clip(gb * 255.0 * glow_strength, 0, 255).astype(np.uint8)
        canvas = Image.alpha_composite(canvas, Image.fromarray(gr))

    dil = cv2.dilate((mask * 255).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (stroke_px * 2 + 1, stroke_px * 2 + 1)))
    sh_a = cv2.GaussianBlur(np.roll(np.roll(dil, shadow_offset[1], axis=0), shadow_offset[0], axis=1), (0, 0), sigmaX=shadow_blur, sigmaY=shadow_blur)
    sh_r = np.zeros((H, W, 4), dtype=np.uint8)
    sh_r[..., 3] = np.clip(sh_a.astype(np.float32) * 0.92, 0, 255).astype(np.uint8)
    canvas = Image.alpha_composite(canvas, Image.fromarray(sh_r))

    st_r = np.zeros((H, W, 4), dtype=np.uint8)
    st_r[..., 0], st_r[..., 1], st_r[..., 2], st_r[..., 3] = stroke_col[0], stroke_col[1], stroke_col[2], dil
    canvas = Image.alpha_composite(canvas, Image.fromarray(st_r))

    fr = np.zeros((H, W, 4), dtype=np.uint8)
    th = max(1, y1 - y0)
    c0, c1, c2 = np.array(fill_top, np.float32), np.array(fill_mid, np.float32), np.array(fill_bot, np.float32)
    for yy in range(y0, y1 + 1):
        u = (yy - y0) / float(th)
        col = (c0 * (1 - u / 0.48) + c1 * (u / 0.48)) if u < 0.48 else (c1 * (1 - (u - 0.48) / 0.52) + c2 * ((u - 0.48) / 0.52))
        fr[yy, x0:x1 + 1, :3] = np.clip(col, 0, 255).astype(np.uint8)
    fr[..., 3] = np.clip(mask * 255.0, 0, 255).astype(np.uint8)
    return Image.alpha_composite(canvas, Image.fromarray(fr))


def cmd_compose_covers(args):
    out_dir = Path(args.out_dir) if args.out_dir else DOWNLOADS
    out_dir.mkdir(parents=True, exist_ok=True)
    slug = args.slug

    # 9:16 Cover
    W, H = 1080, 1920
    base = Image.open(args.cover_raw).convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
    shutil.copy2(args.cover_raw, out_dir / f"{slug}_COVER_9x16_CLEAN.jpg")
    arr = np.array(base, np.float32)
    yy = np.linspace(0, 1, H)[:, None, None]
    arr = np.clip(arr * (1.0 - 0.34 * np.clip((0.26 - yy) / 0.26, 0, 1) ** 1.6) * (1.0 - 0.32 * np.clip((yy - 0.88) / 0.12, 0, 1) ** 1.4), 0, 255).astype(np.uint8)
    img = Image.fromarray(arr).convert("RGBA")
    img = _composite_text(img, args.badge, 50, 540, 125, (255, 252, 232), (255, 230, 140), (245, 185, 55), 4, (55, 8, 4), glow_strength=0.25, shadow_blur=8, pill={"pad_x": 46, "pad_y": 14, "radius": 28})
    img = _composite_text(img, args.line1, 98, 540, 250, (255, 255, 255), (255, 248, 232), (232, 218, 195), 9, (18, 8, 4), (255, 195, 70), 0.48, (0, 12), 18)
    img = _composite_text(img, args.line2, 122, 540, 376, (255, 252, 210), (255, 206, 48), (232, 112, 8), 10, (24, 8, 2), (255, 145, 15), 0.76, (0, 12), 20)
    img = _composite_text(img, args.bottom_tag, 45, 540, 1788, (255, 248, 210), (255, 210, 82), (216, 126, 22), 4, (16, 7, 2), (255, 160, 40), 0.38, (0, 6), 10)
    if args.handle:
        img = _composite_text(img, args.handle, 30, 540, 1858, (240, 224, 190), (218, 186, 132), (175, 138, 86), 3, (12, 6, 2), glow_strength=0.15, shadow_offset=(0, 4), shadow_blur=6)
    p_cov = out_dir / f"{slug}_REEL_COVER_9x16.jpg"
    img.convert("RGB").save(p_cov, quality=96, subsampling=0)

    # 16:9 YouTube Thumbnail
    TW, TH = 1920, 1080
    tb = Image.open(args.thumb_raw).convert("RGB").resize((TW, TH), Image.Resampling.LANCZOS)
    shutil.copy2(args.thumb_raw, out_dir / f"{slug}_THUMBNAIL_16x9_CLEAN.jpg")
    tarr = np.array(tb, np.float32)
    Y, X = np.ogrid[:TH, :TW]
    cx = args.thumb_cx
    d_top = np.sqrt(((X - float(cx)) / 420.0) ** 2 + ((Y - 225.0) / 240.0) ** 2)
    tarr = np.clip(tarr * (1.0 - 0.28 * np.clip(1.0 - d_top, 0, 1) ** 1.5)[..., None], 0, 255).astype(np.uint8)
    timg = Image.fromarray(tarr).convert("RGBA")
    timg = _composite_text(timg, args.badge, 48, cx, 86, (255, 252, 232), (255, 232, 145), (245, 182, 48), 4, (52, 8, 4), glow_strength=0.25, shadow_blur=8, pill={"pad_x": 42, "pad_y": 14, "radius": 24})
    timg = _composite_text(timg, args.line1, 92, cx, 200, (255, 255, 255), (255, 248, 234), (228, 214, 190), 10, (16, 6, 2), (255, 190, 60), 0.45, (0, 10), 18)
    timg = _composite_text(timg, args.line2, 122, cx, 326, (255, 254, 214), (255, 208, 42), (232, 106, 6), 12, (22, 6, 2), (255, 140, 10), 0.80, (0, 12), 22)
    timg = _composite_text(timg, args.bottom_tag, 50, args.thumb_bot_cx, 890, (255, 250, 224), (255, 224, 118), (255, 166, 36), 5, (48, 6, 2), (255, 95, 15), 0.55, (0, 8), 12, pill={"pad_x": 40, "pad_y": 14, "radius": 22})
    p_th = out_dir / f"{slug}_YOUTUBE_THUMBNAIL_16x9.jpg"
    timg.convert("RGB").save(p_th, quality=96, subsampling=0)
    print(f"SUCCESS: 9:16 Cover -> {p_cov} | 16:9 Thumbnail -> {p_th}")


# ==============================================================================
# 4. LIVE MP4 VERIFICATION & FRAME EXTRACTION
# ==============================================================================
def cmd_verify_mp4(args):
    mp4 = Path(args.mp4)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    info = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(mp4)], capture_output=True, text=True)
    for ln in info.stderr.splitlines():
        if "Duration:" in ln or "Stream #" in ln:
            print("  " + ln.strip())
    times = [x.strip() for x in args.times.split(",") if x.strip()]
    saved = []
    for k, ts in enumerate(times, 1):
        fp = out_dir / f"{args.prefix}_{k:02d}.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", ts, "-i", str(mp4), "-frames:v", "1", "-q:v", "2", str(fp)], check=True)
        saved.append(str(fp))
    print(f"SUCCESS: Extracted {len(saved)} verification frames -> {out_dir}")


def main():
    p = argparse.ArgumentParser(description="Tholu Puppet Reel Studio CLI")
    sp = p.add_subparsers(dest="cmd", required=True)

    p1 = sp.add_parser("transcribe", help="Convert MP3->WAV, detect RMS pauses, run faster-whisper")
    p1.add_argument("--mp3", required=True)
    p1.add_argument("--out-dir", required=True)
    p1.add_argument("--model", default="small")
    p1.add_argument("--language", default="hi")
    p1.set_defaults(func=cmd_transcribe)

    p2 = sp.add_parser("mix-bgm", help="Synthesize Raga BGM + bells and sidechain-duck under VO")
    p2.add_argument("--wav", required=True)
    p2.add_argument("--out", required=True)
    p2.add_argument("--raga", choices=["devotional", "shaiva", "cosmic"], default="devotional")
    p2.add_argument("--bells", default="0.1,25.0,55.0")
    p2.set_defaults(func=cmd_mix_bgm)

    p3 = sp.add_parser("compose-covers", help="Composite HarfBuzz 3D gold Hindi titles onto 9:16 & 16:9 covers")
    p3.add_argument("--cover-raw", required=True)
    p3.add_argument("--thumb-raw", required=True)
    p3.add_argument("--slug", required=True)
    p3.add_argument("--badge", required=True)
    p3.add_argument("--line1", required=True)
    p3.add_argument("--line2", required=True)
    p3.add_argument("--bottom-tag", required=True)
    p3.add_argument("--handle", default="@yourhandle")
    p3.add_argument("--out-dir", default="")
    p3.add_argument("--thumb-cx", type=int, default=960)
    p3.add_argument("--thumb-bot-cx", type=int, default=960)
    p3.set_defaults(func=cmd_compose_covers)

    p4 = sp.add_parser("verify-mp4", help="Verify MP4 streams and extract live QA frames")
    p4.add_argument("--mp4", required=True)
    p4.add_argument("--out-dir", required=True)
    p4.add_argument("--prefix", default="verify_mp4")
    p4.add_argument("--times", required=True)
    p4.set_defaults(func=cmd_verify_mp4)

    args = p.parse_args()
    try:
        args.func(args)
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
