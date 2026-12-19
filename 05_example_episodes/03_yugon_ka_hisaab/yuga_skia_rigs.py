import math
from pathlib import Path
import skia

# ==============================================================================
# YUGON KA HISAAB (STORY #26) — 100% BESPOKE THOLU BOMMALATA PUPPET RIGS
# Pure Procedural skia-python Full-Motion Articulated Puppets & Zero Recycled Sets:
# Sacred Dharma Bull (4 -> 3 -> 2 -> 1 legs!), Chaturyuga 4:3:2:1 Cosmic Wheel,
# Live Draining Golden Cosmic Hourglass, Prabhu Sri Ram, Sri Krishna (Golok),
# Bhagwan Kalki Avatar Riding Rearing White Steed Devadatta & Blazing Comet Sword!
# ==============================================================================

FONT_PATH = str(Path(r"C:\Windows\Fonts\segoeuib.ttf"))
if not Path(FONT_PATH).exists():
    FONT_PATH = str(Path(r"C:\Windows\Fonts\arialbd.ttf"))
_NUM_TF = skia.Typeface.MakeFromFile(FONT_PATH)


def _c(hex_s: str, alpha: int = 255) -> int:
    h = hex_s.lstrip("#")
    return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), max(0, min(255, int(alpha))))


def _shade(c1: str, c2: str, x0: float, y0: float, x1: float, y1: float, alpha: int = 248):
    p = skia.Paint(AntiAlias=True, Style=skia.Paint.kFill_Style)
    p.setShader(skia.GradientShader.MakeLinear(points=[(x0, y0), (x1, y1)], colors=[_c(c1, alpha), _c(c2, alpha)]))
    return p


def _ink(w: float = 2.3, color: str = "#1c0e06", alpha: int = 238):
    return skia.Paint(
        AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w,
        StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join, Color=_c(color, alpha)
    )


def _dots(w: float = 2.5, gap: float = 8.2, color: str = "#f8ecd0", alpha: int = 225):
    p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, Color=_c(color, alpha))
    p.setPathEffect(skia.DashPathEffect.Make([0.5, gap], 0.0))
    return p


def draw_rivet(canvas: skia.Canvas, x: float, y: float, r: float = 4.2):
    canvas.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Color=_c("#2b160a", 230)))
    canvas.drawCircle(x, y, r * 0.62, skia.Paint(AntiAlias=True, Color=_c("#d9a24c", 235)))
    canvas.drawCircle(x - r * 0.18, y - r * 0.18, r * 0.24, skia.Paint(AntiAlias=True, Color=_c("#fff3cf", 220)))


def draw_control_rod(canvas: skia.Canvas, hx: float, hy: float, bottom_y: float = 1920.0, tilt_dx: float = 14.0, w: float = 4.8):
    bx = hx + tilt_dx
    canvas.drawLine(hx + 2, hy + 2, bx + 2, bottom_y, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w + 2.4, Color=_c("#100703", 95)))
    canvas.drawLine(hx, hy, bx, bottom_y, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, Color=_c("#2a160a", 242)))
    canvas.drawLine(hx - 1.0, hy, bx - 1.0, bottom_y, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=1.2, Color=_c("#8a5d34", 150)))
    draw_rivet(canvas, hx, hy, 3.4)


def draw_sun_halo(canvas: skia.Canvas, cx: float, cy: float, r: float = 76.0, rot_deg: float = 0.0, glow_boost: float = 1.0, tint: str = "#f7cf6a"):
    canvas.save()
    canvas.translate(cx, cy)
    p_gl = skia.Paint(AntiAlias=True)
    p_gl.setShader(skia.GradientShader.MakeRadial(
        center=(0, 0), radius=r * 1.95,
        colors=[_c("#fff3c4", int(min(230, 140 * glow_boost))), _c(tint, int(min(155, 65 * glow_boost))), _c(tint, 0)],
        positions=[0.0, 0.54, 1.0],
    ))
    canvas.drawCircle(0, 0, r * 1.95, p_gl)
    canvas.rotate(rot_deg)
    hp = skia.Path()
    for i in range(56):
        ang = (math.pi * i) / 28.0
        rr = r * 1.14 if i % 2 == 0 else r * 0.95
        if i == 0:
            hp.moveTo(math.cos(ang) * rr, math.sin(ang) * rr)
        else:
            hp.lineTo(math.cos(ang) * rr, math.sin(ang) * rr)
    hp.close()
    canvas.drawPath(hp, _shade(tint, "#b86d14", 0, -r, 0, r, 215))
    canvas.drawPath(hp, _ink(1.7, "#5a2b09", 200))
    canvas.drawCircle(0, 0, r * 0.82, skia.Paint(AntiAlias=True, Color=_c("#fae4a8", 165)))
    canvas.drawCircle(0, 0, r * 0.92, _dots(2.5, 8.0, "#fff8e0", 235))
    canvas.restore()


# ==============================================================================
# 1. GLOWING GOLDEN COSMIC NUMBER PLAQUE (ASCII DIGITS — 100% CRISP IN SKIA!)
# ==============================================================================
def draw_number_plaque(
    canvas: skia.Canvas,
    num_str: str,
    cx: float,
    cy: float,
    size: float = 76.0,
    accent: str = "#ffd24a",
    alpha: float = 1.0,
    sub_tag: str = "",
):
    """Draw a backlit Tholu-Bommalata crimson-gold numeric plaque (ASCII digits/labels only!)."""
    if alpha <= 0.02:
        return
    a = int(255 * max(0.0, min(1.0, alpha)))
    font = skia.Font(_NUM_TF, size)
    sf = skia.Font(_NUM_TF, 24.0)
    tw = font.measureText(num_str)
    sw = sf.measureText(sub_tag) if sub_tag else 0.0
    pw = max(320.0, tw + 108.0, sw + 92.0)
    ph = size * 1.48 + (38.0 if sub_tag else 0.0)
    rect = skia.Rect.MakeXYWH(cx - pw * 0.5, cy - ph * 0.5, pw, ph)

    # Outer warm glow
    pg = skia.Paint(AntiAlias=True)
    pg.setShader(skia.GradientShader.MakeRadial(center=(cx, cy), radius=pw * 0.65, colors=[_c(accent, int(110 * alpha)), _c(accent, 0)], positions=[0.0, 1.0]))
    canvas.drawCircle(cx, cy, pw * 0.65, pg)

    # Carved dark temple bronze-crimson plaque + golden double border + perforated dots
    canvas.drawRoundRect(rect, 22, 22, _shade("#4a140c", "#1c0806", cx, cy - ph * 0.5, cx, cy + ph * 0.5, int(238 * alpha)))
    canvas.drawRoundRect(rect, 22, 22, _ink(4.0, accent, a))
    inner = skia.Rect.MakeXYWH(rect.left() + 8, rect.top() + 8, pw - 16, ph - 16)
    canvas.drawRoundRect(inner, 16, 16, _dots(2.4, 9.0, "#fff4d0", int(215 * alpha)))

    # Crisp Metallic Gold Digits + Dark Outline
    ty = cy + size * 0.28 - (14.0 if sub_tag else 0.0)
    tx = cx - tw * 0.5
    canvas.drawString(num_str, tx, ty + 3, font, _ink(7.0, "#140602", a))
    p_fill = _shade("#fffbe0", accent, cx, ty - size * 0.8, cx, ty + 6, a)
    canvas.drawString(num_str, tx, ty, font, p_fill)

    if sub_tag:
        canvas.drawString(sub_tag, cx - sw * 0.5, cy + ph * 0.5 - 20, sf, skia.Paint(AntiAlias=True, Color=_c("#ffeec4", int(235 * alpha))))


