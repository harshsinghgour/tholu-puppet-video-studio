import math
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import butter, filtfilt

DIR = Path.home() / ".gemini" / "antigravity" / "scratch" / "trishul_rahasya"
VO_WAV = DIR / "vo_trishul.wav"
OUT_WAV = DIR / "mixed_trishul_audio.wav"


def find_pauses(vo_mono: np.ndarray, sr: int, t0: float = 22.8, t1: float = 44.0):
    """Print exact silence gaps (>0.18s) inside 22.8s..44.0s for exact sentence sync."""
    win = int(sr * 0.03)
    i0, i1 = int(t0 * sr), min(len(vo_mono), int(t1 * sr))
    seg = vo_mono[i0:i1]
    n_frames = len(seg) // win
    rms = np.array([math.sqrt(float(np.mean(seg[k * win:(k + 1) * win] ** 2)) + 1e-12) for k in range(n_frames)])
    thr = np.percentile(rms, 90) * 0.09
    silent = rms < thr
    pauses = []
    st = None
    for k, is_s in enumerate(silent):
        tt = t0 + k * 0.03
        if is_s and st is None:
            st = tt
        elif not is_s and st is not None:
            if tt - st >= 0.16:
                pauses.append((round(st, 2), round(tt, 2), round(tt - st, 2)))
            st = None
    print("SPEECH PAUSES [22.8s -> 44.0s]:")
    for p in pauses:
        print(f"  silence {p[0]:5.2f} -> {p[1]:5.2f} ({p[2]:.2f}s)")


