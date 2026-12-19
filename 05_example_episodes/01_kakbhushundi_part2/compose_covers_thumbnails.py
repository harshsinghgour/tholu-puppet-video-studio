import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

PROJECT_DIR = Path.home() / ".gemini" / "antigravity" / "scratch" / "kakbhushundi_p2"
ARTIFACT_DIR = Path.home() / ".gemini" / "antigravity" / "brain" / "YOUR_BRAIN_SESSION_ID"
DOWNLOADS = Path.home() / "Downloads"
FONT_DIR = Path.home() / ".gemini" / "config" / "skills" / "puppet-bhajan-reel" / "resources" / "fonts"

RAW_COVER_9x16 = ARTIFACT_DIR / "kakbhushundi_part2_cover_v2_1796968675336.jpg"
RAW_THUMB_16x9 = ARTIFACT_DIR / "kakbhushundi_part2_thumbnail_1796968664327.jpg"


def render_libass_mask(text: str, W: int, H: int, font_size: int, cx: int, cy: int, bold: int = -1) -> np.ndarray:
    """Render 100% HarfBuzz-shaped Shuddh Devanagari white alpha mask via ffmpeg libass!"""
    work = Path(tempfile.mkdtemp(prefix="ass_mask_"))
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
        arr = np.array(Image.open(out_png).convert("L"), dtype=np.float32) / 255.0
        return arr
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
    """Apply 3D metallic gradient, crisp dark outline, cinema drop shadow, warm outer glow, and optional crimson-gold pill!"""
    W, H = canvas_rgba.size
    mask = render_libass_mask(text, W, H, font_size, cx, cy)
    ys, xs = np.where(mask > 0.15)
    if len(ys) == 0:
        return canvas_rgba
    y0, y1 = int(ys.min()), int(ys.max())
    x0, x1 = int(xs.min()), int(xs.max())

    # Optional beveled crimson-gold badge pill behind text!
    if pill is not None:
        pad_x = pill.get("pad_x", 44)
        pad_y = pill.get("pad_y", 20)
        rad = pill.get("radius", 24)
        box = [x0 - pad_x, y0 - pad_y, x1 + pad_x, y1 + pad_y]
        # Soft drop shadow under pill
        sh_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d_sh = ImageDraw.Draw(sh_layer)
        d_sh.rounded_rectangle([box[0], box[1] + 8, box[2], box[3] + 8], radius=rad, fill=(0, 0, 0, 185))
        sh_layer = sh_layer.filter(ImageFilter.GaussianBlur(14))
        canvas_rgba = Image.alpha_composite(canvas_rgba, sh_layer)

        # Pill gradient fill (rich temple vermilion-crimson -> deep burgundy) + gold rim!
        p_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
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
        p_img = Image.fromarray(grad, "RGBA")
        p_img.putalpha(Image.fromarray((np.array(p_mask) * 0.96).astype(np.uint8)))
        canvas_rgba = Image.alpha_composite(canvas_rgba, p_img)

        # Double gold metallic rim border on pill
        rim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(rim).rounded_rectangle(box, radius=rad, outline=pill.get("border", (255, 214, 96, 245)), width=pill.get("border_w", 4))
        canvas_rgba = Image.alpha_composite(canvas_rgba, rim)

    # 1) Warm glowing aura behind text (increases mobile CTR readability!)
    if glow_strength > 0:
        g_u8 = (mask * 255).astype(np.uint8)
        g_blur = cv2.GaussianBlur(g_u8, (0, 0), sigmaX=20, sigmaY=20).astype(np.float32) / 255.0
        g_rgba = np.zeros((H, W, 4), dtype=np.uint8)
        g_rgba[..., 0] = glow_col[0]
        g_rgba[..., 1] = glow_col[1]
        g_rgba[..., 2] = glow_col[2]
        g_rgba[..., 3] = np.clip(g_blur * 255.0 * glow_strength, 0, 255).astype(np.uint8)
        canvas_rgba = Image.alpha_composite(canvas_rgba, Image.fromarray(g_rgba, "RGBA"))

    # 2) Heavy dark cinema drop shadow
    k_dil = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (stroke_px * 2 + 1, stroke_px * 2 + 1))
    dilated = cv2.dilate((mask * 255).astype(np.uint8), k_dil)
    sh_arr = np.roll(dilated, shift=shadow_offset[1], axis=0)
    sh_arr = np.roll(sh_arr, shift=shadow_offset[0], axis=1)
    sh_blur = cv2.GaussianBlur(sh_arr, (0, 0), sigmaX=shadow_blur, sigmaY=shadow_blur)
    sh_rgba = np.zeros((H, W, 4), dtype=np.uint8)
    sh_rgba[..., 3] = np.clip(sh_blur.astype(np.float32) * 0.92, 0, 255).astype(np.uint8)
    canvas_rgba = Image.alpha_composite(canvas_rgba, Image.fromarray(sh_rgba, "RGBA"))

    # 3) Crisp thick dark outline stroke
    st_rgba = np.zeros((H, W, 4), dtype=np.uint8)
    st_rgba[..., 0] = stroke_col[0]
    st_rgba[..., 1] = stroke_col[1]
    st_rgba[..., 2] = stroke_col[2]
    st_rgba[..., 3] = dilated
    canvas_rgba = Image.alpha_composite(canvas_rgba, Image.fromarray(st_rgba, "RGBA"))

    # 4) Rich 3-stop vertical metallic gradient text fill + subtle top specular bevel highlight!
    fill_rgba = np.zeros((H, W, 4), dtype=np.uint8)
    th = max(1, y1 - y0)
    c0 = np.array(fill_top, dtype=np.float32)
    c1 = np.array(fill_mid, dtype=np.float32)
    c2 = np.array(fill_bot, dtype=np.float32)
    for yy in range(y0, y1 + 1):
        u = (yy - y0) / float(th)
        if u < 0.48:
            col = c0 * (1 - u / 0.48) + c1 * (u / 0.48)
        else:
            v = (u - 0.48) / 0.52
            col = c1 * (1 - v) + c2 * v
        fill_rgba[yy, x0:x1 + 1, :3] = np.clip(col, 0, 255).astype(np.uint8)
    fill_rgba[..., 3] = np.clip(mask * 255.0, 0, 255).astype(np.uint8)
    canvas_rgba = Image.alpha_composite(canvas_rgba, Image.fromarray(fill_rgba, "RGBA"))
    return canvas_rgba


