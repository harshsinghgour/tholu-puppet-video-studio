#!/usr/bin/env python3
"""
compose_puppet_reel.py - assemble a 9:16 "leather-puppet bhajan / lyric music edit"
reel from AI-generated shots (images or video clips) + a song + timed lyric lines.

Reproduces the signature look of the reference reel (Kevat Prasang):
  * backlit parchment grain + warm lamp flicker + vignette
  * dark wooden puppet-stage ledge locked at the bottom of the frame
  * "divine reflection" water split (earthly scene above, cosmic indigo
    starry reflection below - or the inverse)
  * transitions: hard cut, Madhubani tree-of-life DISC WIPE, DIYA FADE
    (dip to dark with a flickering oil lamp), crossfade, light bloom
  * procedural overlays: flying birds, twinkling stars, floating diyas, embers
  * centred white Devanagari lyric lines (libass -> correct Hindi shaping)

Only needs: python 3.9+, numpy, opencv-python, Pillow, ffmpeg (with libass).
Optional: librosa (snap cuts to beats).

Usage:
  python compose_puppet_reel.py edl.json                 # full render
  python compose_puppet_reel.py edl.json --preview       # half-res fast render
  python compose_puppet_reel.py edl.json --stills 1,5,20 # PNG frames + contact sheet only
See ../references/edl_schema.md for the JSON format.
"""
import argparse, json, math, os, shutil, subprocess, sys, tempfile
from pathlib import Path

import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter

SKILL_DIR = Path(__file__).resolve().parent.parent
FONT_DIR = SKILL_DIR / "resources" / "fonts"
IMG_EXT = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}

# ----------------------------------------------------------------- helpers
def ease(u):  # smoothstep-ish cubic in/out
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)

def hex2rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)

def cover_fit(img, W, H, focus=(0.5, 0.5)):
    h, w = img.shape[:2]
    s = max(W / w, H / h)
    nw, nh = max(W, int(round(w * s))), max(H, int(round(h * s)))
    img = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    x = int((nw - W) * focus[0]); y = int((nh - H) * focus[1])
    return img[y:y + H, x:x + W]

def ffprobe_duration(path):
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                              "-of", "default=nw=1:nk=1", str(path)], capture_output=True, text=True).stdout
        return float(out.strip())
    except Exception:
        return None

# ----------------------------------------------------------------- sources
class Source:
    """Image or video source returning float32 RGB frames (H,W,3) at canvas size."""
    def __init__(self, path, W, H, fps, src_in=0.0, speed=1.0, focus=(0.5, 0.5), base_dir="."):
        p = Path(path)
        if not p.is_absolute():
            p = Path(base_dir) / p
        if not p.exists():
            raise FileNotFoundError(p)
        self.path, self.W, self.H, self.fps = p, W, H, fps
        self.is_img = p.suffix.lower() in IMG_EXT
        self.src_in, self.speed, self.focus = src_in, speed, focus
        self.proc, self.cur_idx, self.last = None, -1, None
        if self.is_img:
            im = Image.open(p).convert("RGB")
            self.last = cover_fit(np.asarray(im), W, H, focus).astype(np.float32)

    def _open(self):
        # decode with ffmpeg, cover-fit to canvas, constant fps, speed change
        vf = (f"setpts=PTS/{self.speed},fps={self.fps},"
              f"scale={self.W}:{self.H}:force_original_aspect_ratio=increase:flags=bicubic,"
              f"crop={self.W}:{self.H}:(iw-{self.W})*{self.focus[0]}:(ih-{self.H})*{self.focus[1]}")
        cmd = ["ffmpeg", "-v", "error", "-ss", str(self.src_in), "-i", str(self.path), "-an",
               "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
        self.proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=10 ** 8)

    def get(self, local_idx):
        if self.is_img:
            return self.last
        if self.proc is None:
            self._open()
        n = self.W * self.H * 3
        while self.cur_idx < local_idx:
            buf = self.proc.stdout.read(n)
            if len(buf) < n:  # clip ended -> hold last frame
                self.cur_idx = local_idx
                break
            self.last = np.frombuffer(buf, np.uint8).reshape(self.H, self.W, 3).astype(np.float32)
            self.cur_idx += 1
        if self.last is None:
            self.last = np.zeros((self.H, self.W, 3), np.float32)
        return self.last

    def close(self):
        if self.proc:
            try:
                self.proc.stdout.close(); self.proc.kill()
            except Exception:
                pass
            self.proc = None

