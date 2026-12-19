import math
import skia

# ==============================================================================
# TRISHUL KA RAHASYA (STORY #25) — 100% BESPOKE THOLU BOMMALATA PUPPET RIGS
# Pure Procedural skia-python Full-Motion Articulated Puppets & Zero Recycled Sets:
# Mahadev, Surya Dev, Devi Sanjna, Dev-Shilpi Vishwakarma, Vishnu, Kartikeya,
# Spinning Bhrami Chakra Cosmic Lathe, Molten Solar Forge & Kaal-Chakra Cosmos!
# ==============================================================================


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


def draw_control_rod(canvas: skia.Canvas, hx: float, hy: float, bottom_y: float = 1920.0, tilt_dx: float = 16.0, w: float = 5.0):
    bx = hx + tilt_dx
    canvas.drawLine(hx + 2, hy + 2, bx + 2, bottom_y, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w + 2.4, Color=_c("#100703", 95)))
    canvas.drawLine(hx, hy, bx, bottom_y, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, Color=_c("#2a160a", 242)))
    canvas.drawLine(hx - 1.0, hy, bx - 1.0, bottom_y, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=1.2, Color=_c("#8a5d34", 150)))
    draw_rivet(canvas, hx, hy, 3.5)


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
# 1. HERO DIVINE WEAPONS & SPINNING BHRAMI CHAKRA COSMIC LATHE!
# ==============================================================================
def draw_trishul_prop(canvas: skia.Canvas, t: float, scale: float = 1.0, molten: float = 0.0, triguna_glow: bool = False):
    """Mahadev's Iconic Blazing Golden Trishul with animated fluttering crimson Damaru ribbons!"""
    canvas.save()
    canvas.scale(scale, scale)
    # Optional 3-Prong Triguna Cosmic Auras (White Sattva | Saffron Rajas | Cosmic Indigo Tamas!)
    if triguna_glow:
        for gx, gy, col in [(-36, -210, "#ffffff"), (0, -245, "#ffae24"), (36, -210, "#5c8dff")]:
            pg = skia.Paint(AntiAlias=True)
            pg.setShader(skia.GradientShader.MakeRadial(center=(gx, gy), radius=68, colors=[_c(col, 170), _c(col, 0)], positions=[0.0, 1.0]))
            canvas.drawCircle(gx, gy, 68, pg)
    if molten > 0.05:
        pm = skia.Paint(AntiAlias=True)
        pm.setShader(skia.GradientShader.MakeRadial(center=(0, -195), radius=125, colors=[_c("#fff9d6", int(190 * molten)), _c("#ff7b14", int(95 * molten)), _c("#ff3b00", 0)], positions=[0.0, 0.5, 1.0]))
        canvas.drawCircle(0, -195, 125, pm)

    shaft_col = "#fff5b8" if molten > 0.5 else "#f2c144"
    prong_col = "#fffce0" if molten > 0.5 else "#ffd45e"
    canvas.drawLine(0, 130, 0, -162, _ink(9.4, "#241106"))
    canvas.drawLine(0, 130, 0, -162, _ink(5.4, shaft_col))
    # Outer curved prongs
    pr = skia.Path()
    pr.moveTo(-36, -230); pr.cubicTo(-46, -172, -16, -152, 0, -155)
    pr.cubicTo(16, -152, 46, -172, 36, -230)
    canvas.drawPath(pr, _ink(10.0, "#241106"))
    canvas.drawPath(pr, _ink(6.0, prong_col))
    # Razor central blade
    sp = skia.Path()
    sp.moveTo(-11, -160); sp.lineTo(0, -262); sp.lineTo(11, -160); sp.close()
    canvas.drawPath(sp, _shade("#fff6b0" if molten > 0.4 else "#ffe88a", "#b06810", -11, -262, 11, -160))
    canvas.drawPath(sp, _ink(2.1))
    canvas.drawLine(0, -168, 0, -242, _dots(2.0, 7.0, "#ffffff", 220))
    # Tied Crimson Hourglass Damaru + fluttering golden cord!
    dm = skia.Path()
    dm.moveTo(-24, -124); dm.lineTo(24, -106); dm.lineTo(24, -124); dm.lineTo(-24, -106); dm.close()
    canvas.drawPath(dm, _shade("#b82214", "#5c0c06", -24, -124, 24, -106))
    canvas.drawPath(dm, _ink(1.9))
    canvas.drawLine(-22, -120, -22, -110, _dots(2.2, 4.5, "#ffe49c"))
    canvas.drawLine(22, -120, 22, -110, _dots(2.2, 4.5, "#ffe49c"))
    sw = 10.0 * math.sin(t * 5.6)
    canvas.drawLine(0, -115, -28 + sw, -88, _ink(2.6, "#f7ca48"))
    canvas.drawCircle(-28 + sw, -88, 3.8, skia.Paint(AntiAlias=True, Color=_c("#d92616")))
    canvas.restore()