def build_cover_9x16():
    W, H = 1080, 1920
    base = Image.open(RAW_COVER_9x16).convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
    # Subtle dark top & bottom cinema gradient vignette so headline pops with insane mobile contrast!
    arr = np.array(base, dtype=np.float32)
    yy = np.linspace(0, 1, H)[:, None, None]
    top_vig = 1.0 - 0.36 * np.clip((0.28 - yy) / 0.28, 0.0, 1.0) ** 1.6
    bot_vig = 1.0 - 0.32 * np.clip((yy - 0.84) / 0.16, 0.0, 1.0) ** 1.4
    arr = np.clip(arr * top_vig * bot_vig, 0, 255).astype(np.uint8)
    img = Image.fromarray(arr, "RGB").convert("RGBA")

    # 1) Top Fiery Crimson-Gold Episode Pill Badge
    img = composite_styled_text(
        img, "काकभुशुंडी  •  PART 2", font_size=50, cx=540, cy=142,
        fill_top=(255, 252, 232), fill_mid=(255, 230, 140), fill_bot=(245, 185, 55),
        stroke_px=4, stroke_col=(55, 8, 4), glow_strength=0.25, shadow_blur=8,
        pill={"pad_x": 46, "pad_y": 14, "radius": 28, "border_w": 4},
    )

    # 2) Giant High-CTR 2-Line Hindi Hook Headline in Clean Starry Top Sky (zero face overlap!)
    img = composite_styled_text(
        img, "इस कौवे ने राम कथा", font_size=96, cx=540, cy=274,
        fill_top=(255, 255, 255), fill_mid=(255, 248, 232), fill_bot=(232, 218, 195),
        stroke_px=9, stroke_col=(18, 8, 4), glow_col=(255, 195, 70), glow_strength=0.45,
        shadow_offset=(0, 12), shadow_blur=18,
    )
    img = composite_styled_text(
        img, "कैसे सुनी थी?", font_size=122, cx=540, cy=398,
        fill_top=(255, 252, 210), fill_mid=(255, 206, 48), fill_bot=(232, 112, 8),
        stroke_px=10, stroke_col=(24, 8, 2), glow_col=(255, 145, 15), glow_strength=0.72,
        shadow_offset=(0, 12), shadow_blur=20,
    )

    # 3) Bottom Carved Shadow-Theatre Ledge Hook Tag + Channel Brand
    img = composite_styled_text(
        img, "महादेव का श्राप  •  अमर राम भक्ति", font_size=46, cx=540, cy=1758,
        fill_top=(255, 244, 204), fill_mid=(250, 202, 82), fill_bot=(206, 124, 24),
        stroke_px=4, stroke_col=(16, 7, 2), glow_col=(255, 160, 40), glow_strength=0.35,
        shadow_offset=(0, 6), shadow_blur=10,
    )
    img = composite_styled_text(
        img, "@yourhandle", font_size=30, cx=540, cy=1832,
        fill_top=(240, 224, 190), fill_mid=(218, 186, 132), fill_bot=(175, 138, 86),
        stroke_px=3, stroke_col=(12, 6, 2), glow_strength=0.15, shadow_offset=(0, 4), shadow_blur=6,
    )

    out_dl = DOWNLOADS / "kakbhushundi_part2_REEL_COVER_9x16.jpg"
    out_art = ARTIFACT_DIR / "kakbhushundi_part2_reel_cover_9x16_final.jpg"
    final_rgb = img.convert("RGB")
    final_rgb.save(out_dl, quality=96, subsampling=0)
    final_rgb.save(out_art, quality=95, subsampling=0)
    print(f"Saved 9:16 Cover -> {out_dl}")


