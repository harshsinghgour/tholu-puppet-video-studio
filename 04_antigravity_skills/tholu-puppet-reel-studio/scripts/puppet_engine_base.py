"""
Tholu Puppet Reel Studio — Reusable Pure-Code Full-Motion skia-python Base Engine
Provides battle-tested primitives, grounded puppet math (seated=-58, kneeling=-60),
zero-tofu Latin numeric plaques (segoeuib.ttf), and a BasePuppetDirector harness
integrating puppet-bhajan-reel (StageLook, Reflection, Overlays, libass) + 30 FPS encoding.
"""
import math
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
from PIL import Image
import skia

PUPPET_SKILL = Path.home() / ".gemini" / "config" / "skills" / "puppet-bhajan-reel"
ANIM_SKILL = Path.home() / ".gemini" / "config" / "skills" / "kathamotion-animator"
for p in (PUPPET_SKILL / "scripts", ANIM_SKILL / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import compose_puppet_reel as cpr
from skeletal_camera_engine import extract_voiceover_envelope

_LATIN_FONT = Path(r"C:\Windows\Fonts\segoeuib.ttf")
if not _LATIN_FONT.exists():
    _LATIN_FONT = Path(r"C:\Windows\Fonts\arialbd.ttf")
LATIN_TF = skia.Typeface.MakeFromFile(str(_LATIN_FONT))


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, float(v)))


def ease(u: float) -> float:
    u = clamp(u)
    return u * u * (3.0 - 2.0 * u)


def c(hex_s: str, alpha: int = 255) -> int:
    h = hex_s.lstrip("#")
    return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), max(0, min(255, int(alpha))))


def shade(c1: str, c2: str, x0: float, y0: float, x1: float, y1: float, alpha: int = 248):
    p = skia.Paint(AntiAlias=True, Style=skia.Paint.kFill_Style)
    p.setShader(skia.GradientShader.MakeLinear(points=[(x0, y0), (x1, y1)], colors=[c(c1, alpha), c(c2, alpha)]))
    return p


def ink(w: float = 2.3, color: str = "#1c0e06", alpha: int = 238):
    return skia.Paint(
        AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w,
        StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join, Color=c(color, alpha),
    )


def dots(w: float = 2.5, gap: float = 8.2, color: str = "#f8ecd0", alpha: int = 225):
    p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, Color=c(color, alpha))
    p.setPathEffect(skia.DashPathEffect.Make([0.5, gap], 0.0))
    return p


def draw_rivet(canvas: skia.Canvas, x: float, y: float, r: float = 4.2):
    canvas.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Color=c("#2b160a", 230)))
    canvas.drawCircle(x, y, r * 0.62, skia.Paint(AntiAlias=True, Color=c("#d9a24c", 235)))
    canvas.drawCircle(x - r * 0.18, y - r * 0.18, r * 0.24, skia.Paint(AntiAlias=True, Color=c("#fff3cf", 220)))


def draw_control_rod(canvas: skia.Canvas, hx: float, hy: float, bottom_y: float = 1920.0, tilt_dx: float = 14.0, w: float = 4.8):
    bx = hx + tilt_dx
    canvas.drawLine(hx + 2, hy + 2, bx + 2, bottom_y, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w + 2.4, Color=c("#100703", 95)))
    canvas.drawLine(hx, hy, bx, bottom_y, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, Color=c("#2a160a", 242)))
    canvas.drawLine(hx - 1.0, hy, bx - 1.0, bottom_y, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=1.2, Color=c("#8a5d34", 150)))
    draw_rivet(canvas, hx, hy, 3.4)