def draw_sudarshana_chakra(canvas: skia.Canvas, cx: float, cy: float, r: float, t: float, speed: float = 110.0):
    """Spinning 16-blade Blazing Golden Sudarshana Chakra with perforated dot ring!"""
    canvas.save()
    canvas.translate(cx, cy)
    pg = skia.Paint(AntiAlias=True)
    pg.setShader(skia.GradientShader.MakeRadial(center=(0, 0), radius=r * 1.9, colors=[_c("#fff5b8", 180), _c("#ff9c1a", 85), _c("#ff5500", 0)], positions=[0.0, 0.45, 1.0]))
    canvas.drawCircle(0, 0, r * 1.9, pg)
    canvas.rotate(t * speed)
    p = skia.Path()
    n = 32
    for i in range(n):
        a = (2 * math.pi * i) / n
        rr = r * 1.18 if i % 2 == 0 else r * 0.82
        if i == 0:
            p.moveTo(math.cos(a) * rr, math.sin(a) * rr)
        else:
            p.lineTo(math.cos(a) * rr, math.sin(a) * rr)
    p.close()
    canvas.drawPath(p, _shade("#fff2a6", "#cc6b10", -r, -r, r, r))
    canvas.drawPath(p, _ink(2.0, "#4a1c06"))
    canvas.drawCircle(0, 0, r * 0.62, _shade("#ffcf48", "#8f420a", -r * 0.6, -r * 0.6, r * 0.6, r * 0.6))
    canvas.drawCircle(0, 0, r * 0.62, _ink(2.0))
    canvas.drawCircle(0, 0, r * 0.46, _dots(2.4, 7.0, "#fff8e0"))
    canvas.drawCircle(0, 0, r * 0.22, skia.Paint(AntiAlias=True, Color=_c("#241106")))
    draw_rivet(canvas, 0, 0, r * 0.14)
    canvas.restore()


def draw_pinaka_bow(canvas: skia.Canvas, cx: float, cy: float, h: float, t: float, tilt_deg: float = 0.0):
    """Mahadev's Sacred Sapphire-Gold Pinaka Dhanush with glowing string!"""
    canvas.save()
    canvas.translate(cx, cy)
    canvas.rotate(tilt_deg)
    pg = skia.Paint(AntiAlias=True)
    pg.setShader(skia.GradientShader.MakeRadial(center=(0, 0), radius=h * 0.72, colors=[_c("#b8e4ff", 145), _c("#4287f5", 50), _c("#1b2a66", 0)], positions=[0.0, 0.5, 1.0]))
    canvas.drawCircle(0, 0, h * 0.72, pg)
    bw = skia.Path()
    bw.moveTo(-18, -h * 0.5); bw.cubicTo(48, -h * 0.28, 32, -h * 0.10, 18, 0)
    bw.cubicTo(32, h * 0.10, 48, h * 0.28, -18, h * 0.5)
    canvas.drawPath(bw, _ink(12.0, "#1c0e06"))
    canvas.drawPath(bw, _ink(7.2, "#ffd45e"))
    canvas.drawPath(bw, _dots(2.6, 8.5, "#ffffff"))
    canvas.drawLine(-18, -h * 0.5, -18, h * 0.5, _ink(2.6, "#dff4ff"))
    canvas.restore()


def draw_shakti_vel(canvas: skia.Canvas, cx: float, cy: float, h: float, t: float, tilt_deg: float = 0.0):
    """Lord Kartikeya's Blazing Solar-Forged Golden Shakti Vel Spear!"""
    canvas.save()
    canvas.translate(cx, cy)
    canvas.rotate(tilt_deg)
    pg = skia.Paint(AntiAlias=True)
    pg.setShader(skia.GradientShader.MakeRadial(center=(0, -h * 0.34), radius=h * 0.35, colors=[_c("#ffe89c", 160), _c("#ff5514", 0)], positions=[0.0, 1.0]))
    canvas.drawCircle(0, -h * 0.34, h * 0.35, pg)
    canvas.drawLine(0, h * 0.5, 0, -h * 0.18, _ink(9.0, "#241106"))
    canvas.drawLine(0, h * 0.5, 0, -h * 0.18, _ink(5.2, "#f5be3d"))
    hd = skia.Path()
    hd.moveTo(0, -h * 0.52); hd.cubicTo(34, -h * 0.34, 24, -h * 0.20, 0, -h * 0.16)
    hd.cubicTo(-24, -h * 0.20, -34, -h * 0.34, 0, -h * 0.52); hd.close()
    canvas.drawPath(hd, _shade("#fff2a8", "#d95b14", -34, -h * 0.52, 34, -h * 0.16))
    canvas.drawPath(hd, _ink(2.2))
    canvas.drawLine(0, -h * 0.45, 0, -h * 0.22, _dots(2.2, 6.5, "#ffffff"))
    canvas.restore()