# ==============================================================================
# 2. ICONIC COSMIC TIME MACHINES: 4:3:2:1 CHATURYUGA WHEEL & LIVE HOURGLASS!
# ==============================================================================
def draw_chaturyuga_wheel(
    canvas: skia.Canvas,
    cx: float,
    cy: float,
    r: float,
    t: float,
    highlight_idx: int = -1,   # 0=Satyug (4), 1=Treta (3), 2=Dwapar (2), 3=Kaliyug (1), -1=all
    spin_speed: float = 8.0,
):
    """Exact 4:3:2:1 Proportioned Chaturyuga Wheel (144° Satyug | 108° Treta | 72° Dwapar | 36° Kaliyug)!"""
    canvas.save()
    canvas.translate(cx, cy)

    # Radiant outer cosmic aura
    pg = skia.Paint(AntiAlias=True)
    pg.setShader(skia.GradientShader.MakeRadial(center=(0, 0), radius=r * 1.42, colors=[_c("#ffe89c", 135), _c("#d47a18", 45), _c("#142266", 0)], positions=[0.0, 0.58, 1.0]))
    canvas.drawCircle(0, 0, r * 1.42, pg)

    canvas.rotate(t * spin_speed)
    # 4 exact Vedically proportioned arcs summing to 360° (4:3:2:1 = 144°, 108°, 72°, 36°)
    sectors = [
        (144.0, "#ffe478", "#c98214"),  # 0: Satyug  (4 parts = 17,28,000)
        (108.0, "#f59d38", "#a84410"),  # 1: Treta   (3 parts = 12,96,000)
        (72.0,  "#5aa0d4", "#1f4885"),  # 2: Dwapar  (2 parts = 8,64,000)
        (36.0,  "#c92418", "#4d0b18"),  # 3: Kaliyug (1 part  = 4,32,000)
    ]
    start_a = -90.0
    rect = skia.Rect.MakeXYWH(-r, -r, r * 2, r * 2)
    for idx, (sweep, c_hi, c_lo) in enumerate(sectors):
        is_hi = (highlight_idx == -1 or highlight_idx == idx)
        al = 242 if is_hi else 115
        path = skia.Path()
        path.moveTo(0, 0)
        path.arcTo(rect, start_a, sweep, False)
        path.close()
        canvas.drawPath(path, _shade(c_hi, c_lo, -r, -r, r, r, al))
        canvas.drawPath(path, _ink(3.2, "#1c0c04", 240))
        if highlight_idx == idx:
            canvas.drawArc(skia.Rect.MakeXYWH(-r * 1.06, -r * 1.06, r * 2.12, r * 2.12), start_a, sweep, False, _ink(7.0, "#fff8d4", 235))
        start_a += sweep

    # Ornate outer serrated golden rim + inner perforated mandala rings
    canvas.drawCircle(0, 0, r, _ink(4.2, "#f7c848"))
    canvas.drawCircle(0, 0, r * 0.90, _dots(3.0, 9.5, "#fff8e0", 230))
    canvas.drawCircle(0, 0, r * 0.34, _shade("#2b150a", "#100704", -r * 0.34, -r * 0.34, r * 0.34, r * 0.34))
    canvas.drawCircle(0, 0, r * 0.34, _ink(3.0, "#f5be3d"))
    canvas.drawCircle(0, 0, r * 0.24, _dots(2.4, 7.0, "#ffe49c"))
    draw_rivet(canvas, 0, 0, 8.5)
    canvas.restore()


def draw_cosmic_hourglass(
    canvas: skia.Canvas,
    cx: float,
    cy: float,
    h: float,
    t: float,
    elapsed_frac: float = 0.012,   # 5,127 / 4,32,000 = 1.187% elapsed (visualized with dramatic golden drip!)
):
    """Ornate Backlit Golden Vedic Sand Hourglass (Kaal-Ghati) with Live Draining Golden Stardust!"""
    w = h * 0.56
    half_h = h * 0.46
    canvas.save()
    canvas.translate(cx, cy)

    # Radiant warm golden backlight glow
    pg = skia.Paint(AntiAlias=True)
    pg.setShader(skia.GradientShader.MakeRadial(center=(0, 0), radius=h * 0.72, colors=[_c("#ffeaa0", 145), _c("#d97a18", 40), _c("#140804", 0)], positions=[0.0, 0.55, 1.0]))
    canvas.drawCircle(0, 0, h * 0.72, pg)

    # Glass bulb silhouette (upper & lower cones meeting at narrow waist!)
    glass = skia.Path()
    glass.moveTo(-w * 0.42, -half_h + 18)
    glass.cubicTo(-w * 0.44, -half_h * 0.28, -14, -18, -8, 0)
    glass.cubicTo(-14, 18, -w * 0.44, half_h * 0.28, -w * 0.42, half_h - 18)
    glass.lineTo(w * 0.42, half_h - 18)
    glass.cubicTo(w * 0.44, half_h * 0.28, 14, 18, 8, 0)
    glass.cubicTo(14, -18, w * 0.44, -half_h * 0.28, w * 0.42, -half_h + 18)
    glass.close()
    canvas.drawPath(glass, _shade("#283c78", "#0c1436", -w * 0.4, -half_h, w * 0.4, half_h, 175))

    # UPPER SAND MASS (massive remaining 4,26,873 years = ~92% full glowing golden sand!)
    rem_h = (half_h - 32) * max(0.18, 1.0 - elapsed_frac * 0.82)
    sand_top = skia.Path()
    top_w = w * 0.38 * (rem_h / max(1.0, half_h - 32)) ** 0.55
    sand_top.moveTo(-top_w, -rem_h); sand_top.quadTo(0, -rem_h + 12, top_w, -rem_h)
    sand_top.cubicTo(top_w * 0.85, -rem_h * 0.35, 10, -14, 5, -2)
    sand_top.lineTo(-5, -2); sand_top.cubicTo(-10, -14, -top_w * 0.85, -rem_h * 0.35, -top_w, -rem_h); sand_top.close()
    canvas.drawPath(sand_top, _shade("#fff3a8", "#d98212", 0, -rem_h, 0, 0, 240))

    # LIVE FALLING STREAM OF GOLDEN TIME SAND GRAINS!
    canvas.drawLine(0, 0, 0, half_h - 28, _ink(4.2, "#fff5b8", 230))
    for gi in range(9):
        gu = (t * 1.9 + gi * 0.111) % 1.0
        gy = gu * (half_h - 36)
        gx = 2.5 * math.sin(t * 9.0 + gi)
        canvas.drawCircle(gx, gy, 3.6, skia.Paint(AntiAlias=True, Color=_c("#fffbe0", 245)))

    # LOWER SAND DUNE (tiny 5,127 years elapsed so far!)
    pile_h = max(24.0, (half_h - 34) * max(0.12, elapsed_frac))
    pile_w = w * 0.38 * min(1.0, 0.45 + elapsed_frac * 0.55)
    sand_bot = skia.Path()
    sand_bot.moveTo(-pile_w, half_h - 18)
    sand_bot.quadTo(0, half_h - 18 - pile_h * 1.4, pile_w, half_h - 18)
    sand_bot.close()
    canvas.drawPath(sand_bot, _shade("#ffe480", "#c46b0e", 0, half_h - 18 - pile_h, 0, half_h - 18, 245))

    # Crisp glass outline + specular highlight
    canvas.drawPath(glass, _ink(3.4, "#ffe296", 230))

    # Ornate Carved Golden Side Pillars + Top & Bottom Lotus Caps!
    for sx in (-w * 0.48, w * 0.48):
        canvas.drawLine(sx, -half_h, sx, half_h, _ink(10.0, "#241106"))
        canvas.drawLine(sx, -half_h, sx, half_h, _ink(5.6, "#f5be3d"))
        canvas.drawLine(sx, -half_h + 16, sx, half_h - 16, _dots(2.2, 10.0, "#fff8dc"))
    for cap_y in (-half_h - 10, half_h - 14):
        canvas.drawRoundRect(skia.Rect.MakeXYWH(-w * 0.56, cap_y, w * 1.12, 24), 8, 8, _shade("#ffe278", "#944e0c", -w * 0.56, cap_y, w * 0.56, cap_y + 24))
        canvas.drawRoundRect(skia.Rect.MakeXYWH(-w * 0.56, cap_y, w * 1.12, 24), 8, 8, _ink(2.6))
        canvas.drawLine(-w * 0.48, cap_y + 12, w * 0.48, cap_y + 12, _dots(2.4, 8.5, "#fff8e0"))
    canvas.restore()


