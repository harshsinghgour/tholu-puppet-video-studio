import shutil
import subprocess
import tempfile
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

PROJECT_DIR = Path.home() / ".gemini" / "antigravity" / "scratch" / "trishul_rahasya"
ARTIFACT_DIR = Path.home() / ".gemini" / "antigravity" / "brain" / "YOUR_BRAIN_SESSION_ID"
DOWNLOADS = Path.home() / "Downloads"
FONT_DIR = Path.home() / ".gemini" / "config" / "skills" / "puppet-bhajan-reel" / "resources" / "fonts"

RAW_COVER_9x16 = ARTIFACT_DIR / "trishul_rahasya_cover_v3_1797076357037.jpg"
RAW_THUMB_16x9 = ARTIFACT_DIR / "trishul_rahasya_thumbnail_final_1797076316481.jpg"


def render_libass_mask(text: str, W: int, H: int, font_size: int, cx: int, cy: int, bold: int = -1) -> np.ndarray:
    """Render 100% HarfBuzz-shaped Shuddh Devanagari white alpha mask via ffmpeg libass (Spacing=0!)."""
    work = Path(tempfile.mkdtemp(prefix="ass_mask_tr_"))
    try:
        for f in FONT_DIR.iterdir():
            shutil.copy(f, work / f.name)
        ass_content = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Mask,Noto Sans Devanagari,{font_size},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,{bold},0,0,0,100,100,0,0,1,0,0,5,10,10,10,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:00:01.00,Mask,,0,0,0,,{{\\an5\\pos({cx},{cy})}}{text}
