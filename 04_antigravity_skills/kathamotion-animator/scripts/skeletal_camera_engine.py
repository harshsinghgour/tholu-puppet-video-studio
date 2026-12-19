import os
import math
import subprocess
import numpy as np
import cv2
from PIL import Image, ImageChops, ImageEnhance

# ==============================================================================
# KATHAMOTION STUDIO ANIMATION ENGINE (OpenCV Sub-Pixel + Audio Envelope + Camera)
# ==============================================================================

def ease_in_out_cubic(u: float) -> float:
    u = max(0.0, min(1.0, float(u)))
    return 4.0 * u * u * u if u < 0.5 else 1.0 - math.pow(-2.0 * u + 2.0, 3) / 2.0

def ease_out_back(u: float, overshoot: float = 1.35) -> float:
    u = max(0.0, min(1.0, float(u)))
    c1 = overshoot
    c3 = c1 + 1.0
    return 1.0 + c3 * math.pow(u - 1.0, 3) + c1 * math.pow(u - 1.0, 2)

def extract_voiceover_envelope(audio_path: str, fps: int, total_frames: int) -> np.ndarray:
    """
    Extracts a smoothed per-frame RMS voice energy envelope in [0.0, 1.0]
    from any MP3/WAV voiceover so characters gesture, nod, and pulse their
    divine halos in exact sync with the narrator's voice!
    """
    if not os.path.exists(audio_path):
        return np.full(total_frames, 0.5, dtype=np.float32)

    sr = 16000
    cmd = [
        "ffmpeg", "-y", "-i", audio_path,
        "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"
    ]
    try:
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=True)
        samples = np.frombuffer(proc.stdout, dtype=np.float32)
    except Exception:
        return np.full(total_frames, 0.5, dtype=np.float32)

    samples_per_frame = max(1, int(sr / float(fps)))
    env = np.zeros(total_frames, dtype=np.float32)
    for f_i in range(total_frames):
        s0 = f_i * samples_per_frame
        s1 = min(len(samples), s0 + samples_per_frame)
        if s1 > s0:
            rms = float(np.sqrt(np.mean(np.square(samples[s0:s1]))))
            env[f_i] = rms

    # Smooth with a 5-frame Gaussian-like kernel for fluid organic motion
    kernel = np.array([0.1, 0.2, 0.4, 0.2, 0.1], dtype=np.float32)
    env_smooth = np.convolve(env, kernel, mode="same")
    p95 = float(np.percentile(env_smooth, 95)) if len(env_smooth) > 0 else 1.0
    if p95 > 1e-5:
        env_smooth = np.clip(env_smooth / p95, 0.0, 1.0)
    return env_smooth

def composite_subpixel_rgba(
    canvas_pil: Image.Image,
    sprite_pil: Image.Image,
    x: float,
    y: float,
    scale_x: float = 1.0,
    scale_y: float = 1.0,
    angle_deg: float = 0.0,
    pivot_ratio: tuple = (0.5, 0.65),
    opacity: float = 1.0,
) -> None:
    """
    Transforms `sprite_pil` with true sub-pixel floating-point translation (x, y),
    anisotropic breathing scale (scale_x, scale_y), and smooth rotation (angle_deg)
    using OpenCV `cv2.warpAffine(..., flags=cv2.INTER_LINEAR)` and composites it
    onto `canvas_pil` with zero integer stepping jitter!
    """
    if opacity <= 0.01:
        return
    sw, sh = sprite_pil.size
    cw, ch = canvas_pil.size

    # Pivot inside sprite
    px = sw * pivot_ratio[0]
    py = sh * pivot_ratio[1]

    # Build 2x3 affine matrix mapping sprite coords -> canvas coords
    rad = math.radians(angle_deg)
    cos_a = math.cos(rad)
    sin_a = math.sin(rad)

    m00 = cos_a * scale_x
    m01 = -sin_a * scale_y
    m10 = sin_a * scale_x
    m11 = cos_a * scale_y

    # Target position of pivot on canvas is (x + px, y + py)
    tx = (x + px) - (m00 * px + m01 * py)
    ty = (y + py) - (m10 * px + m11 * py)

    # Compute tight bounding box on canvas to keep warpAffine ultra-fast
    corners = np.array([[0, 0], [sw, 0], [sw, sh], [0, sh]], dtype=np.float32)
    M_full = np.array([[m00, m01, tx], [m10, m11, ty]], dtype=np.float32)
    transformed_corners = (corners @ M_full[:, :2].T) + M_full[:, 2]

    bx0 = max(0, int(math.floor(np.min(transformed_corners[:, 0])) - 4))
    by0 = max(0, int(math.floor(np.min(transformed_corners[:, 1])) - 4))
    bx1 = min(cw, int(math.ceil(np.max(transformed_corners[:, 0])) + 4))
    by1 = min(ch, int(math.ceil(np.max(transformed_corners[:, 1])) + 4))

    bw = bx1 - bx0
    bh = by1 - by0
    if bw <= 2 or bh <= 2:
        return

    M_crop = np.array([[m00, m01, tx - bx0], [m10, m11, ty - by0]], dtype=np.float32)
    src_arr = np.array(sprite_pil, dtype=np.uint8)

    # Pre-multiply RGB by Alpha before linear interpolation to prevent dark fringes
    alpha_f = src_arr[:, :, 3:4].astype(np.float32) / 255.0
    premult = np.concatenate([src_arr[:, :, :3].astype(np.float32) * alpha_f, src_arr[:, :, 3:4].astype(np.float32)], axis=-1)

    warped = cv2.warpAffine(
        premult, M_crop, (bw, bh),
        flags=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=(0.0, 0.0, 0.0, 0.0)
    )

    w_alpha = warped[:, :, 3:4]
    if opacity < 0.999:
        w_alpha *= float(opacity)
        warped[:, :, :3] *= float(opacity)

    # Un-premultiply safely
    safe_a = np.where(w_alpha > 1.0, w_alpha / 255.0, 1.0)
    out_rgb = np.clip(warped[:, :, :3] / safe_a, 0.0, 255.0).astype(np.uint8)
    out_a = np.clip(w_alpha, 0.0, 255.0).astype(np.uint8)
    patch_pil = Image.fromarray(np.concatenate([out_rgb, out_a], axis=-1), mode="RGBA")

    canvas_pil.alpha_composite(patch_pil, (bx0, by0))