def draw_bhrami_chakra(canvas: skia.Canvas, cx: float, cy: float, r: float, t: float, speed: float = 140.0, floor_y: float = 1545.0):
    """Vishwakarma's Spinning Golden Cosmic Lathe Wheel (Bhrami Chakra) mounted on wooden forge stand!"""
    # Carved wooden pedestal legs reaching solidly to floor_y
    st = skia.Path()
    st.moveTo(cx - r * 0.65, floor_y); st.lineTo(cx - 24, cy); st.lineTo(cx + 24, cy); st.lineTo(cx + r * 0.65, floor_y); st.close()
    canvas.drawPath(st, _shade("#6b3818", "#2d1408", cx - r, cy, cx + r, floor_y))
    canvas.drawPath(st, _ink(2.6))
    canvas.drawLine(cx - r * 0.48, floor_y - 14, cx + r * 0.48, floor_y - 14, _dots(2.4, 8.0))

    # Molten glow behind spinning wheel
    pg = skia.Paint(AntiAlias=True)
    pg.setShader(skia.GradientShader.MakeRadial(center=(cx, cy), radius=r * 1.65, colors=[_c("#fff0a8", 165), _c("#ff7b18", 85), _c("#ff3b00", 0)], positions=[0.0, 0.55, 1.0]))
    canvas.drawCircle(cx, cy, r * 1.65, pg)

    canvas.save()
    canvas.translate(cx, cy)
    canvas.rotate(t * speed)
    # Outer serrated rim + double golden rings
    rim = skia.Path()
    for i in range(48):
        a = (2 * math.pi * i) / 48.0
        rr = r * 1.08 if i % 2 == 0 else r * 0.96
        if i == 0:
            rim.moveTo(math.cos(a) * rr, math.sin(a) * rr)
        else:
            rim.lineTo(math.cos(a) * rr, math.sin(a) * rr)
    rim.close()
    canvas.drawPath(rim, _shade("#f7c848", "#8f4a0e", -r, -r, r, r))
    canvas.drawPath(rim, _ink(2.4))
    canvas.drawCircle(0, 0, r * 0.84, skia.Paint(AntiAlias=True, Color=_c("#3a1b0a", 190)))
    canvas.drawCircle(0, 0, r * 0.84, _ink(2.4))
    canvas.drawCircle(0, 0, r * 0.92, _dots(2.6, 8.0, "#fff8dc"))
    # 12 ornate spokes
    for k in range(12):
        a = (2 * math.pi * k) / 12.0
        canvas.drawLine(0, 0, math.cos(a) * r * 0.84, math.sin(a) * r * 0.84, _ink(6.0, "#e6a432"))
        canvas.drawLine(0, 0, math.cos(a) * r * 0.84, math.sin(a) * r * 0.84, _dots(2.2, 8.5, "#fff4d0"))
    canvas.drawCircle(0, 0, r * 0.24, _shade("#ffd966", "#9c5210", -r * 0.24, -r * 0.24, r * 0.24, r * 0.24))
    canvas.drawCircle(0, 0, r * 0.24, _ink(2.2))
    draw_rivet(canvas, 0, 0, 7.0)
    canvas.restore()