# ==============================================================================
# 3. ICONIC SACRED DHARMA BULL PUPPET (4 -> 3 -> 2 -> 1 LEGS!)
# ==============================================================================
def draw_dharma_bull(
    canvas: skia.Canvas,
    x: float,
    y: float,
    t: float,
    legs_standing: int = 4,    # 4=Satyug, 3=Treta, 2=Dwapar, 1=Kaliyug!
    facing: int = 1,
    scale: float = 1.0,
    draw_rods: bool = True,
    rod_bottom_y: float = 1920.0,
):
    """Articulated Backlit Pearl-White Sacred Dharma Vrishabha standing on 4, 3, 2, or 1 trembling leg!"""
    wobble = (4.5 * math.sin(t * 7.5)) if legs_standing == 1 else (1.5 * math.sin(t * 2.2))
    canvas.save()
    canvas.translate(x, y - 145 * scale)
    canvas.scale(facing * scale, scale)
    canvas.rotate(wobble)

    # 4 Articulated Legs — missing legs fade into glowing ghost dashed outlines so viewer sees the loss of Dharma!
    leg_defs = [
        (-74, 24, 0, True),   # hind back
        (-52, 26, 1, False),  # hind front
        (52,  24, 2, True),   # fore back
        (74,  26, 3, False),  # fore front (the LAST surviving leg in Kaliyug!)
    ]
    # Keep last `legs_standing` legs solid (index 3 stays solid even when legs_standing==1!)
    solid_start = 4 - max(1, min(4, legs_standing))
    for lx, ly, idx, is_back in leg_defs:
        is_solid = (idx >= solid_start)
        canvas.save(); canvas.translate(lx, ly)
        if is_solid:
            c_hi = "#dfd5c0" if is_back else "#fff9ec"
            c_lo = "#a8987c" if is_back else "#d4c4a6"
            p = skia.Path(); p.moveTo(-12, 0); p.lineTo(12, 0); p.lineTo(8, 118); p.lineTo(-10, 118); p.close()
            canvas.drawPath(p, _shade(c_hi, c_lo, -12, 0, 12, 118))
            canvas.drawPath(p, _ink(2.2))
            draw_rivet(canvas, 0, 56, 3.8)
            # Hoof
            canvas.drawRect(skia.Rect.MakeXYWH(-11, 108, 22, 12), skia.Paint(AntiAlias=True, Color=_c("#2b160a")))
        else:
            # Faint broken golden-ghost outline showing vanished Dharma pillar!
            canvas.drawLine(0, 0, 0, 108, _dots(3.0, 10.0, "#ff884d", 110))
        canvas.restore()

    # Swishing Tail
    tw = 10 * math.sin(t * 3.6)
    tl = skia.Path(); tl.moveTo(-98, -14); tl.quadTo(-132, 24 + tw, -124, 78 + tw)
    canvas.drawPath(tl, _ink(5.0, "#ebe2cf")); canvas.drawPath(tl, _ink(2.0, "#241106"))

    # Sculpted Pearl-White Sacred Bull Body + Hump
    body = skia.Path()
    body.moveTo(-102, 8); body.cubicTo(-108, -36, -54, -52, 10, -48)
    body.cubicTo(36, -78, 66, -74, 88, -34)   # sacred Nandi/Dharma hump!
    body.cubicTo(106, -12, 98, 28, 64, 34)
    body.cubicTo(12, 42, -62, 40, -102, 8); body.close()
    canvas.drawPath(body, _shade("#fffbf0", "#cbbca0", -102, -78, 106, 42))
    canvas.drawPath(body, _ink(2.6))

    # Ornate Crimson-Gold Embroidered Jhool Saddlecloth with white dots!
    sad = skia.Path(); sad.moveTo(-64, -46); sad.lineTo(42, -46); sad.lineTo(34, 18); sad.lineTo(-56, 18); sad.close()
    canvas.drawPath(sad, _shade("#c92214", "#6e0a06", -64, -46, 42, 18))
    canvas.drawPath(sad, _ink(2.2))
    canvas.drawLine(-48, 10, 26, 10, _dots(2.6, 7.0, "#ffe48a"))
    canvas.drawLine(-46, -34, 28, -34, _dots(2.2, 7.5, "#fff8e0"))

    # Wise Profile Bull Head, Golden Horns & Sacred Tilak!
    canvas.save(); canvas.translate(92, -32); canvas.rotate(4 * math.sin(t * 2.4))
    draw_rivet(canvas, 0, 0, 4.5)
    hd = skia.Path()
    hd.moveTo(-14, -22); hd.quadTo(26, -30, 56, -4); hd.quadTo(62, 14, 42, 22); hd.quadTo(8, 24, -14, 10); hd.close()
    canvas.drawPath(hd, _shade("#fffbf0", "#cbbca0", -14, -30, 62, 24))
    canvas.drawPath(hd, _ink(2.4))
    # Golden Curved Horn!
    hn = skia.Path(); hn.moveTo(4, -22); hn.cubicTo(10, -56, 36, -68, 44, -52); hn.cubicTo(32, -52, 22, -40, 18, -18); hn.close()
    canvas.drawPath(hn, _shade("#ffe478", "#9e5c10", 4, -68, 44, -18)); canvas.drawPath(hn, _ink(2.0))
    # Kohl Almond Eye + Golden Neck Bell
    canvas.drawOval(skia.Rect.MakeXYWH(18, -12, 14, 9), skia.Paint(AntiAlias=True, Color=_c("#160a05")))
    canvas.drawCircle(26, -8, 2.0, skia.Paint(AntiAlias=True, Color=_c("#ffffff")))
    canvas.drawCircle(4, 26, 8.5, _shade("#ffd648", "#9c560c", -4, 18, 12, 34)); canvas.drawCircle(4, 26, 8.5, _ink(1.8))
    canvas.restore()

    canvas.restore()
    if draw_rods:
        draw_control_rod(canvas, x + facing * 94 * scale, y - 155 * scale, bottom_y=rod_bottom_y, tilt_dx=14 * facing, w=4.4)
        draw_control_rod(canvas, x - facing * 52 * scale, y - 130 * scale, bottom_y=rod_bottom_y, tilt_dx=-14 * facing, w=4.4)