"""
        (work / "mask.ass").write_text(ass_content, encoding="utf-8")
        out_png = work / "mask.png"
        cmd = [
            "ffmpeg", "-v", "error", "-y",
            "-f", "lavfi", "-i", f"color=c=black:s={W}x{H}:d=0.1",
            "-vf", "ass=mask.ass:fontsdir=.",
            "-frames:v", "1", str(out_png),
        ]
        subprocess.run(cmd, cwd=str(work), check=True)
        return np.array(Image.open(out_png).convert("L"), dtype=np.float32) / 255.0
    finally:
        shutil.rmtree(work, ignore_errors=True)


def composite_styled_text(
    canvas_rgba: Image.Image,
    text: str,
    font_size: int,
    cx: int,
    cy: int,
    fill_top: tuple,
    fill_mid: tuple,
    fill_bot: tuple,
    stroke_px: int = 8,
    stroke_col: tuple = (20, 8, 2),
    glow_col: tuple = (255, 165, 30),
    glow_strength: float = 0.55,
    shadow_offset: tuple = (0, 10),
    shadow_blur: int = 16,
    pill: dict | None = None,
) -> Image.Image:
    W, H = canvas_rgba.size
    mask = render_libass_mask(text, W, H, font_size, cx, cy)
    ys, xs = np.where(mask > 0.15)
    if len(ys) == 0:
        return canvas_rgba
    y0, y1 = int(ys.min()), int(ys.max())
    x0, x1 = int(xs.min()), int(xs.max())

    if pill is not None:
        pad_x = pill.get("pad_x", 44)
        pad_y = pill.get("pad_y", 16)
        rad = pill.get("radius", 24)
        box = [x0 - pad_x, y0 - pad_y, x1 + pad_x, y1 + pad_y]
        sh_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh_layer).rounded_rectangle([box[0], box[1] + 8, box[2], box[3] + 8], radius=rad, fill=(0, 0, 0, 190))
        sh_layer = sh_layer.filter(ImageFilter.GaussianBlur(14))
        canvas_rgba = Image.alpha_composite(canvas_rgba, sh_layer)

        p_mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(p_mask).rounded_rectangle(box, radius=rad, fill=255)
        grad = np.zeros((H, W, 4), dtype=np.uint8)
        ph = max(1, box[3] - box[1])
        c_top = np.array(pill.get("bg_top", (205, 34, 18)), dtype=np.float32)
        c_bot = np.array(pill.get("bg_bot", (112, 12, 8)), dtype=np.float32)
        for yy in range(max(0, box[1]), min(H, box[3] + 1)):
            u = (yy - box[1]) / float(ph)
            col = (c_top * (1 - u) + c_bot * u).astype(np.uint8)
            grad[yy, max(0, box[0]):min(W, box[2] + 1), :3] = col
            grad[yy, max(0, box[0]):min(W, box[2] + 1), 3] = 242
        p_img = Image.fromarray(grad)
        p_img.putalpha(Image.fromarray((np.array(p_mask) * 0.96).astype(np.uint8)))
        canvas_rgba = Image.alpha_composite(canvas_rgba, p_img)

        rim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(rim).rounded_rectangle(box, radius=rad, outline=pill.get("border", (255, 214, 96, 245)), width=pill.get("border_w", 4))
        canvas_rgba = Image.alpha_composite(canvas_rgba, rim)

    if glow_strength > 0:
        g_u8 = (mask * 255).astype(np.uint8)
        g_blur = cv2.GaussianBlur(g_u8, (0, 0), sigmaX=20, sigmaY=20).astype(np.float32) / 255.0
        g_rgba = np.zeros((H, W, 4), dtype=np.uint8)
        g_rgba[..., 0], g_rgba[..., 1], g_rgba[..., 2] = glow_col
        g_rgba[..., 3] = np.clip(g_blur * 255.0 * glow_strength, 0, 255).astype(np.uint8)
        canvas_rgba = Image.alpha_composite(canvas_rgba, Image.fromarray(g_rgba))

    k_dil = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (stroke_px * 2 + 1, stroke_px * 2 + 1))
    dilated = cv2.dilate((mask * 255).astype(np.uint8), k_dil)
    sh_arr = np.roll(np.roll(dilated, shift=shadow_offset[1], axis=0), shift=shadow_offset[0], axis=1)
    sh_blur = cv2.GaussianBlur(sh_arr, (0, 0), sigmaX=shadow_blur, sigmaY=shadow_blur)
    sh_rgba = np.zeros((H, W, 4), dtype=np.uint8)
    sh_rgba[..., 3] = np.clip(sh_blur.astype(np.float32) * 0.92, 0, 255).astype(np.uint8)
    canvas_rgba = Image.alpha_composite(canvas_rgba, Image.fromarray(sh_rgba))

    st_rgba = np.zeros((H, W, 4), dtype=np.uint8)
    st_rgba[..., 0], st_rgba[..., 1], st_rgba[..., 2], st_rgba[..., 3] = stroke_col[0], stroke_col[1], stroke_col[2], dilated
    canvas_rgba = Image.alpha_composite(canvas_rgba, Image.fromarray(st_rgba))

    fill_rgba = np.zeros((H, W, 4), dtype=np.uint8)
    th = max(1, y1 - y0)
    c0, c1, c2 = np.array(fill_top, np.float32), np.array(fill_mid, np.float32), np.array(fill_bot, np.float32)
    for yy in range(y0, y1 + 1):
        u = (yy - y0) / float(th)
        col = (c0 * (1 - u / 0.48) + c1 * (u / 0.48)) if u < 0.48 else (c1 * (1 - (u - 0.48) / 0.52) + c2 * ((u - 0.48) / 0.52))
        fill_rgba[yy, x0:x1 + 1, :3] = np.clip(col, 0, 255).astype(np.uint8)
    fill_rgba[..., 3] = np.clip(mask * 255.0, 0, 255).astype(np.uint8)
    return Image.alpha_composite(canvas_rgba, Image.fromarray(fill_rgba))


def clean_second_crescent(rgb: np.ndarray) -> np.ndarray:
    """Surgically remove the tiny duplicate right-side crescent moon on Mahadev's Jata via cv2.inpaint."""
    H, W = rgb.shape[:2]
    # Exact localized ROI around the small extra right-side crescent inside Mahadev's dark-brown Jata hair
    x0, x1 = int(W * 0.558), int(W * 0.618)
    y0, y1 = int(H * 0.276), int(H * 0.312)
    roi = rgb[y0:y1, x0:x1]
    gray = cv2.cvtColor(roi, cv2.COLOR_RGB2GRAY)
    mask_roi = (gray > 145).astype(np.uint8) * 255
    mask_roi = cv2.dilate(mask_roi, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    full_mask = np.zeros((H, W), dtype=np.uint8)
    full_mask[y0:y1, x0:x1] = mask_roi
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    inpainted = cv2.inpaint(bgr, full_mask, 5, cv2.INPAINT_TELEA)
    return cv2.cvtColor(inpainted, cv2.COLOR_BGR2RGB)


def build_cover_9x16():
    W, H = 1080, 1920
    base = Image.open(RAW_COVER_9x16).convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
    arr_clean = clean_second_crescent(np.array(base, dtype=np.uint8))
    Image.fromarray(arr_clean).save(DOWNLOADS / "trishul_ka_rahasya_COVER_9x16_CLEAN.jpg", quality=96, subsampling=0)

    arr = arr_clean.astype(np.float32)
    yy = np.linspace(0, 1, H)[:, None, None]
    top_vig = 1.0 - 0.34 * np.clip((0.28 - yy) / 0.28, 0.0, 1.0) ** 1.6
    bot_vig = 1.0 - 0.32 * np.clip((yy - 0.88) / 0.12, 0.0, 1.0) ** 1.4
    arr = np.clip(arr * top_vig * bot_vig, 0, 255).astype(np.uint8)
    img = Image.fromarray(arr).convert("RGBA")

    # 1) Top Fiery Crimson-Gold Pill Badge
    img = composite_styled_text(
        img, "त्रिशूल का रहस्य", font_size=50, cx=540, cy=135,
        fill_top=(255, 252, 232), fill_mid=(255, 230, 140), fill_bot=(245, 185, 55),
        stroke_px=4, stroke_col=(55, 8, 4), glow_strength=0.25, shadow_blur=8,
        pill={"pad_x": 46, "pad_y": 14, "radius": 28, "border_w": 4},
    )
    # 2) Giant High-CTR 2-Line Hindi Hook Headline in Clean Starry Top Sky
    img = composite_styled_text(
        img, "शिव जी का त्रिशूल", font_size=98, cx=540, cy=264,
        fill_top=(255, 255, 255), fill_mid=(255, 248, 232), fill_bot=(232, 218, 195),
        stroke_px=9, stroke_col=(18, 8, 4), glow_col=(255, 195, 70), glow_strength=0.48,
        shadow_offset=(0, 12), shadow_blur=18,
    )
    img = composite_styled_text(
        img, "कैसे बना था?", font_size=122, cx=540, cy=386,
        fill_top=(255, 252, 210), fill_mid=(255, 206, 48), fill_bot=(232, 112, 8),
        stroke_px=10, stroke_col=(24, 8, 2), glow_col=(255, 145, 15), glow_strength=0.74,
        shadow_offset=(0, 12), shadow_blur=20,
    )
    # 3) Bottom Carved Wood Ledge Tag + Handle
    img = composite_styled_text(
        img, "सूर्य के तेज से बना महाअस्त्र", font_size=44, cx=540, cy=1792,
        fill_top=(255, 244, 204), fill_mid=(250, 202, 82), fill_bot=(206, 124, 24),
        stroke_px=4, stroke_col=(16, 7, 2), glow_col=(255, 160, 40), glow_strength=0.35,
        shadow_offset=(0, 6), shadow_blur=10,
    )
    img = composite_styled_text(
        img, "@yourhandle", font_size=30, cx=540, cy=1860,
        fill_top=(240, 224, 190), fill_mid=(218, 186, 132), fill_bot=(175, 138, 86),
        stroke_px=3, stroke_col=(12, 6, 2), glow_strength=0.15, shadow_offset=(0, 4), shadow_blur=6,
    )

    out_dl = DOWNLOADS / "trishul_ka_rahasya_REEL_COVER_9x16.jpg"
    out_art = ARTIFACT_DIR / "trishul_ka_rahasya_reel_cover_9x16_final.jpg"
    rgb_out = img.convert("RGB")
    rgb_out.save(out_dl, quality=96, subsampling=0)
    rgb_out.save(out_art, quality=95, subsampling=0)
    print(f"Saved 9:16 Cover -> {out_dl}")


def build_thumbnail_16x9():
    W, H = 1920, 1080
    base = Image.open(RAW_THUMB_16x9).convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
    shutil.copy2(RAW_THUMB_16x9, DOWNLOADS / "trishul_ka_rahasya_THUMBNAIL_16x9_CLEAN.jpg")
    arr = np.array(base, dtype=np.float32)
    Y, X = np.ogrid[:H, :W]
    d_top = np.sqrt(((X - 880.0) / 420.0) ** 2 + ((Y - 220.0) / 240.0) ** 2)
    pocket = 1.0 - 0.30 * np.clip(1.0 - d_top, 0.0, 1.0) ** 1.5
    arr = np.clip(arr * pocket[..., None], 0, 255).astype(np.uint8)
    img = Image.fromarray(arr).convert("RGBA")

    # 1) Top-Center Crimson-Gold Pill right in giant starry night gap (`cx = 885`)
    img = composite_styled_text(
        img, "त्रिशूल का रहस्य", font_size=48, cx=885, cy=88,
        fill_top=(255, 252, 232), fill_mid=(255, 232, 145), fill_bot=(245, 182, 48),
        stroke_px=4, stroke_col=(52, 8, 4), glow_strength=0.25, shadow_blur=8,
        pill={"pad_x": 42, "pad_y": 14, "radius": 24, "border_w": 4},
    )
    # 2) Giant Stacked 2-Line YouTube Hero Title (100% inside starry sky gap — ZERO overlap!)
    img = composite_styled_text(
        img, "शिव जी का त्रिशूल", font_size=88, cx=885, cy=200,
        fill_top=(255, 255, 255), fill_mid=(255, 248, 234), fill_bot=(228, 214, 190),
        stroke_px=10, stroke_col=(16, 6, 2), glow_col=(255, 190, 60), glow_strength=0.45,
        shadow_offset=(0, 10), shadow_blur=18,
    )
    img = composite_styled_text(
        img, "कैसे बना था?", font_size=122, cx=885, cy=322,
        fill_top=(255, 254, 214), fill_mid=(255, 208, 42), fill_bot=(232, 106, 6),
        stroke_px=12, stroke_col=(22, 6, 2), glow_col=(255, 140, 10), glow_strength=0.80,
        shadow_offset=(0, 12), shadow_blur=22,
    )
    # 3) Bottom-Center Fiery Hook Tag (clean dark pocket below solar fire stream!)
    img = composite_styled_text(
        img, "सूर्य के तेज का सच!", font_size=50, cx=1100, cy=868,
        fill_top=(255, 250, 224), fill_mid=(255, 224, 118), fill_bot=(255, 166, 36),
        stroke_px=5, stroke_col=(48, 6, 2), glow_col=(255, 95, 15), glow_strength=0.55,
        shadow_offset=(0, 8), shadow_blur=12,
        pill={"pad_x": 40, "pad_y": 14, "radius": 22, "bg_top": (195, 28, 12), "bg_bot": (98, 10, 6), "border_w": 4},
    )

    out_dl = DOWNLOADS / "trishul_ka_rahasya_YOUTUBE_THUMBNAIL_16x9.jpg"
    out_art = ARTIFACT_DIR / "trishul_ka_rahasya_youtube_thumbnail_16x9_final.jpg"
    rgb_out = img.convert("RGB")
    rgb_out.save(out_dl, quality=96, subsampling=0)
    rgb_out.save(out_art, quality=95, subsampling=0)
    print(f"Saved 16:9 Thumbnail -> {out_dl}")


if __name__ == "__main__":
    build_cover_9x16()
    build_thumbnail_16x9()