def apply_camera_zoom_pan(
    canvas_pil: Image.Image,
    zoom: float = 1.0,
    pan_x: float = 0.0,
    pan_y: float = 0.0,
    roll_deg: float = 0.0,
) -> Image.Image:
    """
    Applies a smooth sub-pixel 2.5D camera zoom (Ken Burns push-in/pull-out),
    pan, and subtle Dutch roll using OpenCV `cv2.warpAffine`.
    """
    if abs(zoom - 1.0) < 1e-4 and abs(pan_x) < 0.1 and abs(pan_y) < 0.1 and abs(roll_deg) < 0.02:
        return canvas_pil

    w, h = canvas_pil.size
    cx, cy = w * 0.5 + pan_x, h * 0.5 + pan_y
    M = cv2.getRotationMatrix2D((cx, cy), roll_deg, zoom)
    M[0, 2] += (w * 0.5 - cx)
    M[1, 2] += (h * 0.5 - cy)

    arr = np.array(canvas_pil, dtype=np.uint8)
    warped = cv2.warpAffine(arr, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    return Image.fromarray(warped, mode=canvas_pil.mode)

def blend_scene_transition(
    frame_a: Image.Image,
    frame_b: Image.Image,
    u: float,
    golden_bloom: bool = True
) -> Image.Image:
    """
    Smoothly cross-dissolves from `frame_a` to `frame_b` with `ease_in_out_cubic(u)`
    and an optional warm golden Deepa light-bloom peak at `u = 0.5`.
    """
    u_ease = ease_in_out_cubic(u)
    blended = Image.blend(frame_a.convert("RGBA"), frame_b.convert("RGBA"), u_ease)
    if golden_bloom:
        bloom_strength = math.sin(u_ease * math.pi) * 0.18
        if bloom_strength > 0.01:
            enhancer = ImageEnhance.Brightness(blended)
            blended = enhancer.enhance(1.0 + bloom_strength)
    return blended

class GoldenPranaParticleSystem:
    """
    Continuous rising golden Deepa embers & sacred fireflies that drift smoothly
    across the 1080x1920 stage without resetting on scene cuts.
    """
    def __init__(self, count: int = 38, w: int = 1080, h: int = 1920, seed: int = 108):
        rng = np.random.default_rng(seed)
        self.w = w
        self.h = h
        self.x0 = rng.uniform(60, w - 60, size=count)
        self.y0 = rng.uniform(180, h - 180, size=count)
        self.vy = rng.uniform(28.0, 68.0, size=count)
        self.amp_x = rng.uniform(14.0, 38.0, size=count)
        self.freq_x = rng.uniform(0.9, 2.2, size=count)
        self.phase = rng.uniform(0.0, 2 * math.pi, size=count)
        self.radius = rng.integers(3, 8, size=count)

    def render_onto(self, canvas_pil: Image.Image, t: float, audio_boost: float = 0.0) -> None:
        arr = np.array(canvas_pil, dtype=np.uint8)
        for i in range(len(self.x0)):
            px = int((self.x0[i] + self.amp_x[i] * math.sin(t * self.freq_x[i] + self.phase[i])) % self.w)
            py = int((self.y0[i] - t * self.vy[i]) % (self.h - 240)) + 120
            r = int(self.radius[i])
            pulse = 0.55 + 0.45 * math.sin(t * 4.5 + self.phase[i]) + 0.25 * audio_boost
            alpha = min(235, int(175 * pulse))
            # Draw warm golden glow circle + bright pearl core via OpenCV
            cv2.circle(arr, (px, py), r + 3, (245, 198, 86, alpha // 2), -1, lineType=cv2.LINE_AA)
            cv2.circle(arr, (px, py), max(2, r - 1), (255, 246, 218, alpha), -1, lineType=cv2.LINE_AA)
        canvas_pil.paste(Image.fromarray(arr, mode="RGBA"))