# ==============================================================================
# 4. HERO CLIMAX PUPPET: BHAGWAN KALKI AVATAR RIDING WHITE STEED DEVADATTA!
# ==============================================================================
def draw_kalki_on_devadatta(
    canvas: skia.Canvas,
    x: float,
    y: float,
    t: float,
    facing: int = 1,
    scale: float = 1.0,
    sword_swing: float = 0.0,
    draw_rods: bool = True,
    rod_bottom_y: float = 1920.0,
):
    """Articulated Backlit Leather Shadow-Puppet of Bhagwan Kalki on Prancing White Stallion Devadatta!"""
    gallop = math.sin(t * 5.2)
    rear_tilt = -12.0 + 7.0 * gallop
    bob = 12.0 * abs(math.cos(t * 5.2))

    # Massive Cosmic Halo behind Bhagwan Kalki!
    draw_sun_halo(canvas, x + facing * 22 * scale, y - 345 * scale - bob * scale, r=105 * scale, rot_deg=t * 20.0, glow_boost=1.55, tint="#ffe478")

    canvas.save()
    canvas.translate(x, y - (195 + bob) * scale)
    canvas.scale(facing * scale, scale)
    canvas.rotate(rear_tilt)

    # 1) Prancing Pearl-White Stallion DEVADATTA Articulated Legs!
    for lx, ly, ang1, ang2, dim in [
        (-86, 22, 16 - 14 * gallop, 28, True),
        (-66, 26, -8 + 14 * gallop, 18, False),
        (68,  10, -48 - 22 * gallop, 64, True),
        (86,  14, -64 + 18 * gallop, 52, False),
    ]:
        canvas.save(); canvas.translate(lx, ly); canvas.rotate(ang1)
        c1 = "#dcd4c4" if dim else "#ffffff"
        c2 = "#9e9482" if dim else "#cbc0aa"
        p1 = skia.Path(); p1.moveTo(-12, 0); p1.lineTo(12, 0); p1.lineTo(9, 76); p1.lineTo(-9, 76); p1.close()
        canvas.drawPath(p1, _shade(c1, c2, -12, 0, 12, 76)); canvas.drawPath(p1, _ink(2.1))
        canvas.translate(0, 76); draw_rivet(canvas, 0, 0, 3.8); canvas.rotate(ang2)
        p2 = skia.Path(); p2.moveTo(-8, 0); p2.lineTo(8, 0); p2.lineTo(7, 74); p2.lineTo(-7, 74); p2.close()
        canvas.drawPath(p2, _shade(c1, c2, -8, 0, 8, 74)); canvas.drawPath(p2, _ink(2.0))
        canvas.drawRect(skia.Rect.MakeXYWH(-9, 66, 18, 11), skia.Paint(AntiAlias=True, Color=_c("#241106")))
        canvas.restore()

    # Flowing White Stallion Tail
    tw = 14 * math.sin(t * 6.0)
    tail = skia.Path(); tail.moveTo(-104, -10); tail.cubicTo(-162, -26 + tw, -188, 38 + tw, -152, 86 + tw); tail.cubicTo(-136, 46, -122, 16, -96, 14); tail.close()
    canvas.drawPath(tail, _shade("#ffffff", "#c8bca8", -188, -26, -96, 86)); canvas.drawPath(tail, _ink(2.2))
    canvas.drawLine(-112, 6, -158, 56 + tw * 0.6, _dots(2.2, 8.0, "#ffd86e"))

    # Sculpted White Horse Body & Arched Neck
    horse = skia.Path()
    horse.moveTo(-106, 6); horse.cubicTo(-104, -38, -32, -46, 52, -38)
    horse.cubicTo(78, -68, 92, -118, 122, -138); horse.lineTo(156, -112); horse.lineTo(146, -94); horse.lineTo(114, -98)
    horse.cubicTo(118, -42, 114, 18, 78, 32); horse.cubicTo(16, 44, -68, 42, -106, 6); horse.close()
    canvas.drawPath(horse, _shade("#ffffff", "#cfc4b0", -106, -138, 156, 44))
    canvas.drawPath(horse, _ink(2.6))
    # Horse Mane, Eye & Crimson-Gold Royal Saddlecloth!
    canvas.drawLine(72, -52, 112, -128, _dots(4.2, 7.5, "#ffe488"))
    canvas.drawCircle(126, -118, 3.8, skia.Paint(AntiAlias=True, Color=_c("#140905")))
    sad = skia.Path(); sad.moveTo(-58, -42); sad.lineTo(42, -42); sad.lineTo(36, 22); sad.lineTo(-52, 22); sad.close()
    canvas.drawPath(sad, _shade("#c92014", "#6e0804", -58, -42, 42, 22)); canvas.drawPath(sad, _ink(2.2))
    canvas.drawLine(-46, 14, 30, 14, _dots(2.6, 7.0, "#ffe488"))

    # 2) HEROIC SAPPHIRE-BLUE BHAGWAN KALKI AVATAR RIDING ATOP DEVADATTA!
    canvas.save(); canvas.translate(-6, -38); canvas.rotate(-rear_tilt * 0.55)
    # Torso & Royal Golden Armor + Saffron Shawl
    tr = skia.Path(); tr.moveTo(-22, 0); tr.lineTo(-28, -96); tr.lineTo(28, -96); tr.lineTo(22, 0); tr.close()
    canvas.drawPath(tr, _shade("#4d94cc", "#1f4d82", -28, -96, 28, 0)); canvas.drawPath(tr, _ink(2.3))
    canvas.drawArc(skia.Rect.MakeXYWH(-20, -96, 46, 36), 12, 152, False, _ink(4.0, "#ffd24a"))
    # Flowing Crimson-Gold Cape trailing heroically behind!
    cp = skia.Path(); cp.moveTo(-24, -92); cp.cubicTo(-95, -72 + tw * 0.5, -142, -16 + tw, -158, 36 + tw); cp.lineTo(-96, 24); cp.lineTo(-18, -32); cp.close()
    canvas.drawPath(cp, _shade("#e03814", "#7a1008", -158, -92, -18, 36)); canvas.drawPath(cp, _ink(2.2))
    canvas.drawLine(-40, -64, -138, 22 + tw * 0.7, _dots(2.4, 8.5, "#ffe48a"))

    # Profile Head + Tall Jeweled Golden Kirita Mukut + Vaishnava Tilak + Golden Kundala!
    canvas.save(); canvas.translate(2, -112)
    bk_h = skia.Path(); bk_h.moveTo(-8, -36); bk_h.cubicTo(-36, -32, -36, 0, -24, 14); bk_h.lineTo(-10, 4); bk_h.close()
    canvas.drawPath(bk_h, skia.Paint(AntiAlias=True, Color=_c("#140b08"))); canvas.drawPath(bk_h, _ink(1.8))
    fc = skia.Path(); fc.moveTo(-14, -38); fc.quadTo(14, -38, 22, -18); fc.lineTo(31, -4); fc.lineTo(22, 0); fc.quadTo(24, 14, 12, 16); fc.quadTo(-6, 18, -16, 4); fc.close()
    canvas.drawPath(fc, _shade("#5ca4db", "#235285", -16, -38, 31, 18)); canvas.drawPath(fc, _ink(2.1))
    canvas.drawLine(17, 4, 22, 4, _ink(1.8, "#7a1d14", 200))
    canvas.drawOval(skia.Rect.MakeXYWH(8, -18, 12, 8), skia.Paint(AntiAlias=True, Color=_c("#fff9ee")))
    canvas.drawCircle(15, -14, 2.8, skia.Paint(AntiAlias=True, Color=_c("#140905")))
    canvas.drawLine(18, -30, 21, -20, _ink(2.4, "#fff8e4"))
    canvas.drawCircle(20, -24, 1.8, skia.Paint(AntiAlias=True, Color=_c("#d92616")))
    canvas.drawCircle(-8, 4, 5.0, _ink(2.4, "#f5be3d"))
    # Tall Golden Kirita Crown
    cr = skia.Path(); cr.moveTo(-18, -34); cr.lineTo(20, -34); cr.lineTo(13, -76); cr.lineTo(0, -104); cr.lineTo(-13, -76); cr.close()
    canvas.drawPath(cr, _shade("#ffe478", "#9c560c", -18, -104, 20, -34)); canvas.drawPath(cr, _ink(2.2))
    canvas.drawLine(-14, -40, 14, -40, _dots(2.2, 5.5))
    canvas.restore()

    # Raised Articulated Sword Arm holding BLAZING FIERY COMET-SWORD (Heroic 45-deg Skyward Slash!)
    canvas.save(); canvas.translate(8, -86); draw_rivet(canvas, 0, 0, 4.6)
    canvas.rotate(-152 + sword_swing)
    canvas.drawRoundRect(skia.Rect.MakeXYWH(-10, 0, 20, 62), 8, 8, _shade("#5ca4db", "#235285", -10, 0, 10, 62))
    canvas.drawRoundRect(skia.Rect.MakeXYWH(-10, 0, 20, 62), 8, 8, _ink(2.0))
    canvas.translate(0, 62); draw_rivet(canvas, 0, 0, 4.0); canvas.rotate(-14)
    canvas.drawRoundRect(skia.Rect.MakeXYWH(-8, 0, 16, 56), 7, 7, _shade("#5ca4db", "#235285", -8, 0, 8, 56))
    canvas.drawRoundRect(skia.Rect.MakeXYWH(-8, 0, 16, 56), 7, 7, _ink(2.0))
    canvas.translate(0, 56)
    canvas.rotate(24)
    pg_s = skia.Paint(AntiAlias=True)
    pg_s.setShader(skia.GradientShader.MakeRadial(center=(0, 110), radius=135, colors=[_c("#fff8c4", 190), _c("#ff7b14", 85), _c("#ff3300", 0)], positions=[0.0, 0.5, 1.0]))
    canvas.drawCircle(0, 110, 135, pg_s)
    swd = skia.Path(); swd.moveTo(-10, 0); swd.lineTo(10, 0); swd.lineTo(14, 175); swd.lineTo(0, 232); swd.lineTo(-14, 175); swd.close()
    canvas.drawPath(swd, _shade("#fffbe0", "#ff8c1a", -14, 0, 14, 232))
    canvas.drawPath(swd, _ink(2.4, "#5c1a06"))
    canvas.drawLine(0, 14, 0, 204, _dots(2.6, 8.5, "#ffffff"))
    # Golden Crossguard
    canvas.drawRoundRect(skia.Rect.MakeXYWH(-28, -8, 56, 14), 4, 4, _shade("#ffe478", "#9c560c", -28, -8, 28, 6))
    canvas.drawRoundRect(skia.Rect.MakeXYWH(-28, -8, 56, 14), 4, 4, _ink(2.0))
    canvas.restore()

    canvas.restore()  # end Kalki rider
    canvas.restore()  # end stallion group

    if draw_rods:
        draw_control_rod(canvas, x + facing * 112 * scale, y - 165 * scale, bottom_y=rod_bottom_y, tilt_dx=16 * facing, w=4.6)
        draw_control_rod(canvas, x - facing * 64 * scale, y - 145 * scale, bottom_y=rod_bottom_y, tilt_dx=-16 * facing, w=4.6)