def draw_sun_halo(canvas: skia.Canvas, cx: float, cy: float, r: float = 76.0, rot_deg: float = 0.0, glow_boost: float = 1.0, tint: str = "#f7cf6a"):
    canvas.save()
    canvas.translate(cx, cy)
    pg = skia.Paint(AntiAlias=True)
    pg.setShader(skia.GradientShader.MakeRadial(
        center=(0, 0), radius=r * 1.95,
        colors=[c("#fff3c4", int(min(230, 140 * glow_boost))), c(tint, int(min(155, 65 * glow_boost))), c(tint, 0)],
        positions=[0.0, 0.54, 1.0],
    ))
    canvas.drawCircle(0, 0, r * 1.95, pg)
    canvas.rotate(rot_deg)
    hp = skia.Path()
    for i in range(56):
        ang = (math.pi * i) / 28.0
        rr = r * 1.14 if i % 2 == 0 else r * 0.95
        hp.moveTo(math.cos(ang) * rr, math.sin(ang) * rr) if i == 0 else hp.lineTo(math.cos(ang) * rr, math.sin(ang) * rr)
    hp.close()
    canvas.drawPath(hp, shade(tint, "#b86d14", 0, -r, 0, r, 215))
    canvas.drawPath(hp, ink(1.7, "#5a2b09", 200))
    canvas.drawCircle(0, 0, r * 0.82, skia.Paint(AntiAlias=True, Color=c("#fae4a8", 165)))
    canvas.drawCircle(0, 0, r * 0.92, dots(2.5, 8.0, "#fff8e0", 235))
    canvas.restore()


def draw_number_plaque(canvas: skia.Canvas, num_str: str, cx: float, cy: float, size: float = 76.0, accent: str = "#ffd24a", alpha: float = 1.0, sub_tag: str = ""):
    """Zero-tofu carved bronze-crimson numeric plaque using Windows Segoe UI Bold (never Noto Devanagari for A-Z!)."""
    if alpha <= 0.02:
        return
    a = int(255 * clamp(alpha))
    font = skia.Font(LATIN_TF, size)
    sf = skia.Font(LATIN_TF, 24.0)
    tw, sw = font.measureText(num_str), (sf.measureText(sub_tag) if sub_tag else 0.0)
    pw = max(320.0, tw + 108.0, sw + 92.0)
    ph = size * 1.48 + (38.0 if sub_tag else 0.0)
    rect = skia.Rect.MakeXYWH(cx - pw * 0.5, cy - ph * 0.5, pw, ph)
    pg = skia.Paint(AntiAlias=True)
    pg.setShader(skia.GradientShader.MakeRadial(center=(cx, cy), radius=pw * 0.65, colors=[c(accent, int(110 * alpha)), c(accent, 0)], positions=[0.0, 1.0]))
    canvas.drawCircle(cx, cy, pw * 0.65, pg)
    canvas.drawRoundRect(rect, 22, 22, shade("#4a140c", "#1c0806", cx, cy - ph * 0.5, cx, cy + ph * 0.5, int(238 * alpha)))
    canvas.drawRoundRect(rect, 22, 22, ink(4.0, accent, a))
    canvas.drawRoundRect(skia.Rect.MakeXYWH(rect.left() + 8, rect.top() + 8, pw - 16, ph - 16), 16, 16, dots(2.4, 9.0, "#fff4d0", int(215 * alpha)))
    ty = cy + size * 0.28 - (14.0 if sub_tag else 0.0)
    tx = cx - tw * 0.5
    canvas.drawString(num_str, tx, ty + 3, font, ink(7.0, "#140602", a))
    canvas.drawString(num_str, tx, ty, font, shade("#fffbe0", accent, cx, ty - size * 0.8, cx, ty + 6, a))
    if sub_tag:
        canvas.drawString(sub_tag, cx - sw * 0.5, cy + ph * 0.5 - 20, sf, skia.Paint(AntiAlias=True, Color=c("#ffeec4", int(235 * alpha))))