# ----------------------------------------------------------------- camera motion
def apply_motion(frame, motion, u, t, amount=1.0):
    """u = 0..1 progress through the shot; gentle 'locked stage' style moves only."""
    if not motion or motion == "none":
        return frame
    H, W = frame.shape[:2]
    s, dx, dy, rot = 1.0, 0.0, 0.0, 0.0
    a = amount
    if motion == "push_in":
        s = 1.0 + 0.06 * a * ease(u)
    elif motion == "pull_out":
        s = 1.0 + 0.06 * a * (1 - ease(u))
    elif motion == "pan_left":
        s = 1.06; dx = (0.5 - ease(u)) * 0.05 * W * a
    elif motion == "pan_right":
        s = 1.06; dx = (ease(u) - 0.5) * 0.05 * W * a
    elif motion == "rise":
        s = 1.06; dy = (0.5 - ease(u)) * 0.04 * H * a
    elif motion == "breathe":
        s = 1.012 + 0.010 * a * math.sin(t * 1.3)
    elif motion == "sway":
        s = 1.02; rot = 0.35 * a * math.sin(t * 0.9); dy = 3 * a * math.sin(t * 1.7)
    M = cv2.getRotationMatrix2D((W / 2, H / 2), rot, s)
    M[0, 2] += dx; M[1, 2] += dy
    return cv2.warpAffine(frame, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

# ----------------------------------------------------------------- divine reflection
class Reflection:
    """Water split. mode='cosmic': top = scene, bottom = flipped scene recoloured to
    indigo night with stars.  mode='inverse': top recoloured to cosmic night, bottom =
    warm, blurred, fading reflection.  mode='mirror': plain watery reflection."""
    def __init__(self, cfg, W, H, seed=7):
        self.mode = cfg.get("mode", "cosmic")
        self.wl = int(H * float(cfg.get("waterline", 0.47)))
        self.src_path = cfg.get("src")
        self.W, self.H = W, H
        rng = np.random.default_rng(seed)
        self.night_dark = hex2rgb(cfg.get("night_dark", "#060d3a"))
        self.night_light = hex2rgb(cfg.get("night_light", "#3352c4"))
        n = int(cfg.get("stars", 26))
        self.stars = [(rng.uniform(0, W), rng.uniform(0, 1), rng.uniform(0, 6.28), rng.uniform(0.6, 1.4)) for _ in range(n)]
        self.haze = rng.uniform(0, 6.28, 4)

    def night(self, img):
        lum = (img @ np.array([0.30, 0.55, 0.15], np.float32))[..., None] / 255.0
        lum = np.clip(lum * 1.1, 0, 1) ** 1.6
        base = self.night_dark + (self.night_light - self.night_dark) * lum
        # keep a little of the original hue so blue skin / halos still read
        return base * 0.88 + img * 0.12

    def stars_on(self, out, y0, y1, t):
        h = y1 - y0
        for (x, yy, ph, sc) in self.stars:
            y = int(y0 + yy * h)
            a = 0.55 + 0.45 * math.sin(t * 2.4 + ph)
            r = int(7 * sc * (0.7 + 0.3 * a))
            col = (255 * a, 255 * a, 255 * a)
            cv2.line(out, (int(x) - r, y), (int(x) + r, y), col, 2, cv2.LINE_AA)
            cv2.line(out, (int(x), y - r), (int(x), y + r), col, 2, cv2.LINE_AA)
            cv2.circle(out, (int(x), y), max(2, r // 3), (255, 255, 255), -1, cv2.LINE_AA)

    def apply(self, frame, t, alt=None):
        W, H, wl = self.W, self.H, self.wl
        out = frame.copy()
        src = alt if alt is not None else frame
        top = src[max(0, 2 * wl - H):wl]
        refl = top[::-1]
        need = H - wl
        if refl.shape[0] < need:
            refl = np.concatenate([refl, np.repeat(refl[-1:], need - refl.shape[0], 0)], 0)
        refl = refl[:need].copy()
        # ripple displacement
        ys = np.arange(need, dtype=np.float32)
        shift = (np.sin(ys * 0.09 + t * 2.2) * 3.5 + np.sin(ys * 0.023 - t * 1.1) * 2.0)
        mapx = (np.arange(W, dtype=np.float32)[None, :] + shift[:, None]).astype(np.float32)
        mapy = np.repeat(ys[:, None], W, 1).astype(np.float32)
        refl = cv2.remap(refl, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        fade = np.linspace(1.0, 0.55, need, dtype=np.float32)[:, None, None]
        if self.mode == "cosmic":
            refl = self.night(refl) * (0.6 + 0.4 * fade)
            # soft haze bands
            for i, ph in enumerate(self.haze):
                yc = int(need * (0.2 + 0.2 * i) + 10 * math.sin(t * 0.4 + ph))
                band = np.exp(-((ys - yc) / 18.0) ** 2)[:, None, None] * 0.12
                refl = refl * (1 - band) + 200 * band
            self.stars_on(refl, 0, need, t)
            out[wl:] = refl
        elif self.mode == "inverse":
            out[:wl] = self.night(frame[:wl])
            self.stars_on(out, 0, wl, t)
            warm = cv2.GaussianBlur(refl, (0, 0), 6)
            out[wl:] = warm * fade + np.array([210, 150, 110], np.float32) * (1 - fade)
        else:  # mirror
            out[wl:] = refl * fade + frame[wl:] * 0.0 + np.array([40, 60, 90], np.float32) * (1 - fade)
        # bright waterline
        cv2.line(out, (0, wl), (W, wl), (235, 225, 200), 2, cv2.LINE_AA)
        return out

# ----------------------------------------------------------------- overlays
class Overlays:
    def __init__(self, W, H, seed=3):
        self.W, self.H = W, H
        rng = np.random.default_rng(seed)
        self.rng = rng
        self.birds = [(rng.uniform(0.05, 0.25), rng.uniform(0, 1), rng.uniform(0.6, 1.1), rng.uniform(0, 6)) for _ in range(4)]
        self.sky_stars = [(rng.uniform(0, W), rng.uniform(0.05, 0.45) * H, rng.uniform(0, 6.28)) for _ in range(40)]
        self.embers = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(20, 60), rng.uniform(0, 6.28)) for _ in range(45)]
        self.diyas = [(rng.uniform(0.04, 0.96), rng.uniform(0.66, 0.80), rng.uniform(0, 6.28)) for _ in range(9)]

    def draw(self, img, names, t, local_t):
        W, H = self.W, self.H
        for name in names or []:
            if name == "birds":  # flamingo/egret silhouettes gliding right->left
                for (yy, x0, sp, ph) in self.birds:
                    x = W * (1.15 - ((x0 + local_t * 0.045 * sp) % 1.3))
                    y = H * yy + 6 * math.sin(local_t * 1.5 + ph)
                    flap = math.sin(local_t * 6 * sp + ph) * 14
                    s = 1.0 + 0.4 * sp
                    pts = np.array([[x - 34 * s, y - flap], [x, y], [x + 34 * s, y - flap * 0.7]], np.int32)
                    cv2.polylines(img, [pts], False, (90, 70, 60), max(2, int(3 * s)), cv2.LINE_AA)
                    cv2.line(img, (int(x), int(y)), (int(x - 40 * s), int(y + 4)), (90, 70, 60), 2, cv2.LINE_AA)
            elif name == "stars":
                for (x, y, ph) in self.sky_stars:
                    a = max(0.0, math.sin(t * 2.0 + ph))
                    if a > 0.2:
                        r = int(3 + 5 * a)
                        c = (255 * a + 0, 250 * a, 230 * a)
                        cv2.line(img, (int(x - r), int(y)), (int(x + r), int(y)), c, 2, cv2.LINE_AA)
                        cv2.line(img, (int(x), int(y - r)), (int(x), int(y + r)), c, 2, cv2.LINE_AA)
            elif name == "embers":
                glow = np.zeros_like(img)
                for (x, y0, sp, ph) in self.embers:
                    y = (y0 - local_t * sp) % H
                    xx = x + 12 * math.sin(local_t * 1.3 + ph)
                    cv2.circle(glow, (int(xx), int(y)), 3, (255, 190, 90), -1, cv2.LINE_AA)
                glow = cv2.GaussianBlur(glow, (0, 0), 3) * 2.2
                img += glow
            elif name == "floating_diyas":
                glow = np.zeros_like(img)
                for (xx, yy, ph) in self.diyas:
                    x = int(W * xx + 6 * math.sin(local_t * 0.7 + ph))
                    y = int(H * yy + 4 * math.sin(local_t * 1.6 + ph))
                    fl = 0.8 + 0.2 * math.sin(local_t * 9 + ph * 3)
                    cv2.ellipse(img, (x, y + 8), (26, 9), 0, 0, 180, (70, 120, 60), -1, cv2.LINE_AA)  # leaf boat
                    cv2.ellipse(img, (x, y + 4), (14, 7), 0, 0, 180, (150, 80, 40), -1, cv2.LINE_AA)  # clay diya
                    cv2.ellipse(img, (x, y - 6), (5, int(10 * fl)), 0, 0, 360, (255, 245, 210), -1, cv2.LINE_AA)
                    cv2.circle(glow, (x, y - 4), int(34 * fl), (255, 200, 110), -1, cv2.LINE_AA)
                img += cv2.GaussianBlur(glow, (0, 0), 18) * 0.55
            elif name == "fireflies":
                for (x, y0, sp, ph) in self.embers[:25]:
                    a = max(0.0, math.sin(local_t * 1.7 + ph))
                    y = (y0 + 30 * math.sin(local_t * 0.5 + ph)) % H
                    cv2.circle(img, (int(x), int(y)), 3, (255 * a, 240 * a, 140 * a), -1, cv2.LINE_AA)
        return img

# ----------------------------------------------------------------- transitions
def make_tree_disc(R):
    """Madhubani tree-of-life on a burnt-orange textured disc (RGBA, size 2R)."""
    S = 2 * R
    rng = np.random.default_rng(11)
    base = np.zeros((S, S, 3), np.float32)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    d = np.sqrt((xx - R) ** 2 + (yy - R) ** 2) / R
    c_in, c_out = hex2rgb("#b8661c"), hex2rgb("#5e2808")
    base[:] = c_in * (1 - d[..., None] ** 2 * 0.6) + c_out * (d[..., None] ** 2 * 0.6)
    noise = cv2.GaussianBlur(rng.normal(0, 1, (S, S)).astype(np.float32), (0, 0), 2.5)
    base *= (1 + 0.08 * noise)[..., None]
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    dr = ImageDraw.Draw(im)
    trunk = (92, 45, 22)
    cx = R
    dr.polygon([(cx - R * 0.04, S), (cx + R * 0.04, S), (cx + R * 0.02, R * 0.25), (cx - R * 0.02, R * 0.25)], fill=trunk)
    # forked branches (Madhubani 'V' limbs)
    for k, yb in enumerate(np.linspace(R * 0.45, R * 1.35, 4)):
        for side in (-1, 1):
            L = R * (0.62 - 0.06 * k)
            x2, y2 = cx + side * L, yb - L * 0.5
            dr.line([(cx, yb), (x2, y2)], fill=trunk, width=max(5, R // 40))
            dr.line([(cx + side * L * 0.5, yb - L * 0.25), (cx + side * L * 0.75, yb - L * 0.62)], fill=trunk, width=max(3, R // 60))
    dr.line([(cx, R * 0.25), (cx - R * 0.08, R * 0.05)], fill=trunk, width=max(4, R // 50))
    dr.line([(cx, R * 0.25), (cx + R * 0.08, R * 0.05)], fill=trunk, width=max(4, R // 50))
    arr = np.asarray(im).copy()
    # sparse, large, randomly rotated almond leaves with pale midrib + dotted outline
    for _ in range(46):
        ang = rng.uniform(0, 6.283); rr = R * np.sqrt(rng.uniform(0.02, 0.85))
        lx, ly = int(R + rr * np.cos(ang)), int(R * 0.9 + rr * np.sin(ang) * 0.95)
        a = float(rng.uniform(-70, 70)); w, h = int(R * rng.uniform(0.055, 0.075)), int(R * 0.024)
        cv2.ellipse(arr, (lx, ly), (w, h), a, 0, 360, (40, 82, 36), -1, cv2.LINE_AA)
        cv2.ellipse(arr, (lx, ly), (w, h), a, 0, 360, (20, 45, 18), max(2, R // 300), cv2.LINE_AA)
        dx, dy = int(w * 0.8 * np.cos(np.radians(a))), int(w * 0.8 * np.sin(np.radians(a)))
        cv2.line(arr, (lx - dx, ly - dy), (lx + dx, ly + dy), (140, 180, 100), 1, cv2.LINE_AA)
    im = Image.fromarray(arr); dr = ImageDraw.Draw(im)
    for _ in range(45):  # red flowers + golden sparkles
        x, y = rng.uniform(0.2, 1.8) * R, rng.uniform(0.15, 1.6) * R
        r = rng.uniform(4, 9) * R / 500
        dr.ellipse([x - r, y - r, x + r, y + r], fill=(185, 40, 30))
    for _ in range(160):
        x, y = rng.uniform(0, S), rng.uniform(0, S)
        r = rng.uniform(1, 2.5) * R / 500
        dr.ellipse([x - r, y - r, x + r, y + r], fill=(255, 225, 150))
    rgb = np.asarray(im).astype(np.float32)
    alpha = np.clip((1.0 - d) * R / 2.0, 0, 1).astype(np.float32)  # anti-aliased edge
    rim = np.clip(1 - np.abs(d - 0.985) * 120, 0, 1)[..., None]
    rgb = rgb * (1 - rim * 0.6) + np.array([60, 25, 8], np.float32) * rim * 0.6
    return rgb, alpha

def tree_wipe(prev, nxt, u, disc):
    """u 0..1: disc enters from right, covers frame at 0.5, exits left."""
    H, W = prev.shape[:2]
    rgb, alpha = disc
    R = rgb.shape[0] // 2
    base = prev if u < 0.5 else nxt
    out = base.copy()
    # disc centre travels from right off-screen to left off-screen
    cx = int((W + R) - ease(u) * (W + 2 * R))
    cy = H // 2
    x0, y0 = cx - R, cy - R
    sx0, sy0 = max(0, -x0), max(0, -y0)
    dx0, dy0 = max(0, x0), max(0, y0)
    w = min(W - dx0, 2 * R - sx0); h = min(H - dy0, 2 * R - sy0)
    if w > 0 and h > 0:
        a = alpha[sy0:sy0 + h, sx0:sx0 + w, None]
        # soft shadow
        out[dy0:dy0 + h, dx0:dx0 + w] = out[dy0:dy0 + h, dx0:dx0 + w] * (1 - a) + rgb[sy0:sy0 + h, sx0:sx0 + w] * a
    return out

def diya_fade(prev, nxt, u, t, ledge_top):
    H, W = prev.shape[:2]
    base = prev if u < 0.5 else nxt
    k = 1 - math.sin(math.pi * min(max(u, 0), 1))  # 1 -> 0 -> 1
    dark = hex2rgb("#1a0f07")
    out = base * (0.08 + 0.92 * k) + dark * (1 - k) * 0.92
    glow_a = (1 - k)
    if glow_a > 0.02:
        x, y = W // 2, int(ledge_top - H * 0.035)
        fl = 0.85 + 0.15 * math.sin(t * 11) * math.sin(t * 7.3)
        g = np.zeros_like(out)
        cv2.circle(g, (x, y), int(W * 0.09 * fl), (255, 170, 70), -1, cv2.LINE_AA)
        out += cv2.GaussianBlur(g, (0, 0), W * 0.05) * 0.6 * glow_a
        cv2.ellipse(out, (x, y + 10), (int(W * 0.022), int(W * 0.009)), 0, 0, 180, (120 * glow_a, 60 * glow_a, 25 * glow_a), -1, cv2.LINE_AA)
        cv2.ellipse(out, (x, y - 4), (int(W * 0.006), int(W * 0.016 * fl)), 0, 0, 360, (255 * glow_a, 235 * glow_a, 180 * glow_a), -1, cv2.LINE_AA)
    return out

def crossfade(prev, nxt, u):
    a = ease(u)
    return prev * (1 - a) + nxt * a

def light_bloom(prev, nxt, u):
    a = ease(u)
    out = prev * (1 - a) + nxt * a
    b = math.sin(math.pi * u) * 0.55
    return out * (1 - b) + 255 * b * np.array([1.0, 0.92, 0.75], np.float32)

# ----------------------------------------------------------------- stage look
class StageLook:
    def __init__(self, W, H, cfg):
        self.W, self.H = W, H
        lc = cfg.get("stage_ledge", {"enabled": True, "height": 0.18})
        self.ledge_on = lc.get("enabled", True)
        self.ledge_h = int(H * float(lc.get("height", 0.18))) if self.ledge_on else 0
        self.ledge_top = H - self.ledge_h
        self.grain = float(cfg.get("grain", 0.07))
        self.vig = float(cfg.get("vignette", 0.38))
        self.flicker = float(cfg.get("lamp_flicker", 0.025))
        self.warmth = float(cfg.get("warmth", 0.06))
        rng = np.random.default_rng(5)
        # parchment fibre texture (static) - horizontally stretched noise
        n = rng.normal(0, 1, (H // 4, W // 4)).astype(np.float32)
        n = cv2.resize(cv2.GaussianBlur(n, (0, 0), 1.2), (W, H), interpolation=cv2.INTER_CUBIC)
        fib = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), sigmaX=6, sigmaY=0.8)
        self.paper = (n * 0.6 + fib * 1.4)
        self.paper /= (np.abs(self.paper).max() + 1e-6)
        self.fine = [rng.normal(0, 1, (H, W)).astype(np.float32) for _ in range(4)]
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.42) / (H * 0.62)) ** 2)
        self.vmask = (1 - self.vig * np.clip(d, 0, 1.4) ** 2.2)[..., None]
        self.ledge = self._make_ledge() if self.ledge_on else None

    def _make_ledge(self):
        W, h = self.W, self.ledge_h
        rng = np.random.default_rng(9)
        top, bot = hex2rgb("#2b1a0d"), hex2rgb("#0f0905")
        g = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
        led = top * (1 - g) + bot * g
        led = np.repeat(led, W, 1)
        grain = cv2.GaussianBlur(rng.normal(0, 1, (h, W)).astype(np.float32), (0, 0), sigmaX=25, sigmaY=1.2)
        led *= (1 + 0.18 * grain)[..., None]
        # carved border strip at the top edge
        s = max(6, int(self.H * 0.008))
        led[0:2] = hex2rgb("#8a6a45")
        led[2:2 + s] = hex2rgb("#3b2615")
        for x in range(0, W, s * 3):
            cv2.circle(led, (x + s, 2 + s // 2), max(2, s // 3), (120, 90, 55), -1, cv2.LINE_AA)
        led[2 + s:4 + s] = hex2rgb("#6b4a2a")
        return led

    def apply(self, img, t, fidx):
        W, H = self.W, self.H
        f = 1 + self.flicker * (math.sin(t * 7.1) * 0.5 + math.sin(t * 13.7 + 1) * 0.3 + math.sin(t * 2.3) * 0.2)
        img = img * f
        # warm backlit cast
        img = img * (1 - self.warmth) + img * np.array([1.08, 0.98, 0.82], np.float32) * self.warmth
        img = img * (1 + 0.06 * self.paper[..., None])
        img = img * self.vmask
        img = img + self.fine[fidx % 4][..., None] * 255 * self.grain * 0.25
        if self.ledge_on:
            lt = self.ledge_top
            sh = int(H * 0.025)  # shadow cast on the screen just above the ledge
            ramp = np.linspace(1.0, 0.55, sh, dtype=np.float32)[:, None, None]
            img[lt - sh:lt] *= ramp
            img[lt:] = self.ledge
        return img

# ----------------------------------------------------------------- lyrics (ASS)
def ass_time(s):
    s = max(0.0, s)
    h = int(s // 3600); m = int(s % 3600 // 60); sec = s % 60
    return f"{h}:{m:02d}:{sec:05.2f}"

def write_ass(path, lyrics, W, H, style):
    font = style.get("font", "Noto Sans Devanagari")
    size = int(style.get("size", round(H * 0.024)))
    mv = int(style.get("margin_v", round(H * 0.060)))
    outline = style.get("outline", 1.6); shadow = style.get("shadow", 3)
    fade = style.get("fade_ms", [120, 120])
    col = style.get("color", "&H00FFFFFF")
    lines = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        f"Style: Lyric,{font},{size},{col},&H00FFFFFF,&H78000000,&H8C000000,1,0,0,0,100,100,0,0,1,{outline},{shadow},8,{int(W*0.08)},{int(W*0.08)},{mv},1",
        "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    for L in lyrics:
        txt = L["text"].replace("\n", "\\N")
        lines.append(f"Dialogue: 0,{ass_time(L['start'])},{ass_time(L['end'])},Lyric,,0,0,0,,{{\\fad({fade[0]},{fade[1]})}}{txt}")
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")

# ----------------------------------------------------------------- beat snapping
def snap_to_beats(edl, audio, audio_start):
    try:
        import librosa
    except ImportError:
        print("[snap] librosa not installed - skipping beat snap"); return
    y, sr = librosa.load(audio, sr=22050, offset=audio_start)
    _, b = librosa.beat.beat_track(y=y, sr=sr)
    beats = librosa.frames_to_time(b, sr=sr)
    if len(beats) == 0:
        return
    shots = edl["shots"]
    for i in range(1, len(shots)):
        s = shots[i]["start"]
        nb = float(beats[np.argmin(np.abs(beats - s))])
        if abs(nb - s) < 0.35:
            shots[i]["start"] = round(nb, 3); shots[i - 1]["end"] = round(nb, 3)
    print("[snap] cuts snapped to beat grid (tempo ~%.0f BPM)" % (60 / np.median(np.diff(beats)) if len(beats) > 1 else 0))

# ----------------------------------------------------------------- main render
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("edl")
    ap.add_argument("--preview", action="store_true", help="half resolution, fast")
    ap.add_argument("--stills", default="", help="comma list of seconds; write PNGs + contact sheet only")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()

    edl_path = Path(a.edl).resolve()
    edl = json.loads(edl_path.read_text(encoding="utf-8"))
    base = edl_path.parent
    W, H = int(edl.get("width", 1080)), int(edl.get("height", 1920))
    if a.preview:
        W, H = W // 2, H // 2
    fps = int(edl.get("fps", 30))
    audio = edl.get("audio")
    if audio and not Path(audio).is_absolute():
        audio = str(base / audio)
    a_start = float(edl.get("audio_start", 0))
    shots = edl["shots"]
    # normalise shot timing (allow 'dur' instead of start/end)
    t = 0.0
    for s in shots:
        if "start" not in s: s["start"] = t
        if "end" not in s: s["end"] = s["start"] + float(s.get("dur", 3))
        t = s["end"]
    if edl.get("snap_to_beats") and audio:
        snap_to_beats(edl, audio, a_start)
    total = float(edl.get("duration") or shots[-1]["end"])
    N = int(round(total * fps))

    look = StageLook(W, H, edl)
    ov = Overlays(W, H)
    disc = make_tree_disc(int(H * 0.62))
    refl_cache = {}

    sources = {}
    def src(i):
        if i not in sources:
            s = shots[i]
            sources[i] = Source(s["src"], W, H, fps, float(s.get("src_in", 0)), float(s.get("speed", 1)),
                                tuple(s.get("focus", (0.5, 0.5))), base)
        return sources[i]
    alt_sources = {}

    def shot_frame(i, gt):
        s = shots[i]
        local_t = gt - s["start"]
        li = max(0, int(round(local_t * fps)))
        fr = src(i).get(li).copy()
        dur = max(1e-3, s["end"] - s["start"])
        fr = apply_motion(fr, s.get("motion", "none"), local_t / dur, gt, float(s.get("motion_amount", 1)))
        if s.get("reflection"):
            rc = s["reflection"]
            if i not in refl_cache:
                refl_cache[i] = Reflection(rc, W, H, seed=i + 1)
            alt = None
            if rc.get("src"):
                if i not in alt_sources:
                    alt_sources[i] = Source(rc["src"], W, H, fps, 0, 1, (0.5, 0.5), base)
                alt = alt_sources[i].get(li)
            fr = refl_cache[i].apply(fr, gt, alt)
        fr = ov.draw(fr, s.get("overlays", []), gt, local_t)
        return fr

    def frame_at(gt, fidx):
        # active shot
        i = next((k for k, s in enumerate(shots) if s["start"] <= gt < s["end"]), len(shots) - 1)
        out = None
        # transition into shot i (centred on its start) or into shot i+1
        for j in (i, i + 1):
            if j <= 0 or j >= len(shots):
                continue
            tr = shots[j].get("transition_in", {"type": "cut"})
            if isinstance(tr, str):
                tr = {"type": tr}
            typ = tr.get("type", "cut")
            if typ == "cut":
                continue
            d = float(tr.get("dur", {"tree_wipe": 1.2, "diya_fade": 0.9, "crossfade": 0.6, "light_bloom": 0.7}.get(typ, 0.6)))
            c = shots[j]["start"]
            if c - d / 2 <= gt < c + d / 2:
                u = (gt - (c - d / 2)) / d
                prev = shot_frame(j - 1, gt); nxt = shot_frame(j, gt)
                if typ == "tree_wipe":
                    out = tree_wipe(prev, nxt, u, disc)
                elif typ == "diya_fade":
                    out = diya_fade(prev, nxt, u, gt, look.ledge_top)
                elif typ == "light_bloom":
                    out = light_bloom(prev, nxt, u)
                else:
                    out = crossfade(prev, nxt, u)
                break
        if out is None:
            out = shot_frame(i, gt)
        # fade in from dark / out to dark at the very ends
        fi, fo = float(edl.get("fade_in", 0.4)), float(edl.get("fade_out", 0.8))
        k = min(1.0, gt / fi if fi > 0 else 1.0, (total - gt) / fo if fo > 0 else 1.0)
        if k < 1:
            out = out * max(0.0, k)
        out = look.apply(out, gt, fidx)
        return np.clip(out, 0, 255).astype(np.uint8)

    out_path = Path(a.out or edl.get("output", "puppet_reel.mp4"))
    if not out_path.is_absolute():
        out_path = base / out_path

    # --------------- stills mode
    if a.stills:
        times = [float(x) for x in a.stills.split(",") if x.strip()]
        stdir = out_path.with_suffix("").parent / (out_path.stem + "_stills")
        stdir.mkdir(parents=True, exist_ok=True)
        thumbs = []
        for tt in sorted(times):
            fidx = int(tt * fps)
            # sequential sources need re-open for random access
            for s_ in sources.values(): s_.close()
            sources.clear(); alt_sources.clear()
            img = frame_at(tt, fidx)
            p = stdir / f"t{tt:06.2f}.png"
            Image.fromarray(img).save(p)
            thumbs.append(Image.fromarray(img).resize((W // 3, H // 3)))
        cols = min(6, len(thumbs)); rows = math.ceil(len(thumbs) / cols)
        sheet = Image.new("RGB", (cols * (W // 3), rows * (H // 3)), (0, 0, 0))
        for k, th in enumerate(thumbs):
            sheet.paste(th, ((k % cols) * (W // 3), (k // cols) * (H // 3)))
        sheet.save(stdir / "contact_sheet.jpg", quality=88)
        print("stills ->", stdir, "(lyrics are burned only in full renders)")
        return

    # --------------- video mode
    work = Path(tempfile.mkdtemp(prefix="puppetreel_"))
    try:
        lyr = edl.get("lyrics", [])
        style = dict(edl.get("lyric_style", {}))
        if a.preview and "size" in style: style["size"] = int(style["size"] / 2)
        if a.preview and "margin_v" in style: style["margin_v"] = int(style["margin_v"] / 2)
        if FONT_DIR.exists():
            for f in FONT_DIR.iterdir():
                shutil.copy(f, work / f.name)
        for sysf in ("C:/Windows/Fonts/Nirmala.ttc", "C:/Windows/Fonts/NirmalaB.ttf"):
            if os.path.exists(sysf): shutil.copy(sysf, work / Path(sysf).name)
        vf = []
        if lyr:
            write_ass(work / "lyrics.ass", lyr, W, H, style)
            vf = ["-vf", "ass=lyrics.ass:fontsdir=."]
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
               "-r", str(fps), "-i", "-"]
        if audio:
            cmd += ["-ss", str(a_start), "-t", f"{total:.3f}", "-i", audio]
        cmd += vf + ["-map", "0:v"] + (["-map", "1:a"] if audio else [])
        cmd += ["-c:v", "libx264", "-preset", "medium" if not a.preview else "veryfast", "-crf", "18",
                "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
        if audio:
            cmd += ["-c:a", "aac", "-b:a", "192k", "-af",
                    f"afade=t=in:d=0.3,afade=t=out:st={max(0, total - 1.2):.2f}:d=1.2,loudnorm=I=-14:TP=-1.5:LRA=7"]
        cmd += ["-t", f"{total:.3f}", str(out_path)]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, cwd=str(work))
        for fidx in range(N):
            gt = fidx / fps
            proc.stdin.write(frame_at(gt, fidx).tobytes())
            if fidx % (fps * 5) == 0:
                print(f"  frame {fidx}/{N}  ({gt:5.1f}s)", flush=True)
        proc.stdin.close(); proc.wait()
        if proc.returncode != 0:
            sys.exit("ffmpeg failed")
        print("done ->", out_path)
    finally:
        for s_ in list(sources.values()) + list(alt_sources.values()):
            s_.close()
        shutil.rmtree(work, ignore_errors=True)

if __name__ == "__main__":
    main()