# ==============================================================================
# 5. FULL-MOTION ARTICULATED DEITY & VEDIC ASTRONOMER PUPPETS (RAMA / KRISHNA / RISHI)
# ==============================================================================
PALETTES = {
    "rama": {
        "skin_hi": "#5aa0c8", "skin_lo": "#2c638c",
        "dhoti_hi": "#c9581a", "dhoti_lo": "#702808",
        "sash_hi": "#f2b82e", "sash_lo": "#94560a",
        "hair": "rama_jata", "beard": False, "halo": True, "halo_tint": "#ffd25a",
        "crown": False, "peacock": False,
    },
    "krishna": {
        "skin_hi": "#4888c4", "skin_lo": "#1e4b82",
        "dhoti_hi": "#ffd238", "dhoti_lo": "#b8740c",
        "sash_hi": "#d92616", "sash_lo": "#780c06",
        "hair": "royal", "beard": False, "halo": True, "halo_tint": "#ffe078",
        "crown": True, "peacock": True,
    },
    "rishi": {
        "skin_hi": "#d49c6a", "skin_lo": "#8f5c34",
        "dhoti_hi": "#ede2ca", "dhoti_lo": "#a89672",
        "sash_hi": "#e07b28", "sash_lo": "#82380c",
        "hair": "rishi_jata", "beard": True, "halo": True, "halo_tint": "#ffe085",
        "crown": False, "peacock": False,
    },
}


def _draw_limb(canvas, length, w0, w1, c1, c2, bracelet=False):
    p = skia.Path()
    p.moveTo(-w0 * 0.5, 0)
    p.cubicTo(-w0 * 0.54, length * 0.36, -w1 * 0.56, length * 0.72, -w1 * 0.5, length)
    p.arcTo(skia.Rect.MakeXYWH(-w1 * 0.5, length - w1 * 0.4, w1, w1 * 0.8), 180, -180, False)
    p.cubicTo(w1 * 0.56, length * 0.72, w0 * 0.54, length * 0.36, w0 * 0.5, 0)
    p.arcTo(skia.Rect.MakeXYWH(-w0 * 0.5, -w0 * 0.4, w0, w0 * 0.8), 0, -180, False)
    p.close()
    canvas.drawPath(p, _shade(c1, c2, -w0, 0, w0, length))
    canvas.drawPath(p, _ink(2.1))
    canvas.drawLine(0, w0 * 0.3, 0, length - w1 * 0.4, _dots(2.1, 7.5, "#f7ebd0", 200))
    if bracelet:
        canvas.drawRoundRect(skia.Rect.MakeXYWH(-w1 * 0.62, length - 14, w1 * 1.24, 10), 3, 3, _shade("#f5c242", "#9e5c10", -w1, length - 14, w1, length))
        canvas.drawRoundRect(skia.Rect.MakeXYWH(-w1 * 0.62, length - 14, w1 * 1.24, 10), 3, 3, _ink(1.5))


def _draw_hand(canvas, c1, c2):
    p = skia.Path()
    p.moveTo(-6, -2); p.quadTo(9, 2, 14, 18); p.quadTo(15, 25, 7, 24); p.quadTo(2, 26, -4, 21); p.quadTo(-10, 14, -6, -2); p.close()
    canvas.drawPath(p, _shade(c1, c2, -10, -2, 16, 28))
    canvas.drawPath(p, _ink(1.9))