def synth_shaiva_bgm(n_samples: int, sr: int, dur: float) -> np.ndarray:
    """Bespoke Raga Bhairav/Shivaranjani Rudra-Tanpura + Bansuri + Soft Damaru Pulse + Temple Bells!"""
    t = np.arange(n_samples, dtype=np.float64) / float(sr)
    L = np.zeros(n_samples, dtype=np.float64)
    R = np.zeros(n_samples, dtype=np.float64)

    # 1) Deep Resonant Rudra-Tanpura Drone (D2=73.42, A2=110.0, D3=146.83, A3=220.0)
    drone = np.zeros(n_samples, dtype=np.float64)
    for freq, amp, det in [(73.42, 0.34, 0.12), (110.0, 0.22, -0.15), (146.83, 0.20, 0.18), (220.0, 0.11, -0.11)]:
        lfo = 0.78 + 0.22 * np.sin(2 * np.pi * (0.14 + abs(det) * 0.5) * t)
        drone += amp * lfo * (
            0.65 * np.sin(2 * np.pi * freq * t)
            + 0.25 * np.sin(2 * np.pi * (2 * freq + det) * t)
            + 0.10 * np.sin(2 * np.pi * (3 * freq) * t)
        )
    b, a = butter(2, 680.0 / (sr * 0.5), btype="low")
    drone = filtfilt(b, a, drone)
    L += drone * 0.42
    R += drone * 0.40

    # 2) Soaring Devotional Raga Shivaranjani / Bhairav Bansuri Melody (D4, E4, F4, A4, Bb4, D5)
    notes = [
        (0.4, 3.8, 293.66), (4.4, 3.6, 349.23), (8.6, 4.0, 440.00), (13.2, 3.6, 349.23),
        (17.4, 4.2, 311.13), (22.2, 4.0, 293.66), (26.8, 4.2, 440.00), (31.6, 3.8, 466.16),
        (36.0, 4.0, 587.33), (40.8, 4.6, 440.00), (46.2, 4.2, 349.23), (51.0, 4.6, 440.00),
        (56.4, 4.8, 587.33), (62.0, 4.6, 466.16), (67.4, 5.2, 440.00), (73.4, 5.6, 293.66),
    ]
    flute = np.zeros(n_samples, dtype=np.float64)
    for st, nd, f0 in notes:
        if st >= dur:
            break
        i0 = int(st * sr)
        i1 = min(n_samples, int((st + nd) * sr))
        nt = np.arange(i1 - i0, dtype=np.float64) / float(sr)
        u = nt / max(0.05, nd)
        env = np.sin(np.pi * np.clip(u, 0, 1)) ** 1.15
        vib = 1.0 + 0.006 * np.sin(2 * np.pi * 5.2 * nt) * np.clip(u * 3.0, 0, 1)
        ph = 2 * np.pi * np.cumsum(f0 * vib) / float(sr)
        sig = 0.72 * np.sin(ph) + 0.20 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)
        flute[i0:i1] += sig * env * 0.24
    bf, af = butter(2, [240.0 / (sr * 0.5), 2400.0 / (sr * 0.5)], btype="band")
    flute = filtfilt(bf, af, flute)
    L += flute * 0.85
    R += flute * 1.05

    # 3) Subtle Hypnotic Shaiva Damaru Pulse (deep pitch-swept hand drum!) during Forge & Kaal-Chakra!
    damaru = np.zeros(n_samples, dtype=np.float64)
    beat_dt = 0.48
    bt = 23.2
    while bt < dur - 2.0:
        intensity = 0.14 if (23.2 <= bt <= 46.5 or 52.0 <= bt <= 73.5) else 0.05
        for sub, gain in [(0.0, 1.0), (0.16, 0.55)]:
            i0 = int((bt + sub) * sr)
            ln = int(0.14 * sr)
            if i0 + ln < n_samples:
                dt_arr = np.arange(ln, dtype=np.float64) / float(sr)
                f_sw = 185.0 * np.exp(-dt_arr * 14.0) + 118.0
                ph = 2 * np.pi * np.cumsum(f_sw) / float(sr)
                hit = np.sin(ph) * np.exp(-dt_arr * 26.0) * intensity * gain
                damaru[i0:i0 + ln] += hit
        bt += beat_dt
    L += damaru * 0.90
    R += damaru * 0.90

    # 4) 4 Sacred Bronze Shiva Temple Bell Swells at Narrative Peaks!
    for bt in (0.12, 23.4, 43.25, 68.5):
        if bt >= dur:
            continue
        i0 = int(bt * sr)
        ln = min(n_samples - i0, int(4.5 * sr))
        dt_arr = np.arange(ln, dtype=np.float64) / float(sr)
        bell = (
            0.55 * np.sin(2 * np.pi * 587.33 * dt_arr) * np.exp(-dt_arr * 1.1)
            + 0.30 * np.sin(2 * np.pi * 1178.0 * dt_arr) * np.exp(-dt_arr * 1.8)
            + 0.15 * np.sin(2 * np.pi * 1765.0 * dt_arr) * np.exp(-dt_arr * 2.9)
        ) * 0.24
        L[i0:i0 + ln] += bell
        R[i0:i0 + ln] += bell * 0.94

    return np.stack([L, R], axis=1)


def main():
    vo, sr = sf.read(VO_WAV)
    if vo.ndim == 1:
        vo = np.stack([vo, vo], axis=1)
    dur = len(vo) / float(sr)
    vo_mono = vo.mean(axis=1)
    find_pauses(vo_mono, sr, 22.8, 44.0)

    bgm = synth_shaiva_bgm(len(vo), sr, dur)

    # Smooth RMS sidechain ducking under the voiceover!
    b_env, a_env = butter(2, 4.5 / (sr * 0.5), btype="low")
    env = np.clip(filtfilt(b_env, a_env, np.abs(vo_mono)), 0.0, 1.0)
    env_norm = env / max(1e-5, np.percentile(env, 95))
    duck = 0.58 - 0.34 * np.clip(env_norm, 0.0, 1.0)

    mix = vo * 0.96 + bgm * duck[:, None] * 0.44
    peak = float(np.max(np.abs(mix)))
    if peak > 0.88:
        mix = mix * (0.88 / peak)
    sf.write(OUT_WAV, mix.astype(np.float32), sr)
    print(f"MIXED SHAIVA AUDIO -> {OUT_WAV} ({dur:.3f}s, peak={np.max(np.abs(mix)):.3f})")


if __name__ == "__main__":
    main()
