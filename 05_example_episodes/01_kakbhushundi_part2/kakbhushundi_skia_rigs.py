import math
import skia

# ==============================================================================
# KAKBHUSHUNDI PART 2 — 100% BESPOKE THOLU BOMMALATA LEATHER SHADOW-PUPPET RIGS
# Pure Procedural skia-python Full-Motion Articulated Puppets, Sacred Crow,
# Garuda, Mahadev, Maa Parvati, Lomash Rishi, Guruji, Brahmin Bhakt & Sri Ram!
# ==============================================================================

def _c(hex_s: str, alpha: int = 255) -> int:
    h = hex_s.lstrip("#")
    return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


def _shade(c1: str, c2: str, x0: float, y0: float, x1: float, y1: float, alpha: int = 248):
    p = skia.Paint(AntiAlias=True, Style=skia.Paint.kFill_Style)
    p.setShader(skia.GradientShader.MakeLinear(points=[(x0, y0), (x1, y1)], colors=[_c(c1, alpha), _c(c2, alpha)]))
    return p


def _ink(w: float = 2.3, color: str = "#1c0e06", alpha: int = 235):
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


def draw_sun_halo(canvas: skia.Canvas, cx: float, cy: float, r: float = 72.0, rot_deg: float = 0.0, glow_boost: float = 1.0, tint: str = "#f7cf6a"):
    canvas.save()
    canvas.translate(cx, cy)
    p_gl = skia.Paint(AntiAlias=True)
    p_gl.setShader(skia.GradientShader.MakeRadial(
        center=(0, 0), radius=r * 1.9,
        colors=[_c("#fff0b8", int(min(220, 130 * glow_boost))), _c(tint, int(min(145, 58 * glow_boost))), _c(tint, 0)],
        positions=[0.0, 0.55, 1.0],
    ))
    canvas.drawCircle(0, 0, r * 1.9, p_gl)
    canvas.rotate(rot_deg)
    hp = skia.Path()
    for i in range(56):
        ang = (math.pi * i) / 28.0
        rr = r * 1.12 if i % 2 == 0 else r * 0.96
        if i == 0: hp.moveTo(math.cos(ang) * rr, math.sin(ang) * rr)
        else: hp.lineTo(math.cos(ang) * rr, math.sin(ang) * rr)
    hp.close()
    canvas.drawPath(hp, _shade(tint, "#b86d14", 0, -r, 0, r, 210))
    canvas.drawPath(hp, _ink(1.7, "#5a2b09", 200))
    canvas.drawCircle(0, 0, r * 0.82, skia.Paint(AntiAlias=True, Color=_c("#fae4a8", 160)))
    canvas.drawCircle(0, 0, r * 0.92, _dots(2.5, 8.0, "#fff8e0", 235))
    canvas.restore()


def draw_spiky_sun(canvas: skia.Canvas, cx: float, cy: float, r: float = 76.0, rot_deg: float = 0.0):
    canvas.save()
    canvas.translate(cx, cy)
    p_glow = skia.Paint(AntiAlias=True)
    p_glow.setShader(skia.GradientShader.MakeRadial(
        center=(0, 0), radius=r * 2.5,
        colors=[_c("#fff2c8", 105), _c("#f3d9a4", 35), _c("#f3d9a4", 0)],
        positions=[0.0, 0.48, 1.0],
    ))
    canvas.drawCircle(0, 0, r * 2.5, p_glow)
    canvas.rotate(rot_deg)
    rp = skia.Path()
    for i in range(48):
        ang = (math.pi * i) / 24.0
        rr = r * 1.24 if i % 2 == 0 else r * 0.94
        if i == 0: rp.moveTo(math.cos(ang) * rr, math.sin(ang) * rr)
        else: rp.lineTo(math.cos(ang) * rr, math.sin(ang) * rr)
    rp.close()
    canvas.drawPath(rp, _shade("#e69c3e", "#a95d1d", 0, -r, 0, r, 240))
    canvas.drawPath(rp, _ink(1.8, "#5e2a0c"))
    p_core = skia.Paint(AntiAlias=True)
    p_core.setShader(skia.GradientShader.MakeRadial(
        center=(-r * 0.14, -r * 0.14), radius=r * 0.95,
        colors=[_c("#f6ecc6"), _c("#d8a653"), _c("#b5762e")], positions=[0.0, 0.65, 1.0],
    ))
    canvas.drawCircle(0, 0, r * 0.88, p_core)
    canvas.drawCircle(0, 0, r * 0.88, _ink(2.0, "#6c3a14"))
    canvas.drawCircle(0, 0, r * 0.78, _dots(2.4, 8.0, "#fff4d2"))
    canvas.restore()