def draw_deity_puppet(
    canvas: skia.Canvas,
    role: str,
    x: float,
    y: float,
    t: float,
    facing: int = 1,
    scale: float = 1.0,
    torso_tilt: float = 0.0,
    head_tilt: float = 0.0,
    sh_back: float = 18.0,
    el_back: float = 24.0,
    sh_front: float = 34.0,
    el_front: float = 24.0,
    prop: str = "none",          # none | bow | flute | scroll
    seated: bool = False,
    draw_rods: bool = True,
    rod_bottom_y: float = 1920.0,
    halo_boost: float = 1.2,
):
    pal = PALETTES[role]
    breath = 3.0 * math.sin(t * 2.3 + x * 0.01)
    pelvis_off = -58.0 if seated else -176.0
    pelvis_y = y + (pelvis_off + breath) * scale
    pelvis_x = x

    def to_w(lx, ly):
        return (pelvis_x + lx * facing * scale, pelvis_y + ly * scale)

    rad_t = math.radians(torso_tilt)
    sh_lx, sh_ly = math.sin(rad_t) * 116.0, -math.cos(rad_t) * 116.0

    def arm_end(sh_d, el_d):
        a1 = math.radians(torso_tilt - sh_d)
        ex, ey = sh_lx + math.sin(-a1) * 74.0, sh_ly + math.cos(-a1) * 74.0
        a2 = math.radians(torso_tilt - sh_d - el_d)
        return (ex + math.sin(-a2) * 66.0, ey + math.cos(-a2) * 66.0)

    w_hb = to_w(*arm_end(sh_back, el_back))
    w_hf = to_w(*arm_end(sh_front, el_front))
    w_head = to_w(math.sin(rad_t) * 142.0, -math.cos(rad_t) * 142.0)

    if pal["halo"]:
        draw_sun_halo(canvas, w_head[0], w_head[1] - 26 * scale, r=78 * scale, rot_deg=t * 14.0, glow_boost=halo_boost, tint=pal["halo_tint"])

    canvas.save()
    canvas.translate(pelvis_x, pelvis_y)
    canvas.scale(facing * scale, scale)

    if seated:
        pad = skia.Path(); pad.moveTo(-64, 52); pad.cubicTo(-78, 12, -32, -8, 0, -6); pad.cubicTo(36, -8, 82, 12, 68, 52); pad.quadTo(0, 68, -64, 52); pad.close()
        canvas.drawPath(pad, _shade(pal["dhoti_hi"], pal["dhoti_lo"], -70, -8, 70, 66)); canvas.drawPath(pad, _ink(2.4))
        canvas.drawLine(-54, 44, 56, 44, _dots(2.6, 7.5))
    else:
        for h_d, k_d, dim in [(-6, 8, True), (8, 10, False)]:
            canvas.save(); canvas.translate(-6 if dim else 6, 8); canvas.rotate(-h_d)
            c1 = pal["skin_lo"] if dim else pal["skin_hi"]
            _draw_limb(canvas, 82, 32, 23, c1, pal["skin_lo"])
            canvas.translate(0, 82); draw_rivet(canvas, 0, 0, 4.2); canvas.rotate(k_d)
            _draw_limb(canvas, 80, 23, 15, c1, pal["skin_lo"])
            canvas.translate(0, 80)
            ft = skia.Path(); ft.moveTo(-8, 0); ft.lineTo(8, 0); ft.quadTo(26, 9, 32, 17); ft.lineTo(-10, 17); ft.close()
            canvas.drawPath(ft, _shade(c1, pal["skin_lo"], -10, 0, 32, 17)); canvas.drawPath(ft, _ink(2.0))
            canvas.restore()
        dh = skia.Path(); dh.moveTo(-26, -12); dh.lineTo(26, -12); dh.quadTo(38, 52, 34, 116); dh.lineTo(-32, 116); dh.quadTo(-38, 52, -26, -12); dh.close()
        canvas.drawPath(dh, _shade(pal["dhoti_hi"], pal["dhoti_lo"], -36, -12, 36, 116)); canvas.drawPath(dh, _ink(2.4))
        canvas.drawLine(-28, 108, 28, 108, _dots(2.6, 7.2))

    # Back Arm
    canvas.save(); canvas.rotate(torso_tilt)
    canvas.save(); canvas.translate(-8, -112); canvas.rotate(-sh_back)
    _draw_limb(canvas, 74, 24, 19, pal["skin_lo"], pal["skin_lo"])
    canvas.translate(0, 74); draw_rivet(canvas, 0, 0, 4.0); canvas.rotate(-el_back)
    _draw_limb(canvas, 66, 19, 14, pal["skin_lo"], pal["skin_lo"], bracelet=True)
    canvas.translate(0, 66); _draw_hand(canvas, pal["skin_lo"], pal["skin_lo"])
    canvas.restore()

    # Torso + Golden Garland + Shawl
    torso = skia.Path(); torso.moveTo(-24, -10); torso.cubicTo(-34, -54, -38, -96, -28, -122); torso.lineTo(28, -122); torso.cubicTo(38, -94, 35, -52, 24, -10); torso.close()
    canvas.drawPath(torso, _shade(pal["skin_hi"], pal["skin_lo"], -36, -122, 36, -10)); canvas.drawPath(torso, _ink(2.3))
    canvas.drawArc(skia.Rect.MakeXYWH(-22, -126, 52, 36), 12, 152, False, _ink(4.0, "#f2c144"))
    canvas.drawArc(skia.Rect.MakeXYWH(-22, -126, 52, 36), 12, 152, False, _dots(2.4, 5.8))
    shl = skia.Path(); shl.moveTo(-26, -120); shl.quadTo(-44, -60, -34, 12); shl.lineTo(-18, 8); shl.quadTo(-24, -52, -14, -116); shl.close()
    canvas.drawPath(shl, _shade(pal["sash_hi"], pal["sash_lo"], -44, -120, -14, 12)); canvas.drawPath(shl, _ink(1.8))

    # Neck & Strict Side-Profile Head
    canvas.drawRoundRect(skia.Rect.MakeXYWH(-11, -142, 22, 24), 5, 5, _shade(pal["skin_hi"], pal["skin_lo"], -11, -142, 11, -118))
    canvas.drawRoundRect(skia.Rect.MakeXYWH(-11, -142, 22, 24), 5, 5, _ink(1.9))
    canvas.save(); canvas.translate(2, -142); canvas.rotate(head_tilt)
    bk = skia.Path(); bk.moveTo(-10, -46); bk.cubicTo(-44, -40, -44, -2, -32, 18); bk.quadTo(-18, 20, -14, 4); bk.close()
    canvas.drawPath(bk, skia.Paint(AntiAlias=True, Color=_c("#3d2414" if pal["hair"] == "rishi_jata" else "#1a100c"))); canvas.drawPath(bk, _ink(1.9))
    face = skia.Path(); face.moveTo(-16, -46); face.quadTo(16, -46, 23, -28); face.lineTo(34, -8); face.lineTo(25, -4); face.quadTo(30, 3, 25, 8); face.quadTo(26, 17, 15, 20); face.quadTo(-6, 22, -18, 6); face.close()
    canvas.drawPath(face, _shade(pal["skin_hi"], pal["skin_lo"], -18, -46, 36, 22)); canvas.drawPath(face, _ink(2.2))
    if pal["beard"]:
        bd = skia.Path(); bd.moveTo(22, 8); bd.cubicTo(30, 42, 14, 84, -2, 92); bd.cubicTo(-16, 76, -18, 38, -12, 12); bd.close()
        canvas.drawPath(bd, _shade("#f4efe4", "#bdb29d", -16, 8, 28, 92)); canvas.drawPath(bd, _ink(2.0))
        canvas.drawLine(6, 22, 2, 78, _dots(2.0, 7.2, "#ffffff", 215))
    eye = skia.Path(); eye.moveTo(5, -18); eye.quadTo(15, -25, 24, -18); eye.quadTo(15, -12, 5, -18); eye.close()
    canvas.drawPath(eye, skia.Paint(AntiAlias=True, Color=_c("#fff9ee")))
    canvas.drawCircle(17, -18, 3.4, skia.Paint(AntiAlias=True, Color=_c("#140905")))
    canvas.drawPath(eye, _ink(1.9))
    canvas.drawLine(21, -33, 24, -22, _ink(2.5, "#fff8e4"))
    canvas.drawCircle(23, -26, 2.0, skia.Paint(AntiAlias=True, Color=_c("#c92214")))
    canvas.drawCircle(-9, 5, 5.6, _ink(2.5, "#f5be3d"))
    if pal["crown"]:
        cr = skia.Path(); cr.moveTo(-22, -40); cr.lineTo(24, -40); cr.lineTo(15, -78); cr.lineTo(0, -104); cr.lineTo(-15, -78); cr.close()
        canvas.drawPath(cr, _shade("#ffe478", "#9c560c", -22, -104, 24, -40)); canvas.drawPath(cr, _ink(2.2))
        canvas.drawLine(-18, -44, 18, -44, _dots(2.2, 6.0))
        if pal["peacock"]:
            pl = skia.Path(); pl.moveTo(-8, -78); pl.quadTo(-34, -120, -18, -138); pl.quadTo(0, -118, 2, -80); pl.close()
            canvas.drawPath(pl, _shade("#28a866", "#0d4a5c", -34, -138, 2, -78)); canvas.drawPath(pl, _ink(1.8))
            canvas.drawCircle(-17, -120, 6.0, skia.Paint(AntiAlias=True, Color=_c("#ffd648")))
            canvas.drawCircle(-17, -120, 2.6, skia.Paint(AntiAlias=True, Color=_c("#1a3c8c")))
    else:
        jt = skia.Path(); jt.moveTo(-22, -40); jt.lineTo(22, -40); jt.cubicTo(20, -68, 12, -88, 0, -96); jt.cubicTo(-14, -88, -22, -68, -22, -40); jt.close()
        canvas.drawPath(jt, skia.Paint(AntiAlias=True, Color=_c("#4a2812" if pal["hair"] == "rishi_jata" else "#1b100c"))); canvas.drawPath(jt, _ink(2.2))
        canvas.drawLine(-16, -52, 16, -52, _dots(2.4, 5.8, "#f5d47a"))
    canvas.restore()

    # Front Arm + Optional Weapon/Instrument Prop
    canvas.save(); canvas.translate(6, -112); draw_rivet(canvas, 0, 0, 4.8); canvas.rotate(-sh_front)
    _draw_limb(canvas, 74, 25, 20, pal["skin_hi"], pal["skin_lo"])
    canvas.translate(0, 74); draw_rivet(canvas, 0, 0, 4.2); canvas.rotate(-el_front)
    _draw_limb(canvas, 66, 20, 14, pal["skin_hi"], pal["skin_lo"], bracelet=True)
    canvas.translate(0, 66)
    if prop == "bow":
        canvas.save(); canvas.rotate(sh_front + el_front - torso_tilt)
        bw = skia.Path(); bw.moveTo(-12, -108); bw.cubicTo(36, -64, 24, -22, 16, 0); bw.cubicTo(24, 22, 36, 64, -12, 108)
        canvas.drawPath(bw, _ink(9.0, "#2b1508")); canvas.drawPath(bw, _ink(5.4, "#ffd454"))
        canvas.drawLine(-12, -108, -12, 108, _ink(2.0, "#fff8e0"))
        canvas.restore()
    elif prop == "flute":
        canvas.save(); canvas.rotate(sh_front + el_front - torso_tilt - 14)
        canvas.drawLine(-18, -8, 118, -8, _ink(9.0, "#241106"))
        canvas.drawLine(-18, -8, 118, -8, _ink(5.5, "#ffd45e"))
        canvas.drawLine(12, -8, 96, -8, _dots(2.6, 12.0, "#241106"))
        canvas.restore()
    elif prop == "scroll":
        canvas.save(); canvas.rotate(sh_front + el_front - torso_tilt)
        canvas.drawRoundRect(skia.Rect.MakeXYWH(-26, -12, 76, 30), 5, 5, _shade("#fae6ad", "#b88236", -26, -12, 50, 18))
        canvas.drawRoundRect(skia.Rect.MakeXYWH(-26, -12, 76, 30), 5, 5, _ink(2.0))
        canvas.drawLine(-18, 0, 40, 0, _dots(2.2, 5.5, "#6b2410"))
        canvas.drawLine(-18, 10, 40, 10, _dots(2.2, 5.5, "#6b2410"))
        canvas.restore()
    _draw_hand(canvas, pal["skin_hi"], pal["skin_lo"])
    canvas.restore()

    canvas.restore(); canvas.restore()

    if draw_rods:
        draw_control_rod(canvas, w_hf[0], w_hf[1], bottom_y=rod_bottom_y, tilt_dx=14 * facing)
        draw_control_rod(canvas, w_hb[0], w_hb[1], bottom_y=rod_bottom_y, tilt_dx=-16 * facing)
    return {"hand_front": w_hf, "hand_back": w_hb, "head": w_head}