def build_thumbnail_16x9():
    W, H = 1920, 1080
    base = Image.open(RAW_THUMB_16x9).convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
    # Subtle localized dark radial backing right behind center-top text pocket so letters explode off mobile screens!
    arr = np.array(base, dtype=np.float32)
    Y, X = np.ogrid[:H, :W]
    d_top = np.sqrt(((X - 1075.0) / 420.0) ** 2 + ((Y - 235.0) / 245.0) ** 2)
    pocket = 1.0 - 0.34 * np.clip(1.0 - d_top, 0.0, 1.0) ** 1.5
    arr = np.clip(arr * pocket[..., None], 0, 255).astype(np.uint8)
    img = Image.fromarray(arr, "RGB").convert("RGBA")

    # 1) High-Contrast Crimson-Gold Episode Pill right in top-center gap (`cx=1075`)
    img = composite_styled_text(
        img, "PART 2  •  काकभुशुंडी", font_size=46, cx=1075, cy=78,
        fill_top=(255, 252, 232), fill_mid=(255, 232, 145), fill_bot=(245, 182, 48),
        stroke_px=4, stroke_col=(52, 8, 4), glow_strength=0.25, shadow_blur=8,
        pill={"pad_x": 40, "pad_y": 14, "radius": 24, "border_w": 4},
    )

    # 2) Ultra-Bold 3-Line Stacked YouTube Hero Title (cleanly ABOVE lightning bolt & Shiva's hand!)
    img = composite_styled_text(
        img, "इस कौवे ने", font_size=82, cx=1075, cy=172,
        fill_top=(255, 255, 255), fill_mid=(255, 248, 234), fill_bot=(228, 214, 190),
        stroke_px=10, stroke_col=(16, 6, 2), glow_col=(255, 190, 60), glow_strength=0.45,
        shadow_offset=(0, 10), shadow_blur=18,
    )
    img = composite_styled_text(
        img, "राम कथा", font_size=118, cx=1075, cy=270,
        fill_top=(255, 254, 214), fill_mid=(255, 208, 42), fill_bot=(232, 106, 6),
        stroke_px=12, stroke_col=(22, 6, 2), glow_col=(255, 140, 10), glow_strength=0.80,
        shadow_offset=(0, 12), shadow_blur=22,
    )
    img = composite_styled_text(
        img, "कैसे सुनी?", font_size=90, cx=1075, cy=368,
        fill_top=(255, 255, 255), fill_mid=(255, 242, 195), fill_bot=(245, 196, 82),
        stroke_px=10, stroke_col=(18, 6, 2), glow_col=(255, 165, 30), glow_strength=0.55,
        shadow_offset=(0, 10), shadow_blur=18,
    )

    # 3) Bottom-Center Fiery Hook Tag (clean dark space between Banyan water & Shiva flames!)
    img = composite_styled_text(
        img, "महादेव का श्राप!", font_size=54, cx=1015, cy=902,
        fill_top=(255, 250, 224), fill_mid=(255, 224, 118), fill_bot=(255, 166, 36),
        stroke_px=5, stroke_col=(48, 6, 2), glow_col=(255, 95, 15), glow_strength=0.55,
        shadow_offset=(0, 8), shadow_blur=12,
        pill={"pad_x": 40, "pad_y": 14, "radius": 22, "bg_top": (195, 28, 12), "bg_bot": (98, 10, 6), "border_w": 4},
    )

    out_dl = DOWNLOADS / "kakbhushundi_part2_YOUTUBE_THUMBNAIL_16x9.jpg"
    out_art = ARTIFACT_DIR / "kakbhushundi_part2_youtube_thumbnail_16x9_final.jpg"
    final_rgb = img.convert("RGB")
    final_rgb.save(out_dl, quality=96, subsampling=0)
    final_rgb.save(out_art, quality=95, subsampling=0)
    # Also copy raw text-free versions to Downloads if user ever wants clean versions!
    shutil.copy2(RAW_COVER_9x16, DOWNLOADS / "kakbhushundi_part2_COVER_9x16_CLEAN.jpg")
    shutil.copy2(RAW_THUMB_16x9, DOWNLOADS / "kakbhushundi_part2_THUMBNAIL_16x9_CLEAN.jpg")
    print(f"Saved 16:9 Thumbnail -> {out_dl}")


if __name__ == "__main__":
    build_cover_9x16()
    build_thumbnail_16x9()