# ==============================================================================
# 1. STAR PUPPET: ARTICULATED SACRED KAKBHUSHUNDI CROW SHADOW-PUPPET!
# ==============================================================================
def draw_kakbhushundi_crow(
    canvas: skia.Canvas,
    x: float,
    y: float,
    t: float,
    facing: int = 1,
    scale: float = 1.0,
    wing_angle: float = 0.0,     # 0 = folded perched, -50..+45 = flapping flight!
    head_nod: float = 0.0,
    beak_open: float = 0.0,      # 0..1 audio-reactive speaking beak!
    body_tilt: float = 0.0,
    perched: bool = True,
    with_halo: bool = True,
    halo_boost: float = 1.0,
    draw_rods: bool = True,
    rod_bottom_y: float = 1920.0,
):
    """Full-motion articulated Tholu Bommalata sacred crow puppet (Kakbhushundi Ji)!"""
    if with_halo:
        draw_sun_halo(canvas, x + facing * 34 * scale, y - 62 * scale, r=66 * scale, rot_deg=t * 16.0, glow_boost=halo_boost)

    canvas.save()
    bob = 4.0 * math.sin(t * 2.8) if perched else 10.0 * math.sin(t * 6.5)
    canvas.translate(x, y + bob * scale)
    canvas.scale(facing * scale, scale)
    canvas.rotate(body_tilt)

    # 1) Articulated Clawed Talons (perched gripping branch or tucked in flight!)
    if perched:
        for lx in (-12, 10):
            canvas.drawLine(lx, 26, lx - 4, 62, _ink(5.2, "#3a1e08"))
            canvas.drawLine(lx, 26, lx - 4, 62, _ink(2.8, "#d99a34"))
            for tx, ty in [(lx - 18, 68), (lx + 6, 70), (lx + 18, 64)]:
                canvas.drawLine(lx - 4, 62, tx, ty, _ink(3.2, "#d99a34"))
    else:
        for lx in (-14, 4):
            canvas.drawLine(lx, 24, lx - 24, 42, _ink(4.0, "#d99a34"))

    # 2) Articulated Swept Tail Feathers (traced with white perforated dots!)
    tw = 5.0 * math.sin(t * 3.2)
    canvas.save()
    canvas.translate(-48, 12)
    canvas.rotate(tw)
    tail = skia.Path()
    tail.moveTo(0, -14); tail.lineTo(-96, 18); tail.lineTo(-88, 34); tail.lineTo(-104, 44); tail.lineTo(-76, 54); tail.lineTo(10, 14); tail.close()
    canvas.drawPath(tail, _shade("#28395e", "#0a0f1f", -104, -14, 10, 54))
    canvas.drawPath(tail, _ink(2.4, "#060812"))
    canvas.drawLine(-8, 4, -84, 34, _dots(2.2, 8.0, "#e6eef8", 215))
    canvas.drawLine(-6, -4, -84, 22, _dots(1.8, 8.5, "#9ec2f0", 180))
    canvas.restore()

    # 3) Back Wing (synchronized graceful 2.5D parallax flap when flying!)
    if not perched:
        canvas.save()
        canvas.translate(-8, -22)
        canvas.rotate(wing_angle * 0.72 - 16)
        bw = skia.Path()
        bw.moveTo(0, 0); bw.cubicTo(-45, -75, -120, -95, -158, -44); bw.lineTo(-140, -32); bw.lineTo(-148, -22)
        bw.cubicTo(-102, -14, -52, -2, 0, 14); bw.close()
        canvas.drawPath(bw, _shade("#1d2b4a", "#080c18", -158, -95, 0, 14))
        canvas.drawPath(bw, _ink(2.2))
        canvas.drawLine(-10, -10, -126, -50, _dots(2.0, 8.5, "#8db4e8", 180))
        canvas.restore()

    # 4) Sculpted Translucent Indigo-Obsidian Leather Bird Torso!
    body = skia.Path()
    body.moveTo(-58, 10)
    body.cubicTo(-46, -32, -4, -46, 36, -36)
    body.cubicTo(62, -26, 62, 16, 26, 32)
    body.cubicTo(-14, 44, -52, 34, -58, 10)
    body.close()
    canvas.drawPath(body, _shade("#2e4473", "#0b1124", -58, -46, 62, 38))
    canvas.drawPath(body, _ink(2.6, "#080b14"))
    # White perforated plumage contour & sacred rudraksha necklace on crow chest!
    canvas.drawArc(skia.Rect.MakeXYWH(-42, -28, 86, 52), 18, 145, False, _dots(2.5, 7.5, "#f5ecd4", 220))
    canvas.drawArc(skia.Rect.MakeXYWH(8, -38, 42, 34), 25, 130, False, _dots(3.2, 6.2, "#ffd970", 240))

    # 5) ARTICULATED FRONT WING WITH BRASS SHOULDER RIVET & WHITE DOTTED FEATHER ROWS!
    canvas.save()
    canvas.translate(-10, -14)
    draw_rivet(canvas, 0, 0, 5.2)
    canvas.rotate(wing_angle)
    wing = skia.Path()
    if perched:
        wing.moveTo(14, -12); wing.cubicTo(-32, -22, -84, 8, -98, 48); wing.lineTo(-82, 46); wing.lineTo(-88, 56)
        wing.cubicTo(-50, 44, -8, 28, 18, 8); wing.close()
    else:
        wing.moveTo(18, -6); wing.cubicTo(-38, -82, -118, -112, -172, -62); wing.lineTo(-152, -48); wing.lineTo(-162, -34)
        wing.cubicTo(-118, -14, -58, 12, 18, 12); wing.close()
    canvas.drawPath(wing, _shade("#39558c", "#0d162e", -160, -100, 18, 48))
    canvas.drawPath(wing, _ink(2.5, "#080b14"))
    if perched:
        canvas.drawLine(0, 2, -76, 38, _dots(2.4, 7.5, "#fff4d4", 230))
        canvas.drawLine(-8, -6, -68, 22, _dots(2.0, 8.0, "#a8cdf5", 200))
    else:
        canvas.drawLine(0, -4, -138, -56, _dots(2.6, 8.2, "#fff4d4", 230))
        canvas.drawLine(-10, -16, -118, -74, _dots(2.2, 8.5, "#a8cdf5", 205))
    canvas.restore()

    # 6) ARTICULATED WISE HEAD, SACRED TILAK, SPEAKING CURVED BEAK & TINY GOLDEN CREST!
    canvas.save()
    canvas.translate(32, -36)
    draw_rivet(canvas, 0, 0, 4.0)
    canvas.rotate(head_nod)
    # Head cranium
    canvas.drawOval(skia.Rect.MakeXYWH(-22, -46, 52, 46), _shade("#344d82", "#0c1328", -22, -46, 30, 0))
    canvas.drawOval(skia.Rect.MakeXYWH(-22, -46, 52, 46), _ink(2.4, "#080b14"))
    # Upper curved crow beak
    ub = skia.Path()
    ub.moveTo(24, -32); ub.quadTo(58, -30, 72, -14); ub.lineTo(24, -16); ub.close()
    canvas.drawPath(ub, _shade("#4a5568", "#161a24", 24, -32, 72, -14))
    canvas.drawPath(ub, _ink(2.2))
    # Articulated Lower Beak (opens dynamically with audio!)
    canvas.save()
    canvas.translate(24, -16)
    canvas.rotate(beak_open * 24.0)
    lb = skia.Path()
    lb.moveTo(0, 0); lb.lineTo(42, 4); lb.quadTo(20, 12, 0, 8); lb.close()
    canvas.drawPath(lb, _shade("#363e4d", "#12151f", 0, 0, 42, 12))
    canvas.drawPath(lb, _ink(2.0))
    canvas.restore()
    # Wise Kohl-Rimmed Eye + Sacred Vaishnava Tilak + Miniature Golden Crown!
    canvas.drawOval(skia.Rect.MakeXYWH(2, -34, 16, 12), skia.Paint(AntiAlias=True, Color=_c("#fff7e0")))
    canvas.drawCircle(11, -28, 3.8, skia.Paint(AntiAlias=True, Color=_c("#120906")))
    canvas.drawCircle(12.2, -29.2, 1.3, skia.Paint(AntiAlias=True, Color=_c("#ffffff")))
    canvas.drawOval(skia.Rect.MakeXYWH(2, -34, 16, 12), _ink(1.8))
    # Tilak on forehead
    canvas.drawLine(18, -42, 22, -32, _ink(2.5, "#fff8e0"))
    canvas.drawCircle(20, -36, 1.8, skia.Paint(AntiAlias=True, Color=_c("#d92616")))
    # Miniature golden devotee crest on crown
    cr = skia.Path(); cr.moveTo(-12, -43); cr.lineTo(14, -43); cr.lineTo(2, -64); cr.close()
    canvas.drawPath(cr, _shade("#f7ca48", "#9c5c10", -12, -64, 14, -43))
    canvas.drawPath(cr, _ink(1.8))
    canvas.drawLine(-8, -46, 10, -46, _dots(2.0, 5.0))
    canvas.restore()

    canvas.restore()

    # Live-tracking wooden control rods for the crow puppet!
    if draw_rods:
        wx = x + facing * (-32) * scale
        wy = y + (bob + 10) * scale
        hx = x + facing * 34 * scale
        hy = y + (bob - 18) * scale
        draw_control_rod(canvas, hx, hy, bottom_y=rod_bottom_y, tilt_dx=12 * facing, w=4.4)
        draw_control_rod(canvas, wx, wy, bottom_y=rod_bottom_y, tilt_dx=-16 * facing, w=4.4)