# ==============================================================================
# 6. FOUR 100% BRAND-NEW BESPOKE YUGA ENVIRONMENTS (ZERO RECYCLED SETS!)
# ==============================================================================
def draw_kaal_sagar_set(canvas: skia.Canvas, W: int, H: int, t: float, horizon_y: float = 0.565, dawn: bool = False):
    """Bespoke Infinite Cosmic Ocean of Time (Kaal-Sagar) for Live Starry Water Reflections!"""
    hy = int(H * horizon_y)
    p = skia.Paint(AntiAlias=True)
    if dawn:
        p.setShader(skia.GradientShader.MakeLinear(points=[(0, 0), (0, hy + 60)], colors=[_c("#161038"), _c("#6b3238"), _c("#d68438"), _c("#fae2a0")], positions=[0.0, 0.34, 0.72, 1.0]))
    else:
        p.setShader(skia.GradientShader.MakeLinear(points=[(0, 0), (0, hy + 80)], colors=[_c("#040826"), _c("#0d1c59"), _c("#1e3685")], positions=[0.0, 0.48, 1.0]))
    canvas.drawRect(skia.Rect.MakeWH(W, H), p)

    # Distant Sacred Temple Silhouette Spires along cosmic shoreline
    sp = skia.Path()
    sp.moveTo(0, hy); sp.lineTo(0, hy - 55); sp.lineTo(130, hy - 125); sp.lineTo(260, hy - 60)
    sp.lineTo(540, hy - 165); sp.lineTo(820, hy - 65); sp.lineTo(950, hy - 130); sp.lineTo(W, hy - 55); sp.lineTo(W, hy); sp.close()
    canvas.drawPath(sp, _shade("#283978" if not dawn else "#75483a", "#0e1842" if not dawn else "#3a1e18", 0, hy - 165, 0, hy, 195))

    canvas.drawRect(skia.Rect.MakeXYWH(0, hy - 20, W, 22), _shade("#2e4280" if not dawn else "#9e622c", "#101a40" if not dawn else "#542a10", 0, hy - 20, 0, hy))
    canvas.drawLine(0, hy - 18, W, hy - 18, _dots(2.2, 8.5, "#f5e3ba", 210))
    canvas.drawRect(skia.Rect.MakeXYWH(0, hy, W, H - hy), _shade("#10214f", "#040a26", 0, hy, 0, H))