class BasePuppetDirector:
    """Drop-in 1080x1920 @ 30 FPS director harness: override `render_scene(scene_id, t, u, audio)`."""

    def __init__(self, vo_wav: Path, audio_wav: Path, duration: float, scenes: list, lyrics: list, fps: int = 30, seed: int = 108):
        self.W, self.H, self.FPS = 1080, 1920, fps
        self.duration = duration
        self.total_frames = int(round(duration * fps))
        self.scenes = scenes
        self.lyrics = lyrics
        self.audio_wav = Path(audio_wav)

        self.vo_env = extract_voiceover_envelope(str(vo_wav), fps=fps, total_frames=self.total_frames)
        self.surface = skia.Surface(self.W, self.H)
        self._info = skia.ImageInfo.Make(self.W, self.H, skia.ColorType.kRGBA_8888_ColorType, skia.AlphaType.kUnpremul_AlphaType)
        self._buf = np.zeros((self.H, self.W, 4), dtype=np.uint8)

        self.stage_look = cpr.StageLook(self.W, self.H, {
            "stage_ledge": {"enabled": True, "height": 0.18},
            "grain": 0.065, "vignette": 0.36, "lamp_flicker": 0.024, "warmth": 0.06,
        })
        self.tree_disc = cpr.make_tree_disc(int(self.H * 0.62))
        self.overlays = cpr.Overlays(self.W, self.H, seed=seed)
        self.refl_hook = cpr.Reflection({"mode": "cosmic", "waterline": 0.565, "stars": 30}, self.W, self.H, seed=seed + 1)
        self.refl_finale = cpr.Reflection({"mode": "cosmic", "waterline": 0.565, "stars": 36}, self.W, self.H, seed=seed + 2)

        rng = np.random.default_rng(seed)
        self.embers = [(rng.uniform(40, self.W - 40), rng.uniform(0, 1.0), rng.uniform(28, 72), rng.uniform(3.5, 9.0), rng.uniform(0, 6.28)) for _ in range(30)]
        self.stars = [(rng.uniform(35, self.W - 35), rng.uniform(45, self.H * 0.52), rng.uniform(0, 6.28), rng.uniform(1.6, 3.6), rng.random() < 0.42) for _ in range(44)]

    def draw_embers(self, canvas: skia.Canvas, t: float, tint: str = "#ffd26e"):
        for x0, ph, spd, rad, wph in self.embers:
            u = (ph + t * (spd / self.H)) % 1.0
            y = self.H * 0.82 - u * (self.H * 0.78)
            x = x0 + 24.0 * math.sin(t * 1.4 + wph)
            a = int(165 * math.sin(u * math.pi))
            p = skia.Paint(AntiAlias=True)
            p.setShader(skia.GradientShader.MakeRadial(center=(x, y), radius=rad * 2.2, colors=[c("#fff6d4", a), c(tint, int(a * 0.5)), c(tint, 0)], positions=[0.0, 0.45, 1.0]))
            canvas.drawCircle(x, y, rad * 2.2, p)

    def draw_stars(self, canvas: skia.Canvas, t: float, max_y: float = 0.52):
        for sx, sy, ph, sz, is_cross in self.stars:
            if sy > self.H * max_y:
                continue
            a = int(235 * (0.45 + 0.55 * math.sin(t * 2.6 + ph)))
            if is_cross:
                p, L = ink(2.0, "#eef6ff", a), sz * 3.0
                canvas.drawLine(sx - L, sy, sx + L, sy, p)
                canvas.drawLine(sx, sy - L, sx, sy + L, p)
            else:
                canvas.drawCircle(sx, sy, sz, skia.Paint(AntiAlias=True, Color=c("#fff6dd", a)))

    def surface_to_rgb_f32(self) -> np.ndarray:
        img = self.surface.makeImageSnapshot()
        img.readPixels(self._info, self._buf, self.W * 4)
        return self._buf[:, :, :3].astype(np.float32)

    def render_scene(self, scene_id: str, t: float, u: float, audio: float) -> np.ndarray:
        raise NotImplementedError("Subclasses must implement render_scene()")

    def _eval_scene(self, idx: int, gt: float, fidx: int) -> np.ndarray:
        st, et, sid, _, _ = self.scenes[idx]
        return self.render_scene(sid, gt, clamp((gt - st) / max(0.05, et - st)), float(self.vo_env[min(fidx, len(self.vo_env) - 1)]))

    def frame_at(self, gt: float, fidx: int) -> np.ndarray:
        i = next((k for k, s in enumerate(self.scenes) if s[0] <= gt < s[1]), len(self.scenes) - 1)
        out = None
        for j in (i, i + 1):
            if j <= 0 or j >= len(self.scenes):
                continue
            ct, _, _, typ, d = self.scenes[j]
            if typ == "cut" or d <= 0:
                continue
            if ct - d / 2 <= gt < ct + d / 2:
                u = (gt - (ct - d / 2)) / d
                prev, nxt = self._eval_scene(j - 1, gt, fidx), self._eval_scene(j, gt, fidx)
                out = cpr.tree_wipe(prev, nxt, u, self.tree_disc) if typ == "tree_wipe" else (
                    cpr.diya_fade(prev, nxt, u, gt, self.stage_look.ledge_top) if typ == "diya_fade" else (
                        cpr.light_bloom(prev, nxt, u) if typ == "light_bloom" else cpr.crossfade(prev, nxt, u)
                    )
                )
                break
        if out is None:
            out = self._eval_scene(i, gt, fidx)
        k = min(1.0, gt / 0.45, (self.duration - gt) / 0.85)
        if k < 1.0:
            out = out * max(0.0, k)
        return np.clip(self.stage_look.apply(out, gt, fidx), 0, 255).astype(np.uint8)

    def render_preview(self, times: list, out_dir: Path, sheet_path: Path, prefix: str = "prev"):
        out_dir.mkdir(parents=True, exist_ok=True)
        thumbs = []
        t0 = time.time()
        for tt in times:
            fidx = min(self.total_frames - 1, int(round(tt * self.FPS)))
            pil = Image.fromarray(self.frame_at(tt, fidx))
            pil.save(out_dir / f"{prefix}_t{tt:05.2f}.png")
            thumbs.append(pil.resize((self.W // 3, self.H // 3), Image.Resampling.LANCZOS))
        cols, rows = 5, max(1, math.ceil(len(thumbs) / 5))
        sheet = Image.new("RGB", (cols * (self.W // 3), rows * (self.H // 3)), (10, 8, 6))
        for k, th in enumerate(thumbs):
            sheet.paste(th, ((k % cols) * (self.W // 3), (k // cols) * (self.H // 3)))
        sheet.save(sheet_path, quality=92)
        print(f"Rendered {len(thumbs)} preview frames in {time.time() - t0:.2f}s -> {sheet_path}")

    def render_mp4(self, out_mp4: Path, copy_to: Path | None = None, margin_v: int = 255):
        work = Path(tempfile.mkdtemp(prefix="tholu_render_"))
        try:
            for f in (PUPPET_SKILL / "resources" / "fonts").iterdir():
                shutil.copy(f, work / f.name)
            cpr.write_ass(work / "lyrics.ass", self.lyrics, self.W, self.H, {
                "font": "Noto Sans Devanagari", "size": 48, "margin_v": margin_v,
                "outline": 2.0, "shadow": 3.5, "fade_ms": [120, 120],
            })
            cmd = [
                "ffmpeg", "-v", "error", "-y",
                "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{self.W}x{self.H}", "-r", str(self.FPS), "-i", "-",
                "-t", f"{self.duration:.3f}", "-i", str(self.audio_wav),
                "-vf", "ass=lyrics.ass:fontsdir=.", "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-profile:v", "high",
                "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "192k",
                "-af", f"afade=t=in:d=0.3,afade=t=out:st={self.duration - 1.2:.2f}:d=1.2,loudnorm=I=-14:TP=-1.5:LRA=7",
                "-t", f"{self.duration:.3f}", str(out_mp4),
            ]
            proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, cwd=str(work))
            t0 = time.time()
            for fidx in range(self.total_frames):
                gt = fidx / float(self.FPS)
                proc.stdin.write(self.frame_at(gt, fidx).tobytes())
                if fidx % 150 == 0 or fidx == self.total_frames - 1:
                    fps_e = (fidx + 1) / max(0.1, time.time() - t0)
                    eta = (self.total_frames - fidx - 1) / max(0.1, fps_e)
                    print(f"  [RENDER] {fidx + 1}/{self.total_frames} ({gt:5.1f}s) | {fps_e:.2f} fps | ETA={eta:.0f}s", flush=True)
            proc.stdin.close()
            if proc.wait() != 0:
                raise RuntimeError("ffmpeg encode failed")
            if copy_to:
                shutil.copy2(out_mp4, copy_to)
            print(f"SUCCESS ({out_mp4.stat().st_size / (1024 * 1024):.2f} MB) -> {out_mp4}")
        finally:
            shutil.rmtree(work, ignore_errors=True)