# ==============================================================================
# 2. FULL-MOTION ARTICULATED THOLU BOMMALATA DEITY & CRAFTSMAN RIGS!
# ==============================================================================
PALETTES = {
    "shiva": {
        "skin_hi": "#7cb8d4", "skin_lo": "#3a6e8c",
        "dhoti_hi": "#d48828", "dhoti_lo": "#78400c", "tiger": True,
        "sash_hi": "#b84514", "sash_lo": "#631e08",
        "hair": "shiva_jata", "beard": False, "halo": True, "halo_tint": "#8cd4ff",
        "crown": False, "garland": "snake", "saree": False,
    },
    "surya": {
        "skin_hi": "#ffe066", "skin_lo": "#c96e10",
        "dhoti_hi": "#d92b14", "dhoti_lo": "#7a0e06", "tiger": False,
        "sash_hi": "#ffcf48", "sash_lo": "#b05c0c",
        "hair": "royal", "beard": False, "halo": True, "halo_tint": "#ffd23f",
        "crown": True, "crown_hi": "#fff3a6", "crown_lo": "#b8600a", "garland": "gold", "saree": False,
    },
    "sanjna": {
        "skin_hi": "#f2c88c", "skin_lo": "#b57c42",
        "dhoti_hi": "#c92014", "dhoti_lo": "#6e0a06", "tiger": False,
        "sash_hi": "#f59e28", "sash_lo": "#8c4208",
        "hair": "veil", "beard": False, "halo": False, "halo_tint": "#ffcf70",
        "crown": True, "crown_hi": "#f7ca48", "crown_lo": "#9e5c10", "garland": "gold", "saree": True,
    },
    "vishwakarma": {
        "skin_hi": "#dba878", "skin_lo": "#96643c",
        "dhoti_hi": "#f2e6cc", "dhoti_lo": "#b09972", "tiger": False,
        "sash_hi": "#e08e28", "sash_lo": "#80420a",
        "hair": "white_hair", "beard": True, "halo": True, "halo_tint": "#ffe085",
        "crown": True, "crown_hi": "#f7ca48", "crown_lo": "#9c5c10", "garland": "gold", "saree": False,
    },
    "vishnu": {
        "skin_hi": "#5498cc", "skin_lo": "#245485",
        "dhoti_hi": "#f2b824", "dhoti_lo": "#995c0a", "tiger": False,
        "sash_hi": "#d92c18", "sash_lo": "#7a1008",
        "hair": "royal", "beard": False, "halo": True, "halo_tint": "#ffe066",
        "crown": True, "crown_hi": "#ffe066", "crown_lo": "#9e5a0c", "garland": "gold", "saree": False,
    },
    "kartikeya": {
        "skin_hi": "#f0b468", "skin_lo": "#b06c2c",
        "dhoti_hi": "#c43414", "dhoti_lo": "#661206", "tiger": False,
        "sash_hi": "#2d7d4a", "sash_lo": "#124226",
        "hair": "peacock", "beard": False, "halo": True, "halo_tint": "#ffb84d",
        "crown": True, "crown_hi": "#ffd654", "crown_lo": "#9c580c", "garland": "gold", "saree": False,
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


def _draw_hand(canvas, c1, c2, gesture="open"):
    p = skia.Path()
    if gesture == "point":
        p.moveTo(-6, -2); p.lineTo(7, -2); p.lineTo(10, 12); p.lineTo(5, 32); p.lineTo(0, 31); p.lineTo(1, 16); p.quadTo(-9, 18, -8, 8); p.close()
    elif gesture == "grip":
        p.addOval(skia.Rect.MakeXYWH(-9, -2, 18, 18))
    else:
        p.moveTo(-6, -2); p.quadTo(9, 2, 14, 18); p.quadTo(15, 25, 7, 24); p.quadTo(2, 26, -4, 21); p.quadTo(-10, 14, -6, -2); p.close()
    canvas.drawPath(p, _shade(c1, c2, -10, -2, 16, 32))
    canvas.drawPath(p, _ink(1.9))


def _draw_hammer(canvas: skia.Canvas):
    """Dev-Shilpi Vishwakarma's Celestial Golden Sculpting Hammer."""
    canvas.drawLine(0, 22, 0, -76, _ink(7.5, "#241106"))
    canvas.drawLine(0, 22, 0, -76, _ink(4.2, "#a86224"))
    canvas.drawRoundRect(skia.Rect.MakeXYWH(-32, -96, 64, 28), 5, 5, _shade("#ffe488", "#9c5c10", -32, -96, 32, -68))
    canvas.drawRoundRect(skia.Rect.MakeXYWH(-32, -96, 64, 28), 5, 5, _ink(2.2))
    canvas.drawLine(-24, -82, 24, -82, _dots(2.2, 6.0, "#fff8e0"))


def _draw_head(canvas: skia.Canvas, pal: dict, t: float, blink: bool):
    """Strict side-profile backlit Tholu Bommalata head."""
    # Back hair / veil
    if pal["hair"] == "veil":
        vl = skia.Path()
        vl.moveTo(-6, -54); vl.cubicTo(-48, -42, -54, 24, -46, 92); vl.lineTo(-14, 74); vl.lineTo(-12, -18); vl.close()
        canvas.drawPath(vl, _shade("#d92616", "#6e0a06", -54, -54, -6, 92))
        canvas.drawPath(vl, _ink(2.2))
        canvas.drawLine(-42, -28, -40, 76, _dots(2.2, 7.5))
    else:
        hc = "#ebe5d8" if pal["hair"] == "white_hair" else "#1a100c"
        bk = skia.Path()
        bk.moveTo(-10, -46); bk.cubicTo(-44, -40, -44, -2, -32, 18); bk.quadTo(-18, 20, -14, 4); bk.close()
        canvas.drawPath(bk, skia.Paint(AntiAlias=True, Color=_c(hc)))
        canvas.drawPath(bk, _ink(1.9))

    # Strict side-profile face
    face = skia.Path()
    face.moveTo(-16, -46); face.quadTo(16, -46, 23, -28)
    face.lineTo(34, -8); face.lineTo(25, -4)
    face.quadTo(30, 3, 25, 8); face.quadTo(26, 17, 15, 20); face.quadTo(-6, 22, -18, 6); face.close()
    canvas.drawPath(face, _shade(pal["skin_hi"], pal["skin_lo"], -18, -46, 36, 22))
    canvas.drawPath(face, _ink(2.2))
    canvas.drawLine(19, 4, 25, 4, _ink(1.9, "#7a1d14", 205))
    if pal["saree"]:
        canvas.drawCircle(30, -4, 4.5, _ink(1.6, "#f7ca48"))

    # Flowing white dotted craftsman beard for Vishwakarma
    if pal["beard"]:
        bd = skia.Path()
        bd.moveTo(22, 8); bd.cubicTo(30, 42, 14, 84, -2, 92); bd.cubicTo(-16, 76, -18, 38, -12, 12); bd.close()
        canvas.drawPath(bd, _shade("#f4efe4", "#bdb29d", -16, 8, 28, 92))
        canvas.drawPath(bd, _ink(2.0))
        canvas.drawLine(6, 22, 2, 78, _dots(2.0, 7.2, "#ffffff", 215))
        canvas.drawLine(24, 1, 8, 10, _ink(3.8, "#f2ece0"))

    # Single large kohl almond eye
    ex, ey = 15, -18
    eb = skia.Path(); eb.moveTo(ex - 11, ey - 10); eb.quadTo(ex + 1, ey - 15, ex + 10, ey - 8)
    canvas.drawPath(eb, _ink(2.5, "#160a05"))
    if blink:
        canvas.drawLine(ex - 8, ey, ex + 8, ey, _ink(2.4, "#160a05"))
    else:
        eye = skia.Path(); eye.moveTo(ex - 10, ey); eye.quadTo(ex, ey - 7, ex + 9, ey); eye.quadTo(ex, ey + 6, ex - 10, ey); eye.close()
        canvas.drawPath(eye, skia.Paint(AntiAlias=True, Color=_c("#fff9ee")))
        canvas.drawCircle(ex + 2, ey, 3.5, skia.Paint(AntiAlias=True, Color=_c("#140905")))
        canvas.drawCircle(ex + 3.1, ey - 1.1, 1.2, skia.Paint(AntiAlias=True, Color=_c("#ffffff")))
        canvas.drawPath(eye, _ink(2.0, "#140905"))

    # Forehead Tilak / Shiva Tripundra + Third Eye!
    if pal["hair"] == "shiva_jata":
        for ty in (-33, -29, -25):
            canvas.drawLine(14, ty, 24, ty, _ink(1.8, "#fff8e8"))
        canvas.drawOval(skia.Rect.MakeXYWH(20, -34, 5, 11), skia.Paint(AntiAlias=True, Color=_c("#e62414")))
    else:
        canvas.drawLine(21, -33, 24, -22, _ink(2.5, "#fff8e4"))
        canvas.drawCircle(23, -26, 2.0, skia.Paint(AntiAlias=True, Color=_c("#c92214")))

    # Ear & golden Kundala
    canvas.drawOval(skia.Rect.MakeXYWH(-14, -18, 10, 18), _shade(pal["skin_hi"], pal["skin_lo"], -14, -18, -4, 0))
    canvas.drawOval(skia.Rect.MakeXYWH(-14, -18, 10, 18), _ink(1.7))
    canvas.drawCircle(-9, 5, 5.8, _ink(2.6, "#f5be3d"))

    # Headwear: Shiva Jata + SINGLE Silver Crescent Moon & Ganga | Golden Mukut Crown!
    if pal["hair"] == "shiva_jata":
        jt = skia.Path()
        jt.moveTo(-22, -40); jt.lineTo(22, -40); jt.cubicTo(20, -68, 12, -88, 0, -96)
        jt.cubicTo(-14, -88, -22, -68, -22, -40); jt.close()
        canvas.drawPath(jt, skia.Paint(AntiAlias=True, Color=_c("#1b100c")))
        canvas.drawPath(jt, _ink(2.2))
        canvas.drawLine(-16, -52, 16, -52, _dots(2.4, 5.8, "#f0e8d8"))
        # Single Glowing Silver Crescent Moon on Jata
        canvas.drawArc(skia.Rect.MakeXYWH(2, -78, 22, 22), 20, 210, False, _ink(4.2, "#eef8ff"))
        # Arching Ganga stream
        gw = 4 * math.sin(t * 4.0)
        gp = skia.Path(); gp.moveTo(0, -94); gp.quadTo(-26, -118 + gw, -52, -76)
        canvas.drawPath(gp, _ink(3.5, "#a6e0ff", 215))
        canvas.drawPath(gp, _dots(2.2, 6.5, "#ffffff", 230))
    elif pal["crown"]:
        cr = skia.Path()
        cr.moveTo(-22, -40); cr.lineTo(24, -40); cr.lineTo(16, -78); cr.lineTo(0, -106); cr.lineTo(-16, -78); cr.close()
        canvas.drawPath(cr, _shade(pal["crown_hi"], pal["crown_lo"], -22, -106, 24, -40))
        canvas.drawPath(cr, _ink(2.2))
        canvas.drawLine(-18, -44, 18, -44, _dots(2.2, 6.0))
        canvas.drawCircle(10, -48, 4.6, skia.Paint(AntiAlias=True, Color=_c("#c91e14")))
        if pal["hair"] == "peacock":
            # Peacock plume behind Kartikeya's crown
            pl = skia.Path(); pl.moveTo(-12, -76); pl.quadTo(-38, -112, -26, -126); pl.quadTo(-8, -108, -4, -78); pl.close()
            canvas.drawPath(pl, _shade("#28a866", "#0d4a5c", -38, -126, -4, -76))
            canvas.drawPath(pl, _ink(1.8))
            canvas.drawCircle(-22, -112, 5.5, skia.Paint(AntiAlias=True, Color=_c("#ffd648")))


def draw_character_puppet(
    canvas: skia.Canvas,
    role: str,
    x: float,
    y: float,
    t: float,
    facing: int = 1,
    scale: float = 1.0,
    torso_tilt: float = 0.0,
    head_tilt: float = 0.0,
    sh_back: float = 16.0,
    el_back: float = 24.0,
    sh_front: float = 28.0,
    el_front: float = 24.0,
    hip_back: float = -6.0,
    knee_back: float = 8.0,
    hip_front: float = 8.0,
    knee_front: float = 10.0,
    hand_front_gesture: str = "open",
    prop: str = "none",          # none | trishul | trishul_molten | trishul_triguna | hammer | chakra | vel | pinaka
    seated: bool = False,
    draw_rods: bool = True,
    rod_bottom_y: float = 1920.0,
    halo_boost: float = 1.0,
    halo_r_mult: float = 1.0,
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
        draw_sun_halo(
            canvas, w_head[0], w_head[1] - 26 * scale,
            r=78 * scale * halo_r_mult, rot_deg=t * (18.0 if role == "surya" else 13.0),
            glow_boost=halo_boost, tint=pal["halo_tint"]
        )

    canvas.save()
    canvas.translate(pelvis_x, pelvis_y)
    canvas.scale(facing * scale, scale)

    # Legs (Grounded Seated Padmasana OR Articulated Standing)
    if seated:
        pad = skia.Path()
        pad.moveTo(-64, 52); pad.cubicTo(-78, 12, -32, -8, 0, -6); pad.cubicTo(36, -8, 82, 12, 68, 52)
        pad.quadTo(0, 68, -64, 52); pad.close()
        canvas.drawPath(pad, _shade(pal["dhoti_hi"], pal["dhoti_lo"], -70, -8, 70, 66))
        canvas.drawPath(pad, _ink(2.4))
        canvas.drawLine(-54, 44, 56, 44, _dots(2.6, 7.5))
    else:
        for h_d, k_d, dim in [(hip_back, knee_back, True), (hip_front, knee_front, False)]:
            canvas.save()
            canvas.translate(-6 if dim else 6, 8)
            canvas.rotate(-h_d)
            c1 = pal["skin_lo"] if dim else pal["skin_hi"]
            _draw_limb(canvas, 82, 32, 23, c1, pal["skin_lo"])
            canvas.translate(0, 82); draw_rivet(canvas, 0, 0, 4.2); canvas.rotate(k_d)
            _draw_limb(canvas, 80, 23, 15, c1, pal["skin_lo"])
            canvas.translate(0, 80)
            ft = skia.Path(); ft.moveTo(-8, 0); ft.lineTo(8, 0); ft.quadTo(26, 9, 32, 17); ft.lineTo(-10, 17); ft.close()
            canvas.drawPath(ft, _shade(c1, pal["skin_lo"], -10, 0, 32, 17))
            canvas.drawPath(ft, _ink(2.0))
            canvas.restore()

        sk_len = 148 if pal["saree"] else 116
        dh = skia.Path()
        dh.moveTo(-26, -12); dh.lineTo(26, -12); dh.quadTo(38, sk_len * 0.45, 34, sk_len); dh.lineTo(-32, sk_len); dh.quadTo(-38, sk_len * 0.45, -26, -12); dh.close()
        canvas.drawPath(dh, _shade(pal["dhoti_hi"], pal["dhoti_lo"], -36, -12, 36, sk_len))
        canvas.drawPath(dh, _ink(2.4))
        canvas.drawLine(-28, sk_len - 8, 28, sk_len - 8, _dots(2.6, 7.2))
        if pal["tiger"]:
            for sy in (14, 42, 72):
                canvas.drawLine(-24, sy, 22, sy + 10, _ink(3.2, "#3a1606", 190))

    # Back Arm
    canvas.save(); canvas.rotate(torso_tilt)
    canvas.save(); canvas.translate(-8, -112); canvas.rotate(-sh_back)
    _draw_limb(canvas, 74, 24, 19, pal["skin_lo"], pal["skin_lo"])
    canvas.translate(0, 74); draw_rivet(canvas, 0, 0, 4.0); canvas.rotate(-el_back)
    _draw_limb(canvas, 66, 19, 14, pal["skin_lo"], pal["skin_lo"], bracelet=True)
    canvas.translate(0, 66)
    if prop in ("trishul", "trishul_molten", "trishul_triguna"):
        canvas.save(); canvas.rotate(sh_back + el_back - torso_tilt)
        draw_trishul_prop(canvas, t, scale=1.0, molten=(1.0 if prop == "trishul_molten" else 0.0), triguna_glow=(prop == "trishul_triguna"))
        canvas.restore()
    _draw_hand(canvas, pal["skin_lo"], pal["skin_lo"])
    canvas.restore()

    # Torso
    torso = skia.Path()
    torso.moveTo(-24, -10); torso.cubicTo(-34, -54, -38, -96, -28, -122)
    torso.lineTo(28, -122); torso.cubicTo(38, -94, 35, -52, 24, -10); torso.close()
    t1 = pal["dhoti_hi"] if pal["saree"] else pal["skin_hi"]
    t2 = pal["dhoti_lo"] if pal["saree"] else pal["skin_lo"]
    canvas.drawPath(torso, _shade(t1, t2, -36, -122, 36, -10))
    canvas.drawPath(torso, _ink(2.3))

    # Necklace / Vasuki Cobra
    if pal["garland"] == "snake":
        sn = skia.Path(); sn.moveTo(-18, -118); sn.quadTo(8, -102, 26, -116); sn.quadTo(38, -126, 30, -138)
        canvas.drawPath(sn, _ink(7.5, "#1b3022")); canvas.drawPath(sn, _ink(4.5, "#4c7d52"))
        canvas.drawPath(sn, _dots(2.0, 6.0, "#d8f2c2"))
    else:
        canvas.drawArc(skia.Rect.MakeXYWH(-22, -126, 52, 36), 12, 152, False, _ink(4.0, "#f2c144"))
        canvas.drawArc(skia.Rect.MakeXYWH(-22, -126, 52, 36), 12, 152, False, _dots(2.4, 5.8))

    # Uttariya Shawl
    shl = skia.Path(); shl.moveTo(-26, -120); shl.quadTo(-44, -60, -34, 12); shl.lineTo(-18, 8); shl.quadTo(-24, -52, -14, -116); shl.close()
    canvas.drawPath(shl, _shade(pal["sash_hi"], pal["sash_lo"], -44, -120, -14, 12))
    canvas.drawPath(shl, _ink(1.8))

    # Neck & Head
    canvas.drawRoundRect(skia.Rect.MakeXYWH(-11, -142, 22, 24), 5, 5, _shade(pal["skin_hi"], pal["skin_lo"], -11, -142, 11, -118))
    canvas.drawRoundRect(skia.Rect.MakeXYWH(-11, -142, 22, 24), 5, 5, _ink(1.9))
    canvas.save(); canvas.translate(2, -142); canvas.rotate(head_tilt)
    _draw_head(canvas, pal, t, blink=((t + x * 0.008) % 4.0) > 3.86)
    canvas.restore()

    # Front Arm + Optional Weapon/Tool Prop!
    canvas.save(); canvas.translate(6, -112); draw_rivet(canvas, 0, 0, 4.8); canvas.rotate(-sh_front)
    _draw_limb(canvas, 74, 25, 20, pal["skin_hi"], pal["skin_lo"])
    canvas.translate(0, 74); draw_rivet(canvas, 0, 0, 4.2); canvas.rotate(-el_front)
    _draw_limb(canvas, 66, 20, 14, pal["skin_hi"], pal["skin_lo"], bracelet=True)
    canvas.translate(0, 66)
    if prop == "hammer":
        canvas.save(); canvas.rotate(sh_front + el_front - torso_tilt - 20); _draw_hammer(canvas); canvas.restore()
    elif prop == "chakra":
        canvas.save(); canvas.rotate(sh_front + el_front - torso_tilt)
        draw_sudarshana_chakra(canvas, 18, -32, 42, t)
        canvas.restore()
    elif prop == "vel":
        canvas.save(); canvas.rotate(sh_front + el_front - torso_tilt)
        draw_shakti_vel(canvas, 6, -40, 260, t)
        canvas.restore()
    elif prop == "pinaka":
        canvas.save(); canvas.rotate(sh_front + el_front - torso_tilt)
        draw_pinaka_bow(canvas, 12, -10, 210, t)
        canvas.restore()
    _draw_hand(canvas, pal["skin_hi"], pal["skin_lo"], hand_front_gesture)
    canvas.restore()

    canvas.restore(); canvas.restore()

    if draw_rods:
        draw_control_rod(canvas, w_hf[0], w_hf[1], bottom_y=rod_bottom_y, tilt_dx=14 * facing)
        draw_control_rod(canvas, w_hb[0], w_hb[1], bottom_y=rod_bottom_y, tilt_dx=-16 * facing)

    return {"hand_front": w_hf, "hand_back": w_hb, "head": w_head}


# ==============================================================================
# 3. FOUR 100% BRAND-NEW BESPOKE ENVIRONMENTS (ZERO RECYCLED SETS!)
# ==============================================================================
def draw_kailash_cosmic_lake_set(canvas: skia.Canvas, W: int, H: int, t: float, horizon_y: float = 0.565, dawn_amber: bool = False):
    """Bespoke Mount Kailash Snow-Peaks Over Sacred Lake Mansarovar for Live Cosmic Reflections!"""
    hy = int(H * horizon_y)
    p = skia.Paint(AntiAlias=True)
    if dawn_amber:
        p.setShader(skia.GradientShader.MakeLinear(points=[(0, 0), (0, hy + 60)], colors=[_c("#261838"), _c("#7a3e28"), _c("#d68e42"), _c("#fae3a8")], positions=[0.0, 0.30, 0.68, 1.0]))
    else:
        p.setShader(skia.GradientShader.MakeLinear(points=[(0, 0), (0, hy + 80)], colors=[_c("#040928"), _c("#0e1f60"), _c("#243e94")], positions=[0.0, 0.48, 1.0]))
    canvas.drawRect(skia.Rect.MakeWH(W, H), p)

    # Subtle glowing lunar aura behind Mount Kailash
    p_m = skia.Paint(AntiAlias=True)
    p_m.setShader(skia.GradientShader.MakeRadial(center=(W * 0.5, hy - 220), radius=480, colors=[_c("#ffe4a8" if dawn_amber else "#9ecbff", 115), _c("#0a164a", 0)], positions=[0.0, 1.0]))
    canvas.drawCircle(W * 0.5, hy - 220, 480, p_m)

    # Iconic Pyramidal Mount Kailash Snowy Peak Range!
    mt = skia.Path()
    mt.moveTo(0, hy); mt.lineTo(0, hy - 95); mt.lineTo(195, hy - 225); mt.lineTo(360, hy - 140)
    mt.lineTo(540, hy - 320); mt.lineTo(725, hy - 145); mt.lineTo(905, hy - 235); mt.lineTo(W, hy - 110); mt.lineTo(W, hy); mt.close()
    canvas.drawPath(mt, _shade("#4a5d8f" if not dawn_amber else "#78534a", "#14204a" if not dawn_amber else "#3b231e", 0, hy - 320, 0, hy, 230))
    canvas.drawPath(mt, _ink(2.2, "#121a36", 190))
    # Luminous Dotted Snow Caps on Mount Kailash!
    for px, py, w_c, h_c in [(195, hy - 225, 58, 72), (540, hy - 320, 92, 118), (905, hy - 235, 62, 76)]:
        sc = skia.Path(); sc.moveTo(px, py); sc.lineTo(px - w_c, py + h_c); sc.lineTo(px, py + h_c * 0.65); sc.lineTo(px + w_c, py + h_c); sc.close()
        canvas.drawPath(sc, _shade("#f5f9ff", "#9cb8e8", px, py, px, py + h_c, 200))
    # Horizontal snow ridge dot lines
    canvas.drawLine(455, hy - 205, 625, hy - 205, _dots(2.4, 9.0, "#ffffff", 180))

    # Sacred Mansarovar Stone Ghat Edge + Calm Cosmic Lake Water below `hy`
    canvas.drawRect(skia.Rect.MakeXYWH(0, hy - 22, W, 24), _shade("#344780" if not dawn_amber else "#9c622e", "#121c40" if not dawn_amber else "#593012", 0, hy - 22, 0, hy))
    canvas.drawLine(0, hy - 20, W, hy - 20, _dots(2.2, 8.5, "#f5e3ba", 210))
    canvas.drawRect(skia.Rect.MakeXYWH(0, hy, W, H - hy), _shade("#10214f", "#040a26", 0, hy, 0, H))


def draw_surya_lok_palace_set(canvas: skia.Canvas, W: int, H: int, t: float, heat_intensity: float = 1.0):
    """Bespoke Blazing Surya-Lok Golden Celestial Sanctum with Radiating Sun-Rays & Heat Haze!"""
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial(
        center=(W * 0.34, H * 0.50), radius=W * 0.92,
        colors=[_c("#fff8cc"), _c("#f5a624"), _c("#b84210"), _c("#591808")], positions=[0.0, 0.36, 0.72, 1.0],
    ))
    canvas.drawRect(skia.Rect.MakeWH(W, H), p)

    # Slowly rotating backlit golden Solar Rays radiating across Surya-Lok!
    canvas.save()
    canvas.translate(W * 0.34, H * 0.50)
    canvas.rotate(t * 5.5)
    for i in range(18):
        a0 = (2 * math.pi * i) / 18.0
        a1 = a0 + 0.14
        ray = skia.Path(); ray.moveTo(0, 0); ray.lineTo(math.cos(a0) * 1400, math.sin(a0) * 1400); ray.lineTo(math.cos(a1) * 1400, math.sin(a1) * 1400); ray.close()
        canvas.drawPath(ray, skia.Paint(AntiAlias=True, Color=_c("#fff4b8", int(32 * heat_intensity))))
    canvas.restore()

    # Ornate Gilded Solar Chariot Pillars on Left & Right
    for px in (0, W - 84):
        canvas.drawRect(skia.Rect.MakeXYWH(px, 0, 84, H * 0.82), _shade("#8c4a14", "#4a1f06", px, 0, px + 84, 0, 230))
        canvas.drawRect(skia.Rect.MakeXYWH(px, 0, 84, H * 0.82), _ink(2.5))
        canvas.drawLine(px + 42, 50, px + 42, H * 0.80, _dots(2.8, 12.0, "#ffe49c", 210))

    # Scalloped Solar Palace Upper Arch (cleanly above subtitle safe zone!)
    arch = skia.Path(); arch.moveTo(0, 0); arch.lineTo(W, 0); arch.lineTo(W, 195); arch.quadTo(W * 0.5, 88, 0, 195); arch.close()
    canvas.drawPath(arch, _shade("#6b2e0c", "#381404", 0, 0, 0, 195, 235))
    canvas.drawPath(arch, _ink(2.4))
    ad = skia.Path(); ad.moveTo(20, 182); ad.quadTo(W * 0.5, 78, W - 20, 182)
    canvas.drawPath(ad, _dots(3.2, 13.0, "#ffdc78", 210))

    # Gilded Surya-Lok Floor
    fy = H * 0.805
    canvas.drawRect(skia.Rect.MakeXYWH(0, fy - 42, W, 120), _shade("#a85c1c", "#4d2208", 0, fy - 42, 0, fy + 80))
    canvas.drawLine(0, fy - 42, W, fy - 42, _dots(2.6, 9.0, "#fff0bd", 220))


def draw_vishwakarma_forge_set(canvas: skia.Canvas, W: int, H: int, t: float, glow_boost: float = 1.0):
    """Bespoke Celestial Forge Workshop of Dev-Shilpi Vishwakarma with Molten Hearth & Brass Chains!"""
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial(
        center=(W * 0.5, H * 0.58), radius=W * 0.88,
        colors=[_c("#ffe8a6"), _c("#d67428"), _c("#5e2412"), _c("#240d0a")], positions=[0.0, 0.42, 0.78, 1.0],
    ))
    canvas.drawRect(skia.Rect.MakeWH(W, H), p)

    # Rotating giant faint celestial architect blueprint circles in upper mid-wall!
    canvas.save(); canvas.translate(W * 0.5, H * 0.46); canvas.rotate(-t * 6.0)
    canvas.drawCircle(0, 0, 310, _dots(2.6, 14.0, "#ffd980", 95))
    canvas.drawCircle(0, 0, 230, _ink(1.8, "#ffe49c", 70))
    canvas.restore()

    # Carved Forge Stone Pillars + Hanging Brass Forge Chains
    for px in (0, W - 82):
        canvas.drawRect(skia.Rect.MakeXYWH(px, 0, 82, H * 0.82), _shade("#542814", "#291108", px, 0, px + 82, 0, 238))
        canvas.drawRect(skia.Rect.MakeXYWH(px, 0, 82, H * 0.82), _ink(2.5))
        canvas.drawLine(px + 41, 40, px + 41, H * 0.80, _dots(2.6, 12.0, "#e6b870", 185))

    for cx, ph in [(190, 0.0), (890, 1.8)]:
        sw = 5.5 * math.sin(t * 2.0 + ph)
        canvas.save(); canvas.translate(cx, 0); canvas.rotate(sw)
        canvas.drawLine(0, 0, 0, 420, _dots(6.5, 16.0, "#d49838", 205))
        canvas.drawLine(0, 0, 0, 420, _ink(2.2, "#4a240a", 180))
        canvas.restore()

    # Molten Forge Floor + Glowing Furnace Rim
    fy = H * 0.805
    canvas.drawRect(skia.Rect.MakeXYWH(0, fy - 42, W, 120), _shade("#6b361a", "#30140a", 0, fy - 42, 0, fy + 80))
    canvas.drawLine(0, fy - 42, W, fy - 42, _dots(2.6, 9.0, "#ffcf78", 210))


def draw_triguna_mandala_cosmos_set(canvas: skia.Canvas, W: int, H: int, t: float):
    """Bespoke Deep Starry Mahakaal Kaal-Chakra Cosmos with Counter-Rotating Sacred Geometry!"""
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial(
        center=(W * 0.5, H * 0.52), radius=W * 0.96,
        colors=[_c("#263580"), _c("#101b52"), _c("#040824")], positions=[0.0, 0.52, 1.0],
    ))
    canvas.drawRect(skia.Rect.MakeWH(W, H), p)

    # Colossal Counter-Rotating Sacred Kaal-Chakra (Wheel of Time) Rings in Center!
    cx, cy = W * 0.5, H * 0.54
    for r_m, spd, col, dash in [(385, 7.0, "#ffd86e", 14.0), (310, -10.5, "#9ecbff", 11.0), (235, 14.0, "#ff9e52", 9.0)]:
        canvas.save(); canvas.translate(cx, cy); canvas.rotate(t * spd)
        canvas.drawCircle(0, 0, r_m, _ink(2.2, col, 115))
        canvas.drawCircle(0, 0, r_m - 12, _dots(3.2, dash, col, 175))
        for k in range(12):
            a = (2 * math.pi * k) / 12.0
            canvas.drawLine(math.cos(a) * (r_m - 22), math.sin(a) * (r_m - 22), math.cos(a) * (r_m + 6), math.sin(a) * (r_m + 6), _ink(2.2, col, 130))
        canvas.restore()

    # Cosmic Stage Floor Band
    fy = H * 0.805
    canvas.drawRect(skia.Rect.MakeXYWH(0, fy - 36, W, 110), _shade("#1b2b66", "#080f30", 0, fy - 36, 0, fy + 74))
    canvas.drawLine(0, fy - 36, W, fy - 36, _dots(2.6, 9.0, "#ffe4a0", 215))
