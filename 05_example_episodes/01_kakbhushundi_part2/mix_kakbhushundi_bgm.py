import math
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, filtfilt

PROJECT_DIR = str(Path.home() / ".gemini" / "antigravity" / "scratch" / "kakbhushundi_p2")
VO_WAV = PROJECT_DIR + r"\vo_kakbhushundi_p2.wav"
OUT_WAV = PROJECT_DIR + r"\mixed_kakbhushundi_p2_audio.wav"


def lowpass(sig, sr, cutoff, order=3):
    b, a = butter(order, min(0.95, cutoff / (sr * 0.5)), btype="low")
    return filtfilt(b, a, sig)


def bandpass(sig, sr, lo, hi, order=2):
    b, a = butter(order, [lo / (sr * 0.5), min(0.95, hi / (sr * 0.5))], btype="band")
    return filtfilt(b, a, sig)


def main():
    vo, sr = sf.read(VO_WAV, dtype="float64")
    if vo.ndim == 1:
        vo = np.stack([vo, vo], axis=-1)
    n = len(vo)
    dur = n / float(sr)
    t = np.arange(n, dtype="float64") / float(sr)

    # 1) Warm Sacred Tanpura Drone (D2=73.42, A2=110.0, D3=146.83, A3=220.0)
    drone = np.zeros(n, dtype="float64")
    for freq, amp, ph in [(73.42, 0.24, 0.0), (110.0, 0.20, 0.9), (146.83, 0.22, 1.7), (220.0, 0.14, 2.4), (293.66, 0.08, 0.4)]:
        mod = 0.86 + 0.14 * np.sin(2 * np.pi * (0.18 + freq * 0.0005) * t + ph)
        drone += amp * mod * (
            np.sin(2 * np.pi * freq * t + ph)
            + 0.35 * np.sin(4 * np.pi * freq * t + ph)
            + 0.14 * np.sin(6 * np.pi * freq * t + ph)
        )
    drone = lowpass(drone, sr, 950.0)

    # 2) Warm Devotional Harmonium Pad Chords (Raga Bhupali / D Major devotional cycle, 8-beat bars @ 92 BPM)
    beat_sec = 60.0 / 92.0
    bar_sec = beat_sec * 8.0  # ~5.217s per devotional chord phrase!
    chords = [
        [146.83, 220.00, 293.66, 369.99],  # D major (Sa-Pa-Sa-Ga)
        [164.81, 246.94, 329.63, 440.00],  # Em7 / Re-Dha
        [146.83, 185.00, 220.00, 293.66],  # D / F# warmth
        [123.47, 185.00, 246.94, 329.63],  # Bm devotional longing
        [110.00, 164.81, 220.00, 293.66],  # A sus4 -> resolution
    ]
    pad_L = np.zeros(n, dtype="float64")
    pad_R = np.zeros(n, dtype="float64")
    n_bars = int(math.ceil(dur / bar_sec))
    for bi in range(n_bars):
        s0 = int(bi * bar_sec * sr)
        s1 = min(n, int((bi + 1) * bar_sec * sr))
        if s1 <= s0:
            break
        lt = t[s0:s1] - bi * bar_sec
        bd = (s1 - s0) / float(sr)
        env = np.minimum(1.0, lt / 0.85) * np.minimum(1.0, (bd - lt) / 0.85)
        env = np.clip(env, 0.0, 1.0) ** 1.3
        notes = chords[bi % len(chords)]
        seg = np.zeros(s1 - s0, dtype="float64")
        seg_r = np.zeros(s1 - s0, dtype="float64")
        for ni, f in enumerate(notes):
            det = 1.0 + (0.0022 if ni % 2 == 0 else -0.0022)
            seg += 0.22 * (np.sin(2 * np.pi * f * lt) + 0.28 * np.sin(4 * np.pi * f * lt))
            seg_r += 0.22 * (np.sin(2 * np.pi * f * det * lt + 0.4) + 0.28 * np.sin(4 * np.pi * f * det * lt + 0.4))
        pad_L[s0:s1] += seg * env
        pad_R[s0:s1] += seg_r * env
    pad_L = lowpass(pad_L, sr, 1350.0)
    pad_R = lowpass(pad_R, sr, 1350.0)

    # 3) Soulful Expressive Bansuri Flute Phrases (Raga Bhupali: D5=587.3, E5=659.3, F#5=740.0, A5=880.0, B5=987.8)
    flute_phrases = [
        (0.4,  [(587.33, 1.2), (659.25, 0.9), (739.99, 1.5), (587.33, 1.4)]),
        (14.5, [(880.00, 1.3), (739.99, 1.0), (659.25, 1.2), (587.33, 1.6)]),
        (29.0, [(587.33, 0.9), (739.99, 1.2), (880.00, 1.6), (987.77, 1.2), (880.00, 1.6)]),
        (44.5, [(739.99, 1.1), (659.25, 1.0), (587.33, 1.4), (493.88, 1.5), (587.33, 1.8)]),
        (59.0, [(587.33, 1.0), (739.99, 1.1), (880.00, 1.5), (1174.66, 1.8), (880.00, 1.6)]),
        (70.0, [(880.00, 1.2), (739.99, 1.2), (659.25, 1.1), (587.33, 2.8)]),
    ]
    flute = np.zeros(n, dtype="float64")
    rng = np.random.default_rng(108)
    for start_s, notes in flute_phrases:
        cur = start_s
        for freq, ndur in notes:
            s0 = int(cur * sr)
            s1 = min(n, int((cur + ndur) * sr))
            if s1 <= s0:
                break
            lt = np.arange(s1 - s0, dtype="float64") / float(sr)
            env = np.minimum(1.0, lt / 0.22) * np.minimum(1.0, (ndur - lt) / 0.30)
            env = np.clip(env, 0.0, 1.0)
            vib = 1.0 + 0.0075 * np.sin(2 * np.pi * 5.2 * lt) * np.minimum(1.0, lt / 0.35)
            phase = 2 * np.pi * np.cumsum(freq * vib) / float(sr)
            tone = 0.72 * np.sin(phase) + 0.16 * np.sin(2 * phase) + 0.04 * np.sin(3 * phase)
            breath = bandpass(rng.normal(0, 0.045, s1 - s0), sr, max(300, freq * 0.7), min(5000, freq * 2.2))
            flute[s0:s1] += (tone + breath) * env * 0.22
            cur += ndur * 0.92
    # Gentle devotional hall delay/reverb on flute
    d1, d2 = int(0.24 * sr), int(0.47 * sr)
    flute_L = flute.copy()
    flute_R = flute.copy()
    flute_L[d1:] += flute[:-d1] * 0.30
    flute_R[d2:] += flute[:-d2] * 0.26

    # 4) Ultra-Soft Tabla & Manjira Devotional Pulse (92 BPM, gentle heartbeat!)
    perc = np.zeros(n, dtype="float64")
    step = beat_sec
    bi = 0
    while bi * step < dur - 0.5:
        s0 = int(bi * step * sr)
        is_sam = (bi % 8 == 0)
        is_khali = (bi % 4 == 0 and not is_sam)
        # Soft warm Bayan/Dayan resonant thump
        plen = int(0.18 * sr)
        s1 = min(n, s0 + plen)
        lt = np.arange(s1 - s0, dtype="float64") / float(sr)
        if is_sam:
            f_sw = 118.0 * np.exp(-lt * 6.5) + 73.42
            th = np.sin(2 * np.pi * np.cumsum(f_sw) / sr) * np.exp(-lt * 11.0) * 0.16
            perc[s0:s1] += th
            # Subtle sacred manjira shimmer on Sam!
            mn = (np.sin(2 * np.pi * 4186 * lt) + 0.6 * np.sin(2 * np.pi * 6240 * lt)) * np.exp(-lt * 16.0) * 0.032
            perc[s0:s1] += mn
        elif is_khali or (bi % 2 == 0):
            th = np.sin(2 * np.pi * 293.66 * lt) * np.exp(-lt * 18.0) * 0.065
            perc[s0:s1] += th
        bi += 1

    # 5) Minimal Tasteful Temple Bell Accents (Only 3 key spiritual transitions!)
    bell = np.zeros(n, dtype="float64")
    for bt in [18.5, 48.0, 68.0]:
        if bt >= dur - 1.0:
            continue
        s0 = int(bt * sr)
        blen = min(n - s0, int(3.2 * sr))
        lt = np.arange(blen, dtype="float64") / float(sr)
        b_sig = (
            0.55 * np.sin(2 * np.pi * 587.33 * lt) * np.exp(-lt * 1.4)
            + 0.30 * np.sin(2 * np.pi * 1174.66 * lt) * np.exp(-lt * 2.1)
            + 0.18 * np.sin(2 * np.pi * 1762.0 * lt) * np.exp(-lt * 3.0)
        )
        bell[s0:s0 + blen] += b_sig * 0.11

    bgm_L = drone * 0.30 + pad_L * 0.42 + flute_L * 0.56 + perc * 0.55 + bell
    bgm_R = drone * 0.30 + pad_R * 0.42 + flute_R * 0.56 + perc * 0.55 + bell * 0.92
    bgm = np.stack([bgm_L, bgm_R], axis=-1)

    # Smooth Sidechain Ducking under the voiceover!
    vo_mono = np.mean(np.abs(vo), axis=-1)
    win = int(0.18 * sr)
    kernel = np.ones(win, dtype="float64") / float(win)
    vo_env = np.convolve(vo_mono, kernel, mode="same")
    vo_env = np.clip(vo_env / (np.percentile(vo_env, 92) + 1e-6), 0.0, 1.0)
    duck = 0.36 - 0.17 * vo_env  # 0.36 in pauses -> 0.19 during speech (crystal clear VO!)

    # Gentle BGM fade in/out
    fade_in = np.clip(t / 1.2, 0.0, 1.0)
    fade_out = np.clip((dur - t) / 1.8, 0.0, 1.0)
    bgm_ducked = bgm * (duck * fade_in * fade_out)[:, None]

    # Normalize VO cleanly and mix
    vo_peak = np.max(np.abs(vo)) + 1e-6
    vo_norm = vo * (0.86 / vo_peak)
    mix = vo_norm + bgm_ducked

    # Soft peak safety limiter
    peak = np.max(np.abs(mix))
    if peak > 0.94:
        mix = mix * (0.92 / peak)

    sf.write(OUT_WAV, mix.astype(np.float32), sr, subtype="PCM_16")
    print(f"Mastered Devotional BGM + VO saved ({dur:.3f}s, peak={np.max(np.abs(mix)):.3f}) -> {OUT_WAV}")


if __name__ == "__main__":
    main()
