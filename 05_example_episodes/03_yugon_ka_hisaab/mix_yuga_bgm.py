from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import butter, filtfilt

DIR = Path.home() / ".gemini" / "antigravity" / "scratch" / "yugon_ka_hisaab"
VO_WAV = DIR / "vo_yuga.wav"
OUT_WAV = DIR / "mixed_yuga_audio.wav"


def synth_cosmic_yuga_bgm(n_samples: int, sr: int, dur: float) -> np.ndarray:
    """Bespoke Cosmic Kaal-Chakra Drone (C# / G#) + Mystical Bansuri + Soft Cosmic Clock Pulse + Temple Chimes!"""
    t = np.arange(n_samples, dtype=np.float64) / float(sr)
    L = np.zeros(n_samples, dtype=np.float64)
    R = np.zeros(n_samples, dtype=np.float64)

    # 1) Deep Ethereal Cosmic Tanpura Pad (C#2=69.30, G#2=103.83, C#3=138.59, G#3=207.65)
    drone = np.zeros(n_samples, dtype=np.float64)
    for freq, amp, det in [(69.30, 0.34, 0.14), (103.83, 0.22, -0.12), (138.59, 0.20, 0.16), (207.65, 0.11, -0.10)]:
        lfo = 0.78 + 0.22 * np.sin(2 * np.pi * (0.12 + abs(det) * 0.4) * t)
        drone += amp * lfo * (
            0.66 * np.sin(2 * np.pi * freq * t)
            + 0.24 * np.sin(2 * np.pi * (2 * freq + det) * t)
            + 0.10 * np.sin(2 * np.pi * (3 * freq) * t)
        )
    b, a = butter(2, 620.0 / (sr * 0.5), btype="low")
    drone = filtfilt(b, a, drone)
    L += drone * 0.42
    R += drone * 0.40

    # 2) Mystical Vedic Bansuri Melody (Raga Darbari / Yaman — C#4, D#4, E4, G#4, A4, C#5)
    notes = [
        (0.3, 4.0, 277.18), (4.6, 3.8, 329.63), (8.8, 4.2, 415.30), (13.4, 3.8, 329.63),
        (17.6, 4.2, 415.30), (22.2, 4.2, 554.37), (26.8, 4.0, 440.00), (31.2, 4.2, 415.30),
        (36.0, 4.4, 329.63), (40.8, 4.4, 277.18), (45.8, 4.6, 311.13), (50.8, 4.8, 329.63),
        (56.0, 4.8, 415.30), (61.2, 4.8, 440.00), (66.4, 5.2, 554.37), (72.0, 5.8, 277.18),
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
        vib = 1.0 + 0.006 * np.sin(2 * np.pi * 5.0 * nt) * np.clip(u * 3.0, 0, 1)
        ph = 2 * np.pi * np.cumsum(f0 * vib) / float(sr)
        sig = 0.72 * np.sin(ph) + 0.20 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)
        flute[i0:i1] += sig * env * 0.23
    bf, af = butter(2, [220.0 / (sr * 0.5), 2300.0 / (sr * 0.5)], btype="band")
    flute = filtfilt(bf, af, flute)
    L += flute * 0.88
    R += flute * 1.04

    # 3) Subtle Hypnotic Cosmic Clock / Manjira Tick Pulse (marking eternal passing of Yugas!)
    clock = np.zeros(n_samples, dtype=np.float64)
    bt = 0.5
    while bt < dur - 1.5:
        i0 = int(bt * sr)
        ln = int(0.11 * sr)
        if i0 + ln < n_samples:
            dt = np.arange(ln, dtype=np.float64) / float(sr)
            # Deep heartbeat thump + delicate cosmic bronze tick!
            accent = 0.13 if (46.0 <= bt <= 73.0) else 0.075
            hit = (0.7 * np.sin(2 * np.pi * 112.0 * dt) * np.exp(-dt * 28.0)
                   + 0.3 * np.sin(2 * np.pi * 1661.2 * dt) * np.exp(-dt * 42.0)) * accent
            clock[i0:i0 + ln] += hit
        bt += 0.75
    L += clock * 0.90
    R += clock * 0.92

    # 4) 5 Sacred Resonant Cosmic Temple Chimes at Major Yuga Milestones!
    # Hook (0.05s), Satyug (16.1s), Kaliyug 3102 BCE (46.0s), 4,26,873 Reveal (59.8s), Kalki Avatar (66.7s)
    for bt in (0.08, 16.1, 46.0, 59.8, 66.7):
        if bt >= dur:
            continue
        i0 = int(bt * sr)
        ln = min(n_samples - i0, int(4.2 * sr))
        dt = np.arange(ln, dtype=np.float64) / float(sr)
        bell = (
            0.55 * np.sin(2 * np.pi * 554.37 * dt) * np.exp(-dt * 1.15)
            + 0.30 * np.sin(2 * np.pi * 1110.0 * dt) * np.exp(-dt * 1.85)
            + 0.15 * np.sin(2 * np.pi * 1665.0 * dt) * np.exp(-dt * 2.8)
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
    bgm = synth_cosmic_yuga_bgm(len(vo), sr, dur)

    b_env, a_env = butter(2, 4.5 / (sr * 0.5), btype="low")
    env = np.clip(filtfilt(b_env, a_env, np.abs(vo_mono)), 0.0, 1.0)
    env_norm = env / max(1e-5, np.percentile(env, 95))
    duck = 0.58 - 0.34 * np.clip(env_norm, 0.0, 1.0)

    mix = vo * 0.96 + bgm * duck[:, None] * 0.44
    peak = float(np.max(np.abs(mix)))
    if peak > 0.88:
        mix = mix * (0.88 / peak)
    sf.write(OUT_WAV, mix.astype(np.float32), sr)
    print(f"MIXED COSMIC YUGA AUDIO -> {OUT_WAV} ({dur:.3f}s, peak={np.max(np.abs(mix)):.3f})")


if __name__ == "__main__":
    main()