def draw_satyug_golden_tapovan_set(canvas: skia.Canvas, W: int, H: int, t: float):
    """Bespoke Radiant Satyug Pure-Gold Lotus Sanctuary with Blooming Lotus Arches!"""
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial(center=(W * 0.5, H * 0.50), radius=W * 0.92, colors=[_c("#fff9d6"), _c("#f5c258"), _c("#b0681c"), _c("#592c0c")], positions=[0.0, 0.42, 0.78, 1.0]))
    canvas.drawRect(skia.Rect.MakeWH(W, H), p)

    # Soft golden mountain horizon & sacred blooming lotus buds along courtyard!
    hy = int(H * 0.68)
    mt = skia.Path(); mt.moveTo(0, hy); mt.lineTo(185, hy - 165); mt.lineTo(395, hy - 70); mt.lineTo(540, hy - 210); mt.lineTo(745, hy - 85); mt.lineTo(920, hy - 175); mt.lineTo(W, hy - 65); mt.lineTo(W, hy); mt.close()
    canvas.drawPath(mt, _shade("#d99c42", "#875018", 0, hy - 210, 0, hy, 210))
    for px, py in [(185, hy - 165), (540, hy - 210), (920, hy - 175)]:
        sc = skia.Path(); sc.moveTo(px, py); sc.lineTo(px - 38, py + 52); sc.lineTo(px, py + 36); sc.lineTo(px + 38, py + 52); sc.close()
        canvas.drawPath(sc, skia.Paint(AntiAlias=True, Color=_c("#fff8dc", 185)))

    fy = H * 0.805
    canvas.drawRect(skia.Rect.MakeXYWH(0, hy, W, fy - hy), _shade("#688c3e", "#3a5922", 0, hy, 0, fy))
    canvas.drawLine(0, hy + 14, W, hy + 14, _dots(2.4, 9.5, "#fff4c8"))
    canvas.drawRect(skia.Rect.MakeXYWH(0, fy - 42, W, 120), _shade("#a86a28", "#4d270c", 0, fy - 42, 0, fy + 80))
    canvas.drawLine(0, fy - 42, W, fy - 42, _dots(2.6, 9.0, "#fff2c2", 220))

    # Blooming pink-gold sacred lotus flowers swaying along the golden garden!
    for lx in (155, 925):
        sw = 5 * math.sin(t * 2.0 + lx)
        canvas.drawLine(lx, fy - 38, lx + sw, fy - 135, _ink(4.2, "#2e5920"))
        for la in (-34, 0, 34):
            canvas.save(); canvas.translate(lx + sw, fy - 140); canvas.rotate(la)
            canvas.drawOval(skia.Rect.MakeXYWH(-14, -36, 28, 42), _shade("#ff9eb8", "#b82854", -14, -36, 14, 6))
            canvas.drawOval(skia.Rect.MakeXYWH(-14, -36, 28, 42), _ink(1.8))
            canvas.restore()


def draw_era_courtyard_set(canvas: skia.Canvas, W: int, H: int, t: float, era: str = "treta"):
    """Bespoke Treta Ayodhya Terracotta Palace OR Dwapar Twilight Prabhas Patan Shore!"""
    p = skia.Paint(AntiAlias=True)
    if era == "treta":
        p.setShader(skia.GradientShader.MakeRadial(center=(W * 0.5, H * 0.52), radius=W * 0.90, colors=[_c("#fae6ad"), _c("#d4863c"), _c("#733414")], positions=[0.0, 0.52, 1.0]))
    else:
        p.setShader(skia.GradientShader.MakeLinear(points=[(0, 0), (0, H * 0.82)], colors=[_c("#121d54"), _c("#4d326b"), _c("#c97036"), _c("#fad488")], positions=[0.0, 0.34, 0.72, 1.0]))
    canvas.drawRect(skia.Rect.MakeWH(W, H), p)

    # Carved Sandstone Arch Pillars & Swaying Saffron Temple Pennants!
    for px in (0, W - 82):
        canvas.drawRect(skia.Rect.MakeXYWH(px, 0, 82, H * 0.82), _shade("#6b3818", "#301408", px, 0, px + 82, 0, 235))
        canvas.drawRect(skia.Rect.MakeXYWH(px, 0, 82, H * 0.82), _ink(2.4))
        canvas.drawLine(px + 41, 45, px + 41, H * 0.80, _dots(2.6, 12.0, "#f2cf8c", 200))

    if era == "treta":
        # Swaying royal saffron Suryavanshi flags on upper left/right
        for fx, side in [(165, 1), (915, -1)]:
            fl = 10 * math.sin(t * 3.8 + fx)
            fg = skia.Path(); fg.moveTo(fx, 430); fg.lineTo(fx, 560); fg.lineTo(fx + side * (110 + fl), 495); fg.close()
            canvas.drawPath(fg, _shade("#ff7a14", "#b8260c", fx, 430, fx + side * 110, 560)); canvas.drawPath(fg, _ink(2.0))
            canvas.drawLine(fx, 380, fx, 610, _ink(4.0, "#d49832"))

    fy = H * 0.805
    canvas.drawRect(skia.Rect.MakeXYWH(0, fy - 42, W, 120), _shade("#7d4822", "#3b1c0c", 0, fy - 42, 0, fy + 80))
    canvas.drawLine(0, fy - 42, W, fy - 42, _dots(2.6, 9.0, "#f5deb0", 215))


def draw_kaliyug_eclipse_set(canvas: skia.Canvas, W: int, H: int, t: float, storm: float = 1.0):
    """Bespoke Dramatic Kaliyug Solar Eclipse Sky & Crimson-Indigo Storm Horizon!"""
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeLinear(points=[(0, 0), (0, H * 0.82)], colors=[_c("#08071c"), _c("#2d1130"), _c("#7a2224"), _c("#c45824")], positions=[0.0, 0.36, 0.72, 1.0]))
    canvas.drawRect(skia.Rect.MakeWH(W, H), p)

    # Eerie Glowing Solar Eclipse Corona in Upper-Right Mid-Sky (safely below subtitle zone!)
    ex, ey = 835, 520
    pe = skia.Paint(AntiAlias=True)
    pe.setShader(skia.GradientShader.MakeRadial(center=(ex, ey), radius=145, colors=[_c("#ff9c38", int(210 * storm)), _c("#c92414", int(105 * storm)), _c("#140614", 0)], positions=[0.0, 0.52, 1.0]))
    canvas.drawCircle(ex, ey, 145, pe)
    canvas.drawCircle(ex, ey, 58, skia.Paint(AntiAlias=True, Color=_c("#140814")))
    canvas.drawCircle(ex, ey, 60, _ink(3.2, "#ffe085", 220))
    canvas.drawCircle(ex, ey, 72, _dots(2.4, 8.5, "#ffae38", 210))

    # Jagged Storm Clouds drifting across mid-sky
    for cx0, cy0, rx, ry, spd in [(180, 620, 160, 28, 12.0), (620, 675, 190, 32, -9.0)]:
        cx = (cx0 + t * spd) % (W + 300) - 150
        canvas.drawOval(skia.Rect.MakeXYWH(cx - rx, cy0 - ry, rx * 2, ry * 2), skia.Paint(AntiAlias=True, Color=_c("#260f24", 145)))

    fy = H * 0.805
    canvas.drawRect(skia.Rect.MakeXYWH(0, fy - 42, W, 120), _shade("#4a221c", "#1c0a0a", 0, fy - 42, 0, fy + 80))
    canvas.drawLine(0, fy - 42, W, fy - 42, _dots(2.5, 9.0, "#ffba70", 195))