# ==============================================================================
# 2. FULL-MOTION ARTICULATED HUMAN / DEITY / SAGE / GARUDA THOLU PUPPETS!
# ==============================================================================
PALETTES = {
    "shiva": {
        "skin_hi": "#78b2cc", "skin_lo": "#3b6c88",
        "dhoti_hi": "#d48828", "dhoti_lo": "#78400c", "tiger": True,
        "sash_hi": "#b84514", "sash_lo": "#631e08",
        "hair": "shiva_jata", "beard": False, "halo": True, "halo_tint": "#8cd4ff",
        "crown": False, "garland": "snake", "saree": False,
    },
    "parvati": {
        "skin_hi": "#ecc082", "skin_lo": "#b07a42",
        "dhoti_hi": "#b8140c", "dhoti_lo": "#660704", "tiger": False,
        "sash_hi": "#d92616", "sash_lo": "#7a0c06",
        "hair": "veil", "beard": False, "halo": True, "halo_tint": "#ffcf70",
        "crown": True, "crown_hi": "#f7ca48", "crown_lo": "#9e5c10", "garland": "gold", "saree": True,
    },
    "lomash": {
        "skin_hi": "#d49862", "skin_lo": "#8f5930",
        "dhoti_hi": "#c9581a", "dhoti_lo": "#702808", "tiger": False,
        "sash_hi": "#e07b28", "sash_lo": "#82380c",
        "hair": "rishi_jata", "beard": True, "halo": True, "halo_tint": "#ffe085",
        "crown": False, "garland": "rudraksha", "saree": False,
    },
    "guruji": {
        "skin_hi": "#cfa072", "skin_lo": "#8c603c",
        "dhoti_hi": "#ede2ca", "dhoti_lo": "#b09e7e", "tiger": False,
        "sash_hi": "#d97a26", "sash_lo": "#803b0a",
        "hair": "white_jata", "beard": True, "halo": False, "halo_tint": "#ffe085",
        "crown": False, "garland": "rudraksha", "saree": False,
    },
    "brahmin": {
        "skin_hi": "#cc884a", "skin_lo": "#8a4d20",
        "dhoti_hi": "#c44d14", "dhoti_lo": "#6e2208", "tiger": False,
        "sash_hi": "#e69c36", "sash_lo": "#8c4b10",
        "hair": "shikha", "beard": False, "halo": False, "halo_tint": "#ffe085",
        "crown": False, "garland": "rudraksha", "saree": False,
    },
    "rama": {
        "skin_hi": "#5aa0c8", "skin_lo": "#2c638c",
        "dhoti_hi": "#b84514", "dhoti_lo": "#6b1f08", "tiger": False,
        "sash_hi": "#e8aa32", "sash_lo": "#8f550d",
        "hair": "rama_jata", "beard": False, "halo": True, "halo_tint": "#ffd25a",
        "crown": False, "garland": "gold", "saree": False,
    },
    "garuda": {
        "skin_hi": "#f0b438", "skin_lo": "#9e5c0e",
        "dhoti_hi": "#a81c12", "dhoti_lo": "#590a06", "tiger": False,
        "sash_hi": "#f7cf54", "sash_lo": "#a66410",
        "hair": "garuda_beak", "beard": False, "halo": False, "halo_tint": "#ffd25a",
        "crown": True, "crown_hi": "#ffe066", "crown_lo": "#a66210", "garland": "gold", "saree": False,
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


def _draw_trishul(canvas: skia.Canvas, t: float):
    """Mahadev's glowing Golden Trishul with animated fluttering crimson Damaru ribbons!"""
    canvas.drawLine(0, 125, 0, -165, _ink(9.0, "#241106"))
    canvas.drawLine(0, 125, 0, -165, _ink(5.2, "#f2c144"))
    # Outer curved prongs + sharp central trident blade
    pr = skia.Path()
    pr.moveTo(-34, -225); pr.cubicTo(-44, -172, -16, -152, 0, -155)
    pr.cubicTo(16, -152, 44, -172, 34, -225)
    canvas.drawPath(pr, _ink(9.5, "#241106"))
    canvas.drawPath(pr, _ink(5.8, "#ffd45e"))
    sp = skia.Path()
    sp.moveTo(-10, -162); sp.lineTo(0, -252); sp.lineTo(10, -162); sp.close()
    canvas.drawPath(sp, _shade("#ffe88a", "#b06810", -10, -252, 10, -162))
    canvas.drawPath(sp, _ink(2.0))
    # Hourglass Damaru tied below trident + fluttering tassel!
    dm = skia.Path()
    dm.moveTo(-22, -124); dm.lineTo(22, -108); dm.lineTo(22, -124); dm.lineTo(-22, -108); dm.close()
    canvas.drawPath(dm, _shade("#a82214", "#5c0c06", -22, -124, 22, -108))
    canvas.drawPath(dm, _ink(1.8))
    sw = 8 * math.sin(t * 5.2)
    canvas.drawLine(0, -116, -24 + sw, -92, _ink(2.4, "#f2bf42"))


def _draw_manuscript(canvas: skia.Canvas):
    """Sacred glowing palm-leaf Ramcharitmanas manuscript (Tadapatra)."""
    p_g = skia.Paint(AntiAlias=True)
    p_g.setShader(skia.GradientShader.MakeRadial(center=(10, 6), radius=48, colors=[_c("#fff3ba", 175), _c("#f5b842", 0)], positions=[0.0, 1.0]))
    canvas.drawCircle(10, 6, 48, p_g)
    canvas.drawRoundRect(skia.Rect.MakeXYWH(-24, -10, 68, 28), 4, 4, _shade("#f7e3ab", "#b88236", -24, -10, 44, 18))
    canvas.drawRoundRect(skia.Rect.MakeXYWH(-24, -10, 68, 28), 4, 4, _ink(2.0))
    canvas.drawLine(-16, 0, 36, 0, _dots(2.0, 5.5, "#6b2410", 220))
    canvas.drawLine(-16, 9, 36, 9, _dots(2.0, 5.5, "#6b2410", 220))


def _draw_head(canvas: skia.Canvas, pal: dict, t: float, blink: bool):
    """Strict side-profile backlit Tholu Bommalata head with bespoke hair/crown/beard/beak."""
    is_garuda = (pal["hair"] == "garuda_beak")
    # Back hair / veil
    if pal["hair"] == "veil":
        vl = skia.Path()
        vl.moveTo(-6, -54); vl.cubicTo(-46, -42, -52, 24, -44, 88); vl.lineTo(-14, 72); vl.lineTo(-12, -18); vl.close()
        canvas.drawPath(vl, _shade("#c91e14", "#6e0a06", -50, -54, -6, 88))
        canvas.drawPath(vl, _ink(2.2))
        canvas.drawLine(-40, -28, -38, 74, _dots(2.2, 7.5))
    elif pal["hair"] == "shikha":
        # Traditional Brahmin Shikha top-knot!
        sh = skia.Path()
        sh.moveTo(-16, -42); sh.quadTo(-46, -54, -42, -20); sh.quadTo(-32, -8, -16, -24); sh.close()
        canvas.drawPath(sh, skia.Paint(AntiAlias=True, Color=_c("#1a0f0a")))
        canvas.drawPath(sh, _ink(1.8))
    else:
        hc = "#e8e2d4" if pal["hair"] == "white_jata" else ("#3d2414" if pal["hair"] == "rishi_jata" else "#1a100c")
        bk = skia.Path()
        bk.moveTo(-10, -46); bk.cubicTo(-44, -40, -44, -2, -32, 18); bk.quadTo(-18, 20, -14, 4); bk.close()
        canvas.drawPath(bk, skia.Paint(AntiAlias=True, Color=_c(hc)))
        canvas.drawPath(bk, _ink(1.9))

    # Strict side-profile face
    face = skia.Path()
    if is_garuda:
        face.moveTo(-16, -44); face.quadTo(18, -44, 24, -22)
        face.quadTo(46, -16, 48, 2)   # curved divine eagle beak!
        face.lineTo(26, 2); face.quadTo(26, 18, 12, 20); face.quadTo(-6, 20, -18, 6); face.close()
    else:
        face.moveTo(-16, -46); face.quadTo(16, -46, 23, -28)
        face.lineTo(34, -8); face.lineTo(25, -4)
        face.quadTo(30, 3, 25, 8); face.quadTo(26, 17, 15, 20); face.quadTo(-6, 22, -18, 6); face.close()
    canvas.drawPath(face, _shade(pal["skin_hi"], pal["skin_lo"], -18, -46, 44, 22))
    canvas.drawPath(face, _ink(2.2))

    if not is_garuda:
        canvas.drawLine(19, 4, 25, 4, _ink(1.9, "#7a1d14", 205))
    if pal["saree"]:
        # Delicate golden nose ring (Nath) for Maa Parvati!
        canvas.drawCircle(30, -4, 4.5, _ink(1.6, "#f7ca48"))

    # Flowing white dotted sage beard (Lomash Rishi & Guruji!)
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

    # Forehead Tilak / Shiva Third Eye + Tripundra!
    if pal["hair"] == "shiva_jata":
        for ty in (-33, -29, -25):
            canvas.drawLine(14, ty, 24, ty, _ink(1.8, "#fff8e8"))
        canvas.drawOval(skia.Rect.MakeXYWH(20, -34, 5, 11), skia.Paint(AntiAlias=True, Color=_c("#d92414")))
    else:
        canvas.drawLine(21, -33, 24, -22, _ink(2.5, "#fff8e4"))
        canvas.drawCircle(23, -26, 2.0, skia.Paint(AntiAlias=True, Color=_c("#c92214")))

    # Ear & golden Kundala
    canvas.drawOval(skia.Rect.MakeXYWH(-14, -18, 10, 18), _shade(pal["skin_hi"], pal["skin_lo"], -14, -18, -4, 0))
    canvas.drawOval(skia.Rect.MakeXYWH(-14, -18, 10, 18), _ink(1.7))
    canvas.drawCircle(-9, 5, 5.8, _ink(2.6, "#f5be3d"))

    # Headwear: Shiva Jata + Crescent Moon & Ganga | Rishi Jata | Rama Jata-Mukut | Gold Crown!
    if pal["hair"] in ("shiva_jata", "rishi_jata", "white_jata", "rama_jata"):
        jc = "#e8e2d4" if pal["hair"] == "white_jata" else ("#4a2812" if pal["hair"] == "rishi_jata" else "#1b100c")
        jt = skia.Path()
        jt.moveTo(-22, -40); jt.lineTo(22, -40); jt.cubicTo(20, -68, 12, -88, 0, -96)
        jt.cubicTo(-14, -88, -22, -68, -22, -40); jt.close()
        canvas.drawPath(jt, skia.Paint(AntiAlias=True, Color=_c(jc)))
        canvas.drawPath(jt, _ink(2.2))
        canvas.drawLine(-16, -52, 16, -52, _dots(2.4, 5.8, "#f5d47a" if pal["hair"] == "rama_jata" else "#f0e8d8"))
        if pal["hair"] == "shiva_jata":
            # Glowing Silver Crescent Moon on Mahadev's Jata!
            canvas.drawArc(skia.Rect.MakeXYWH(2, -78, 22, 22), 20, 210, False, _ink(4.2, "#eef8ff"))
            # Flowing silver-blue Ganga stream arching out!
            gw = 4 * math.sin(t * 4.0)
            gp = skia.Path(); gp.moveTo(0, -94); gp.quadTo(-26, -118 + gw, -52, -76)
            canvas.drawPath(gp, _ink(3.5, "#a6e0ff", 210))
            canvas.drawPath(gp, _dots(2.2, 6.5, "#ffffff", 230))
    elif pal["crown"]:
        cr = skia.Path()
        cr.moveTo(-22, -40); cr.lineTo(24, -40); cr.lineTo(14, -76); cr.lineTo(0, -100); cr.lineTo(-14, -76); cr.close()
        canvas.drawPath(cr, _shade(pal["crown_hi"], pal["crown_lo"], -22, -100, 24, -40))
        canvas.drawPath(cr, _ink(2.2))
        canvas.drawLine(-18, -44, 18, -44, _dots(2.2, 6.0))
        canvas.drawCircle(10, -48, 4.6, skia.Paint(AntiAlias=True, Color=_c("#c91e14")))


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
    prop: str = "none",          # none | trishul | manuscript | bow | mala
    seated: bool = False,
    kneeling: bool = False,
    garuda_wings: bool = False,
    wing_flap: float = 0.0,
    draw_rods: bool = True,
    rod_bottom_y: float = 1920.0,
    halo_boost: float = 1.0,
):
    pal = PALETTES[role]
    breath = 3.0 * math.sin(t * 2.3 + x * 0.01)
    pelvis_off = -58.0 if seated else (-60.0 if kneeling else -176.0)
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
        draw_sun_halo(canvas, w_head[0], w_head[1] - 26 * scale, r=76 * scale, rot_deg=t * 14.0, glow_boost=halo_boost, tint=pal["halo_tint"])

    canvas.save()
    canvas.translate(pelvis_x, pelvis_y)
    canvas.scale(facing * scale, scale)

    # Massive Articulated Feathered Eagle Wings for Garuda Puppet!
    if garuda_wings:
        for side_m, ang_off, c_w in [(-1, -18 - wing_flap, "#e0c8a8"), (1, 10 + wing_flap * 0.85, "#fff2d8")]:
            canvas.save()
            canvas.translate(-22, -104)
            canvas.rotate(ang_off)
            wg = skia.Path()
            wg.moveTo(0, 0); wg.cubicTo(-82, -98, -192, -112, -242, -36)
            wg.lineTo(-214, -22); wg.lineTo(-232, -8); wg.lineTo(-198, 2); wg.lineTo(-210, 14)
            wg.cubicTo(-155, 18, -84, 26, 0, 22); wg.close()
            canvas.drawPath(wg, _shade(c_w, "#b8381c", -242, -110, 0, 24))
            canvas.drawPath(wg, _ink(2.4))
            canvas.drawLine(-14, -8, -198, -36, _dots(2.6, 8.5, "#fff8e4", 225))
            canvas.drawLine(-20, 4, -172, -6, _dots(2.1, 9.0, "#ffd980", 205))
            canvas.restore()

    # Legs (Standing / Seated Padmasana / Kneeling Devotion!)
    if seated:
        # Crossed Padmasana legs wrapped in dhoti/tiger skin!
        pad = skia.Path()
        pad.moveTo(-64, 52); pad.cubicTo(-78, 12, -32, -8, 0, -6); pad.cubicTo(36, -8, 82, 12, 68, 52)
        pad.quadTo(0, 68, -64, 52); pad.close()
        canvas.drawPath(pad, _shade(pal["dhoti_hi"], pal["dhoti_lo"], -70, -8, 70, 66))
        canvas.drawPath(pad, _ink(2.4))
        canvas.drawLine(-54, 44, 56, 44, _dots(2.6, 7.5))
    elif kneeling:
        kn = skia.Path()
        kn.moveTo(-26, -8); kn.lineTo(28, -8); kn.lineTo(44, 52); kn.lineTo(-56, 62); kn.lineTo(-42, 18); kn.close()
        canvas.drawPath(kn, _shade(pal["dhoti_hi"], pal["dhoti_lo"], -56, -8, 44, 62))
        canvas.drawPath(kn, _ink(2.4))
        canvas.drawLine(-44, 52, 34, 46, _dots(2.5, 7.5))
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
            # Bare puppet foot
            ft = skia.Path(); ft.moveTo(-8, 0); ft.lineTo(8, 0); ft.quadTo(26, 9, 32, 17); ft.lineTo(-10, 17); ft.close()
            canvas.drawPath(ft, _shade(c1, pal["skin_lo"], -10, 0, 32, 17))
            canvas.drawPath(ft, _ink(2.0))
            canvas.restore()

        # Pleated Dhoti / Saree Skirt
        sk_len = 148 if pal["saree"] else 116
        dh = skia.Path()
        dh.moveTo(-26, -12); dh.lineTo(26, -12); dh.quadTo(38, sk_len * 0.45, 34, sk_len); dh.lineTo(-32, sk_len); dh.quadTo(-38, sk_len * 0.45, -26, -12); dh.close()
        canvas.drawPath(dh, _shade(pal["dhoti_hi"], pal["dhoti_lo"], -36, -12, 36, sk_len))
        canvas.drawPath(dh, _ink(2.4))
        canvas.drawLine(-28, sk_len - 8, 28, sk_len - 8, _dots(2.6, 7.2))
        if pal["tiger"]:
            # Tiger-skin stripes for Mahadev!
            for sy in (14, 42, 72):
                canvas.drawLine(-24, sy, 22, sy + 10, _ink(3.2, "#3a1606", 190))

    # Back Arm
    canvas.save(); canvas.rotate(torso_tilt)
    canvas.save(); canvas.translate(-8, -112); canvas.rotate(-sh_back)
    _draw_limb(canvas, 74, 24, 19, pal["skin_lo"], pal["skin_lo"])
    canvas.translate(0, 74); draw_rivet(canvas, 0, 0, 4.0); canvas.rotate(-el_back)
    _draw_limb(canvas, 66, 19, 14, pal["skin_lo"], pal["skin_lo"], bracelet=True)
    canvas.translate(0, 66)
    if prop == "trishul":
        canvas.save(); canvas.rotate(sh_back + el_back - torso_tilt); _draw_trishul(canvas, t); canvas.restore()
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

    # Sacred Necklaces / Vasuki Cobra / Rudraksha Mala / Sacred Janeu Thread
    if pal["garland"] == "snake":
        # Coiled Vasuki serpent around Mahadev's neck!
        sn = skia.Path(); sn.moveTo(-18, -118); sn.quadTo(8, -102, 26, -116); sn.quadTo(38, -126, 30, -138)
        canvas.drawPath(sn, _ink(7.5, "#1b3022")); canvas.drawPath(sn, _ink(4.5, "#4c7d52"))
        canvas.drawPath(sn, _dots(2.0, 6.0, "#d8f2c2"))
    elif pal["garland"] == "rudraksha":
        canvas.drawArc(skia.Rect.MakeXYWH(-22, -124, 52, 54), 14, 152, False, _dots(5.2, 9.0, "#753612", 240))
        # Sacred white Janeu thread diagonal across chest
        canvas.drawLine(-16, -118, 22, -18, _ink(2.6, "#fff5de", 220))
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

    # Front Arm + Optional Prop (Manuscript / Kodanda Bow!)
    canvas.save(); canvas.translate(6, -112); draw_rivet(canvas, 0, 0, 4.8); canvas.rotate(-sh_front)
    _draw_limb(canvas, 74, 25, 20, pal["skin_hi"], pal["skin_lo"])
    canvas.translate(0, 74); draw_rivet(canvas, 0, 0, 4.2); canvas.rotate(-el_front)
    _draw_limb(canvas, 66, 20, 14, pal["skin_hi"], pal["skin_lo"], bracelet=True)
    canvas.translate(0, 66)
    if prop == "manuscript":
        canvas.save(); canvas.rotate(sh_front + el_front - torso_tilt); _draw_manuscript(canvas); canvas.restore()
    elif prop == "bow":
        canvas.save(); canvas.rotate(sh_front + el_front - torso_tilt)
        bw = skia.Path(); bw.moveTo(-10, -88); bw.cubicTo(30, -52, 20, -18, 14, 0); bw.cubicTo(20, 18, 30, 52, -10, 88)
        canvas.drawPath(bw, _ink(8.5, "#2b1508")); canvas.drawPath(bw, _ink(5.2, "#f5c446"))
        canvas.drawLine(-10, -88, -10, 88, _ink(1.8, "#f7eed8"))
        canvas.restore()
    _draw_hand(canvas, pal["skin_hi"], pal["skin_lo"], hand_front_gesture)
    canvas.restore()

    canvas.restore(); canvas.restore()

    if draw_rods:
        draw_control_rod(canvas, w_hf[0], w_hf[1], bottom_y=rod_bottom_y, tilt_dx=14 * facing)
        draw_control_rod(canvas, w_hb[0], w_hb[1], bottom_y=rod_bottom_y, tilt_dx=-16 * facing)

    return {"hand_front": w_hf, "hand_back": w_hb, "head": w_head}


# ==============================================================================
# 3. BESPOKE KAKBHUSHUNDI PART 2 ENVIRONMENTS (ZERO RECYCLED SETS!)
# ==============================================================================
def draw_shiva_temple_interior(canvas: skia.Canvas, W: int, H: int, t: float, wrath_glow: float = 0.0):
    """Bespoke Ancient Carved Backlit Shiva Temple with Swaying Brass Bells & Glowing Shivalinga!"""
    # Warm backlit sandstone sanctum glow (shifts fiery crimson when Mahadev is wrathful!)
    p = skia.Paint(AntiAlias=True)
    if wrath_glow > 0.05:
        p.setShader(skia.GradientShader.MakeRadial(
            center=(W * 0.5, H * 0.52), radius=W * 0.85,
            colors=[_c("#ffe09e"), _c("#d66024"), _c("#59180c")], positions=[0.0, 0.52, 1.0],
        ))
    else:
        p.setShader(skia.GradientShader.MakeRadial(
            center=(W * 0.5, H * 0.50), radius=W * 0.85,
            colors=[_c("#fae2a8"), _c("#c98842"), _c("#6b3c1c")], positions=[0.0, 0.55, 1.0],
        ))
    canvas.drawRect(skia.Rect.MakeWH(W, H), p)

    # Carved Temple Archway & Fluted Pillars Framing Left & Right
    for px in (0, W - 92):
        canvas.drawRect(skia.Rect.MakeXYWH(px, 0, 92, H * 0.82), _shade("#6b3b1c", "#3b1e0c", px, 0, px + 92, 0, 235))
        canvas.drawRect(skia.Rect.MakeXYWH(px, 0, 92, H * 0.82), _ink(2.6))
        canvas.drawLine(px + 46, 40, px + 46, H * 0.80, _dots(2.6, 12.0, "#e6c48a", 195))

    # Scalloped Temple Arch Top Canopy + Carved Brass Torana Border (above lyric text safe zone!)
    arch = skia.Path()
    arch.moveTo(0, 0); arch.lineTo(W, 0); arch.lineTo(W, 210)
    arch.quadTo(W * 0.5, 95, 0, 210); arch.close()
    canvas.drawPath(arch, _shade("#542c14", "#2e1508", 0, 0, 0, 210, 235))
    canvas.drawPath(arch, _ink(2.6))
    ar_d = skia.Path(); ar_d.moveTo(18, 194); ar_d.quadTo(W * 0.5, 84, W - 18, 194)
    canvas.drawPath(ar_d, _dots(3.2, 13.0, "#f5cc78", 205))

    # 2 LIVE SWAYING HANGING BRASS TEMPLE BELLS!
    for bx, ph in [(205, 0.0), (875, 1.6)]:
        sw = 7.5 * math.sin(t * 2.2 + ph) + 12.0 * wrath_glow * math.sin(t * 8.0 + ph)
        canvas.save(); canvas.translate(bx, 145); canvas.rotate(sw)
        canvas.drawLine(0, 0, 0, 225, _ink(3.8, "#d49832"))
        bl = skia.Path()
        bl.moveTo(-14, 225); bl.cubicTo(-26, 255, -36, 282, -40, 294); bl.lineTo(40, 294)
        bl.cubicTo(36, 282, 26, 255, 14, 225); bl.close()
        canvas.drawPath(bl, _shade("#f7c848", "#8f4e0e", -40, 225, 40, 294))
        canvas.drawPath(bl, _ink(2.2))
        canvas.drawLine(-32, 286, 32, 286, _dots(2.2, 6.2))
        canvas.drawCircle(0, 302, 7.5, skia.Paint(AntiAlias=True, Color=_c("#f0b83a")))
        canvas.restore()

    # Stone Temple Floor + Sacred Glowing Shivalinga on Pedestal!
    fy = H * 0.805
    canvas.drawRect(skia.Rect.MakeXYWH(0, fy - 42, W, 120), _shade("#7a4a24", "#3d210e", 0, fy - 42, 0, fy + 80))
    canvas.drawLine(0, fy - 42, W, fy - 42, _dots(2.5, 9.0, "#f2dbb0", 205))

    # Glowing Shivalinga at Center-Right (or Center)
    lx, ly = 540, fy - 42
    p_lg = skia.Paint(AntiAlias=True)
    p_lg.setShader(skia.GradientShader.MakeRadial(
        center=(lx, ly - 105), radius=165,
        colors=[_c("#fff0b5", int(140 + 80 * wrath_glow)), _c("#ff8824", 0)], positions=[0.0, 1.0],
    ))
    canvas.drawCircle(lx, ly - 105, 165, p_lg)
    # Yoni base pedestal
    yn = skia.Path(); yn.moveTo(lx - 96, ly); yn.lineTo(lx - 78, ly - 44); yn.lineTo(lx + 110, ly - 44); yn.lineTo(lx + 88, ly); yn.close()
    canvas.drawPath(yn, _shade("#54463d", "#241d1a", lx - 96, ly - 44, lx + 110, ly))
    canvas.drawPath(yn, _ink(2.4))
    canvas.drawLine(lx - 70, ly - 22, lx + 82, ly - 22, _dots(2.2, 7.5))
    # Smooth black-stone Lingam + Tripundra + Belpatra!
    canvas.drawRoundRect(skia.Rect.MakeXYWH(lx - 38, ly - 154, 76, 114), 38, 38, _shade("#3d424f", "#14161f", lx - 38, ly - 154, lx + 38, ly - 40))
    canvas.drawRoundRect(skia.Rect.MakeXYWH(lx - 38, ly - 154, 76, 114), 38, 38, _ink(2.5))
    for ty in (-118, -108, -98):
        canvas.drawLine(lx - 24, ly + ty, lx + 24, ly + ty, _ink(2.4, "#fff8e8"))
    canvas.drawCircle(lx, ly - 108, 4.5, skia.Paint(AntiAlias=True, Color=_c("#d92414")))
    # Sacred flickering brass diya & gentle rising incense wisp beside Shivalinga!
    dx, dy = lx - 122, ly - 2
    d_glow = skia.Paint(AntiAlias=True)
    d_glow.setShader(skia.GradientShader.MakeRadial(center=(dx, dy - 22), radius=52, colors=[_c("#ffe89c", 145), _c("#ff8824", 0)], positions=[0.0, 1.0]))
    canvas.drawCircle(dx, dy - 22, 52, d_glow)
    dp = skia.Path(); dp.moveTo(dx - 20, dy - 12); dp.quadTo(dx, dy + 4, dx + 20, dy - 12); dp.close()
    canvas.drawPath(dp, _shade("#d99a32", "#6e380c", dx - 20, dy - 12, dx + 20, dy + 4)); canvas.drawPath(dp, _ink(1.6))
    fl = 3.0 * math.sin(t * 10.5)
    flp = skia.Path(); flp.moveTo(dx - 5, dy - 12); flp.quadTo(dx + fl, dy - 38, dx + 5, dy - 12); flp.close()
    canvas.drawPath(flp, _shade("#fff8d4", "#ff6a18", dx, dy - 38, dx, dy - 12))
    # Drifting incense wisp rising softly
    inc = skia.Path(); inc.moveTo(lx + 115, ly - 10)
    inc.cubicTo(lx + 135 + 14 * math.sin(t * 1.8), ly - 95, lx + 92 + 16 * math.cos(t * 1.5), ly - 185, lx + 122 + 12 * math.sin(t * 1.2), ly - 275)
    canvas.drawPath(inc, _ink(2.6, "#fff2d4", 75))


def draw_neelgiri_banyan_set(canvas: skia.Canvas, W: int, H: int, t: float, horizon_y: float = 0.565, cosmic: bool = False):
    """Bespoke Mount Neelgiri Sacred Banyan Tree (Kalpavriksha) Over Riverbank for Live Cosmic Reflection!"""
    hy = int(H * horizon_y)
    # Backlit sunset OR cosmic indigo sky
    p = skia.Paint(AntiAlias=True)
    if cosmic:
        p.setShader(skia.GradientShader.MakeLinear(points=[(0, 0), (0, hy + 80)], colors=[_c("#040929"), _c("#0e1c5e"), _c("#22388c")], positions=[0.0, 0.45, 1.0]))
    else:
        p.setShader(skia.GradientShader.MakeLinear(points=[(0, 0), (0, hy + 60)], colors=[_c("#9b6230"), _c("#cf8e46"), _c("#f5dfa8")], positions=[0.0, 0.40, 1.0]))
    canvas.drawRect(skia.Rect.MakeWH(W, H), p)

    if not cosmic:
        draw_spiky_sun(canvas, 845, 390, r=76, rot_deg=t * 7.5)
    else:
        p_neb = skia.Paint(AntiAlias=True)
        p_neb.setShader(skia.GradientShader.MakeRadial(center=(W * 0.85, H * 0.40), radius=W * 0.55, colors=[_c("#ffdfa0", 120), _c("#101b55", 0)], positions=[0.0, 1.0]))
        canvas.drawRect(skia.Rect.MakeWH(W, H), p_neb)

    # Distant Sacred Neelgiri Mountain Peaks!
    mt = skia.Path()
    mt.moveTo(0, hy); mt.lineTo(0, hy - 70); mt.lineTo(220, hy - 195); mt.lineTo(440, hy - 85)
    mt.lineTo(690, hy - 220); mt.lineTo(940, hy - 115); mt.lineTo(W, hy - 145); mt.lineTo(W, hy); mt.close()
    canvas.drawPath(mt, _shade("#283978" if cosmic else "#7a4c28", "#101a45" if cosmic else "#4a2a12", 0, hy - 220, 0, hy, 205))

    # Sprawling Sacred Kalpavriksha Banyan Tree on Left-Center with Hanging Dotted Aerial Roots!
    sway = 4.0 * math.sin(t * 1.4)
    trunk = skia.Path()
    trunk.moveTo(115, hy - 10); trunk.cubicTo(145, hy - 150, 130, hy - 270, 95, hy - 385)
    trunk.lineTo(175, hy - 385); trunk.cubicTo(185, hy - 295, 315, hy - 290, 445, hy - 310)  # horizontal perch bough!
    trunk.lineTo(445, hy - 276); trunk.cubicTo(315, hy - 255, 225, hy - 235, 228, hy - 10); trunk.close()
    canvas.drawPath(trunk, _shade("#633418", "#2d1408", 95, hy - 385, 445, hy))
    canvas.drawPath(trunk, _ink(2.5))
    # Hanging Banyan Aerial Roots swaying softly!
    for rx, ry0, rlen in [(255, hy - 265, 195), (335, hy - 272, 165), (410, hy - 278, 135)]:
        rp = skia.Path(); rp.moveTo(rx, ry0); rp.quadTo(rx + sway * 1.8, ry0 + rlen * 0.5, rx + sway, ry0 + rlen)
        canvas.drawPath(rp, _ink(3.6, "#4a2410")); canvas.drawPath(rp, _dots(1.8, 10.0, "#d9ba86", 170))

    # Layered Dotted Banyan Foliage Lobes (keeping center-top clean for lyrics!)
    c1, c2 = ("#1a3832", "#0b1c1f") if cosmic else ("#326328", "#1c3d18")
    for lx, ly, rx, ry in [(115, hy - 420, 185, 96), (295, hy - 435, 175, 88), (445, hy - 385, 145, 72)]:
        rect = skia.Rect.MakeXYWH(lx - rx + sway, ly - ry, rx * 2, ry * 2)
        canvas.drawOval(rect, _shade(c1, c2, lx - rx, ly - ry, lx + rx, ly + ry, 235))
        canvas.drawOval(rect, _ink(2.2, "#102412"))
        canvas.drawOval(skia.Rect.MakeXYWH(lx - rx + 10 + sway, ly - ry + 10, rx * 2 - 20, ry * 2 - 20), _dots(2.2, 8.5, "#d8efc2", 200))

    # Golden Riverbank Strip + Calm Dark Water Below `hy`
    canvas.drawRect(skia.Rect.MakeXYWH(0, hy - 22, W, 24), _shade("#28396e" if cosmic else "#b57636", "#101a3d" if cosmic else "#754016", 0, hy - 22, 0, hy))
    canvas.drawLine(0, hy - 20, W, hy - 20, _dots(2.2, 8.5, "#f5e3ba", 200))
    canvas.drawRect(skia.Rect.MakeXYWH(0, hy, W, H - hy), _shade("#122452", "#050b2b", 0, hy, 0, H))

    return (355.0, float(hy - 306))  # exact perch coordinate on Banyan branch!


def draw_sumeru_ashram_set(canvas: skia.Canvas, W: int, H: int, t: float, mode: str = "sunset", with_sun: bool = True):
    """Bespoke Mount Sumeru Golden Himalayan Peaks & Lomash Rishi Thatched Kutiya Ashram!"""
    hy = int(H * 0.65)
    p = skia.Paint(AntiAlias=True)
    if mode == "dusk_storm":
        p.setShader(skia.GradientShader.MakeLinear(points=[(0, 0), (0, hy + 80)], colors=[_c("#472038"), _c("#8a3c42"), _c("#d67c40"), _c("#f5c470")], positions=[0.0, 0.36, 0.72, 1.0]))
    else:
        p.setShader(skia.GradientShader.MakeLinear(points=[(0, 0), (0, hy + 80)], colors=[_c("#9c6432"), _c("#d4964a"), _c("#f7e2aa")], positions=[0.0, 0.45, 1.0]))
    canvas.drawRect(skia.Rect.MakeWH(W, H), p)
    if with_sun:
        draw_spiky_sun(canvas, 845, 425, r=72, rot_deg=t * 7.0)

    # Soft stylized folk-art drifting golden mountain clouds (below subtitle safe zone!)
    c_col = "#e8a878" if mode == "dusk_storm" else "#fae6b4"
    for cx0, cy0, rx, ry, spd in [(190, 560, 125, 22, 8.0), (660, 615, 145, 24, 6.0)]:
        cx = (cx0 + t * spd) % (W + 260) - 130
        canvas.drawOval(skia.Rect.MakeXYWH(cx - rx, cy0 - ry, rx * 2, ry * 2), skia.Paint(AntiAlias=True, Color=_c(c_col, 55)))

    # Golden Himalayan Peaks of Mount Sumeru (with luminous white dotted snow ridges!)
    peaks = skia.Path()
    peaks.moveTo(0, hy + 20); peaks.lineTo(145, hy - 205); peaks.lineTo(315, hy - 70)
    peaks.lineTo(540, hy - 265); peaks.lineTo(765, hy - 95); peaks.lineTo(945, hy - 225); peaks.lineTo(W, hy - 80); peaks.lineTo(W, hy + 20); peaks.close()
    canvas.drawPath(peaks, _shade("#b57c3a", "#693e18", 0, hy - 265, 0, hy, 225))
    canvas.drawPath(peaks, _ink(2.0, "#4f2a0e", 175))
    # Golden snow cap highlights
    for px, py in [(145, hy - 205), (540, hy - 265), (945, hy - 225)]:
        cap = skia.Path(); cap.moveTo(px, py); cap.lineTo(px - 44, py + 62); cap.lineTo(px, py + 44); cap.lineTo(px + 44, py + 62); cap.close()
        canvas.drawPath(cap, skia.Paint(AntiAlias=True, Color=_c("#fff2cc", 170)))

    # Traditional Folk-Art Thatched Hermitage Hut (Kutiya) on Far Left (matching 13_generated_example_shabari.jpg!)
    hx0, hy0 = 0, hy - 185
    canvas.drawRect(skia.Rect.MakeXYWH(hx0, hy0 + 85, 295, 260), _shade("#b88852", "#754d24", hx0, hy0 + 85, hx0 + 295, hy0 + 345))
    canvas.drawRect(skia.Rect.MakeXYWH(hx0, hy0 + 85, 295, 260), _ink(2.4))
    # Dark doorway framed in white Madhubani dots
    canvas.drawRect(skia.Rect.MakeXYWH(32, hy0 + 165, 112, 180), skia.Paint(AntiAlias=True, Color=_c("#30180a")))
    canvas.drawRect(skia.Rect.MakeXYWH(24, hy0 + 157, 128, 188), _dots(2.5, 7.5))
    # Sloped thatched straw roof
    rf = skia.Path(); rf.moveTo(-20, hy0 + 105); rf.lineTo(20, hy0); rf.lineTo(255, hy0); rf.lineTo(355, hy0 + 115); rf.close()
    canvas.drawPath(rf, _shade("#c99442", "#6e4314", 0, hy0, 355, hy0 + 115))
    canvas.drawPath(rf, _ink(2.6))
    canvas.drawLine(0, hy0 + 96, 332, hy0 + 104, _dots(2.5, 8.0))

    # Sacred Green Grass Band & Ashram Courtyard Earth!
    canvas.drawRect(skia.Rect.MakeXYWH(0, hy, W, 62), _shade("#547038", "#354a22", 0, hy, 0, hy + 62))
    canvas.drawLine(0, hy + 18, W, hy + 18, _dots(2.4, 9.0))
    canvas.drawRect(skia.Rect.MakeXYWH(0, hy + 56, W, H - hy), _shade("#945526", "#4d230c", 0, hy + 56, 0, H * 0.85))

    # Flickering Sacred Havan Fire Pit with warm radial firelight glow & 2-tongue sacred flame!
    fx, fy = 535, H * 0.790
    fg = skia.Paint(AntiAlias=True)
    fg.setShader(skia.GradientShader.MakeRadial(center=(fx, fy - 52), radius=125, colors=[_c("#ffe288", 130), _c("#ff6a18", 0)], positions=[0.0, 1.0]))
    canvas.drawCircle(fx, fy - 52, 125, fg)
    canvas.drawRect(skia.Rect.MakeXYWH(fx - 52, fy - 24, 104, 28), _shade("#7d3816", "#3d1808", fx - 52, fy - 24, fx + 52, fy + 4))
    canvas.drawRect(skia.Rect.MakeXYWH(fx - 52, fy - 24, 104, 28), _ink(2.0))
    canvas.drawLine(fx - 44, fy - 10, fx + 44, fy - 10, _dots(2.2, 7.0, "#f5d490", 200))
    fl = 10 * math.sin(t * 11.0)
    fp = skia.Path(); fp.moveTo(fx - 30, fy - 24); fp.quadTo(fx - 12 + fl, fy - 82, fx + fl * 0.5, fy - 112); fp.quadTo(fx + 20, fy - 72, fx + 30, fy - 24); fp.close()
    canvas.drawPath(fp, _shade("#ffeb8a", "#e63b0e", fx, fy - 112, fx, fy - 24))
    fp2 = skia.Path(); fp2.moveTo(fx - 14, fy - 24); fp2.quadTo(fx - 4 - fl * 0.4, fy - 58, fx + fl * 0.3, fy - 76); fp2.quadTo(fx + 10, fy - 54, fx + 14, fy - 24); fp2.close()
    canvas.drawPath(fp2, _shade("#fffbe0", "#ffb830", fx, fy - 76, fx, fy - 24))
