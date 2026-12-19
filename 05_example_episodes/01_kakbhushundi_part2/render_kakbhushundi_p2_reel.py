import os
import sys
import math
import time
import random
import shutil
import tempfile
import subprocess
from pathlib import Path

import numpy as np
import cv2
import skia
from PIL import Image

PROJECT_DIR = Path.home() / ".gemini" / "antigravity" / "scratch" / "kakbhushundi_p2"
ARTIFACT_DIR = Path.home() / ".gemini" / "antigravity" / "brain" / "YOUR_BRAIN_SESSION_ID"
PUPPET_SKILL = Path.home() / ".gemini" / "config" / "skills" / "puppet-bhajan-reel"
KATHA_SKILL = Path.home() / ".gemini" / "config" / "skills" / "kathamotion-animator" / "scripts"

sys.path.insert(0, str(PROJECT_DIR))
sys.path.insert(0, str(PUPPET_SKILL / "scripts"))
sys.path.insert(0, str(KATHA_SKILL))

import kakbhushundi_skia_rigs as rig
import compose_puppet_reel as cpr
import skeletal_camera_engine as sce

W, H = 1080, 1920
FPS = 30
DURATION = 77.25
TOTAL_FRAMES = int(round(DURATION * FPS))  # 2,318 true animated frames @ 30 FPS!

AUDIO_WAV = PROJECT_DIR / "mixed_kakbhushundi_p2_audio.wav"
VO_WAV = PROJECT_DIR / "vo_kakbhushundi_p2.wav"
OUT_MP4 = Path("./output/kakbhushundi_part2_FULL_MOTION_PUPPET_reel.mp4")
OUT_ARTIFACT_MP4 = ARTIFACT_DIR / "kakbhushundi_part2_full_motion_puppet_reel.mp4"

# Millisecond-aligned Shuddh Devanagari Subtitles (from Faster-Whisper on vo_kakbhushundi_p2.wav)
LYRICS = [
    {"start": 0.00,  "end": 3.05,  "text": "जिस कौवे ने विष्णु जी का अहंकार तोड़ा..."},
    {"start": 3.25,  "end": 6.95,  "text": "आख़िर उसी कौवे ने पहली बार\\Nराम कथा कैसे सुनी थी?"},
    {"start": 7.20,  "end": 11.40, "text": "कम ही लोग जानते हैं कि काकभुशुंडी जी\\Nजन्म से कौवा नहीं थे!"},
    {"start": 11.70, "end": 14.55, "text": "पिछले जन्म में वे एक परम शिवभक्त थे,"},
    {"start": 14.80, "end": 19.95, "text": "लेकिन एक बार अहंकार में उन्होंने शिव मंदिर में\\Nअपने ही गुरु का अपमान कर दिया।"},
    {"start": 19.98, "end": 22.65, "text": "क्रोधित महादेव ने उन्हें श्राप दिया,"},
    {"start": 22.68, "end": 26.08, "text": "पर जब उनके दयालु गुरु ने\\Nमहादेव की स्तुति की—"},
    {"start": 26.12, "end": 31.35, "text": "तो शिव जी ने वरदान दिया कि उनके हृदय में\\Nसदा अटूट राम भक्ति रहेगी।"},
    {"start": 31.75, "end": 37.65, "text": "अगले जन्म में वे सुमेरु पर्वत पर महान लोमश ऋषि के\\Nपास सगुण राम कथा सुनने गए।"},
    {"start": 37.68, "end": 40.52, "text": "ऋषि उन्हें निर्गुण ब्रह्म समझाते रहे,"},
    {"start": 40.55, "end": 44.80, "text": "पर वे बार-बार केवल श्रीराम के\\Nसगुण रूप की ज़िद करते रहे।"},
    {"start": 44.85, "end": 48.92, "text": "क्रोध में लोमश ऋषि ने उन्हें\\Nकौवा बनने का श्राप दे दिया!"},
    {"start": 48.95, "end": 50.75, "text": "लेकिन वे नाराज़ नहीं हुए—"},
    {"start": 50.78, "end": 54.15, "text": "बल्कि मुस्कुराकर कौवे का रूप\\Nस्वीकार कर लिया।"},
    {"start": 54.18, "end": 58.92, "text": "उनकी ऐसी निश्छल भक्ति देख\\Nलोमश ऋषि का हृदय पिघल गया।"},
    {"start": 58.95, "end": 62.18, "text": "उन्होंने उन्हें वापस बुलाकर\\Nअमरता का वरदान दिया,"},
    {"start": 62.20, "end": 65.00, "text": "और स्वयं वही दिव्य राम कथा सुनाई—"},
    {"start": 65.02, "end": 68.05, "text": "जो महादेव ने माँ पार्वती को सुनाई थी!"},
    {"start": 68.10, "end": 72.30, "text": "वही कौवा आज भी हर कल्प में\\Nराम कथा सुनाता है।"},
    {"start": 72.32, "end": 77.25, "text": "अब कमेंट में बताइए— काकभुशुंडी जी को\\Nराम कथा किसने सुनाई थी?"},
]

# 12 Bespoke Full-Motion Scene Beats & Signature Transitions!
SCENES = [
    (0.00,  7.05,  "s01", "cut",         0.0),
    (7.05,  14.65, "s02", "diya_fade",   0.80),
    (14.65, 19.95, "s03", "cut",         0.0),
    (19.95, 22.68, "s04", "light_bloom", 0.55),
    (22.68, 26.12, "s05", "diya_fade",   0.75),
    (26.12, 31.55, "s06", "cut",         0.0),
    (31.55, 37.68, "s07", "tree_wipe",   1.20),
    (37.68, 44.82, "s08", "cut",         0.0),
    (44.82, 54.18, "s09", "diya_fade",   0.75),
    (54.18, 62.20, "s10", "tree_wipe",   1.20),
    (62.20, 68.08, "s11", "diya_fade",   0.80),
    (68.08, 77.25, "s12", "tree_wipe",   1.20),
]


def _clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, float(v)))


def _ease(u):
    u = _clamp(u)
    return u * u * (3.0 - 2.0 * u)


class KakbhushundiPuppetDirector:
    def __init__(self):
        print("Extracting voiceover RMS envelope for audio-reactive puppet acting...")
        self.vo_env = sce.extract_voiceover_envelope(str(VO_WAV), FPS, TOTAL_FRAMES)

        self.stage_look = cpr.StageLook(W, H, {
            "stage_ledge": {"enabled": True, "height": 0.18},
            "grain": 0.065, "vignette": 0.36, "lamp_flicker": 0.024, "warmth": 0.06,
        })
        self.overlays = cpr.Overlays(W, H, seed=108)
        self.tree_disc = cpr.make_tree_disc(int(H * 0.62))
        self.refl_s01 = cpr.Reflection({"mode": "cosmic", "waterline": 0.565, "stars": 28}, W, H, seed=21)
        self.refl_s12 = cpr.Reflection({"mode": "cosmic", "waterline": 0.565, "stars": 32}, W, H, seed=29)

        # Fast native-Skia rising golden Prana embers & transformation feathers!
        rng = random.Random(1082)
        self.embers = [(rng.uniform(40, W - 40), rng.uniform(120, H * 0.80), rng.uniform(28, 68), rng.uniform(0, 6.28), rng.uniform(3.2, 6.5)) for _ in range(38)]
        self.feathers = [(rng.uniform(0, 6.28), rng.uniform(90, 290), rng.uniform(0.7, 1.4), rng.uniform(-180, 180)) for _ in range(28)]

        self.surface = skia.Surface(W, H)
        self._info = skia.ImageInfo.Make(W, H, skia.ColorType.kRGBA_8888_ColorType, skia.AlphaType.kUnpremul_AlphaType)
        self._buf = np.empty((H, W, 4), dtype=np.uint8)

    def _draw_skia_embers(self, canvas: skia.Canvas, t: float, tint: str = "#ffd26e"):
        for x0, y0, spd, ph, r in self.embers:
            px = x0 + 18 * math.sin(t * 1.4 + ph)
            py = 140 + ((y0 - t * spd) % (H * 0.68))
            a = int(125 + 115 * math.sin(t * 3.6 + ph))
            p_g = skia.Paint(AntiAlias=True)
            p_g.setShader(skia.GradientShader.MakeRadial(center=(px, py), radius=r * 2.6, colors=[rig._c("#fff6d4", a), rig._c(tint, a // 2), rig._c(tint, 0)], positions=[0.0, 0.45, 1.0]))
            canvas.drawCircle(px, py, r * 2.6, p_g)

    def _draw_skia_stars(self, canvas: skia.Canvas, t: float, max_y: float = 0.48):
        rng = random.Random(77)
        for _ in range(36):
            sx, sy = rng.uniform(35, W - 35), rng.uniform(80, H * max_y)
            ph = rng.uniform(0, 6.28)
            a = 0.35 + 0.65 * abs(math.sin(t * 2.2 + ph))
            r = 4.0 + 5.5 * a
            p = rig._ink(1.8, "#fff8e0", int(245 * a))
            canvas.drawLine(sx - r, sy, sx + r, sy, p)
            canvas.drawLine(sx, sy - r, sx, sy + r, p)
            canvas.drawCircle(sx, sy, 2.2, skia.Paint(AntiAlias=True, Color=rig._c("#ffffff", int(255 * a))))

    def _surface_to_rgb_f32(self) -> np.ndarray:
        img = self.surface.makeImageSnapshot()
        img.readPixels(self._info, self._buf, W * 4)
        return self._buf[:, :, :3].astype(np.float32)

    def render_scene(self, scene_id: str, t: float, u: float, audio: float) -> np.ndarray:
        canvas = self.surface.getCanvas()
        canvas.clear(skia.ColorBLACK)

        # ----------------------------------------------------------------------
        # SCENE 01 (0.00–7.05s): HOOK — NEELGIRI BANYAN, KAKBHUSHUNDI & BOWING GARUDA + COSMIC REFLECTION!
        # ----------------------------------------------------------------------
        if scene_id == "s01":
            wl = 0.565
            hy = H * wl
            px, py = rig.draw_neelgiri_banyan_set(canvas, W, H, t, horizon_y=wl, cosmic=False)

            # Articulated Wise Crow Kakbhushundi perched proudly gripping Banyan bough speaking in sync with VO!
            rig.draw_kakbhushundi_crow(
                canvas, px + 18, py - 74, t, facing=1, scale=1.22,
                wing_angle=12 * math.sin(t * 2.4) + 14 * audio,
                head_nod=5 * math.sin(t * 3.0) + 6 * audio,
                beak_open=0.15 + 0.85 * audio,
                perched=True, with_halo=True, halo_boost=1.25 + 0.3 * audio,
                draw_rods=True, rod_bottom_y=hy + 220
            )

            # Winged Golden Garuda Puppet bowing humbly in folded namaste on the golden riverbank!
            bow_u = _ease(_clamp(u / 0.55))
            rig.draw_character_puppet(
                canvas, "garuda", 765, hy - 14, t, facing=-1, scale=0.96,
                torso_tilt=10 + 12 * bow_u, head_tilt=6 + 6 * bow_u,
                sh_back=58, el_back=72, sh_front=54, el_front=76,
                garuda_wings=True, wing_flap=16 * math.sin(t * 2.8),
                draw_rods=True, rod_bottom_y=hy + 220
            )

            self._draw_skia_embers(canvas, t)
            rgb = self._surface_to_rgb_f32()
            return self.refl_s01.apply(rgb, t)

        # ----------------------------------------------------------------------
        # SCENE 02 (7.05–14.65s): PAST BIRTH — SHIVBHAKT BRAHMIN IN ANCIENT SHIVA MANDIR!
        # ----------------------------------------------------------------------
        elif scene_id == "s02":
            rig.draw_shiva_temple_interior(canvas, W, H, t, wrath_glow=0.0)
            fy = H * 0.805

            # Faint translucent backlit crow destiny silhouette hovering gracefully in upper-right aura!
            canvas.saveLayerAlpha(None, int(68 + 25 * math.sin(t * 2.4)))
            rig.draw_kakbhushundi_crow(
                canvas, 775, 585 + 14 * math.sin(t * 2.0), t, facing=-1, scale=0.88,
                wing_angle=-28 + 24 * math.sin(t * 4.5), perched=False, with_halo=True, draw_rods=False
            )
            canvas.restore()

            # Devout Past-Life Shivbhakt Brahmin offering flowers & prayers before glowing Shivalinga!
            pray = 12 * math.sin(t * 2.6) + 10 * audio
            rig.draw_character_puppet(
                canvas, "brahmin", 295, fy, t, facing=1, scale=1.24,
                torso_tilt=12 + 4 * math.sin(t * 2.0), head_tilt=6,
                sh_back=56 + pray * 0.5, el_back=68,
                sh_front=52 + pray * 0.5, el_front=72,
                draw_rods=True
            )
            self._draw_skia_embers(canvas, t)
            return self._surface_to_rgb_f32()

        # ----------------------------------------------------------------------
        # SCENE 03 (14.65–19.95s): ARROGANT INSULT — REFUSING TO RISE FOR GURUJI!
        # ----------------------------------------------------------------------
        elif scene_id == "s03":
            rig.draw_shiva_temple_interior(canvas, W, H, t, wrath_glow=0.22 * _ease(u))
            fy = H * 0.805

            # Venerable Compassionate Guruji walking gently into the temple from left!
            walk_u = _ease(_clamp(u / 0.65))
            gx = 145 + 175 * walk_u
            stride = math.sin(t * 5.0) if u < 0.65 else 0.0
            bob = abs(math.cos(t * 5.0)) * 10.0 if u < 0.65 else 0.0
            rig.draw_character_puppet(
                canvas, "guruji", gx, fy - bob, t, facing=1, scale=1.22,
                torso_tilt=4, head_tilt=2,
                sh_back=20 - 14 * stride, el_back=28,
                sh_front=54 + 10 * math.sin(t * 2.4), el_front=30,
                hip_back=-20 * stride, knee_back=max(0, 24 * stride),
                hip_front=20 * stride, knee_front=max(0, -24 * stride),
                draw_rods=True
            )

            # Proud Brahmin seated stubbornly on right facing AWAY from Guruji, chin tilted high in ego!
            rig.draw_character_puppet(
                canvas, "brahmin", 805, fy - 4, t, facing=1, scale=1.22,
                torso_tilt=-6, head_tilt=-10 - 4 * math.sin(t * 3.0),
                sh_back=18, el_back=62, sh_front=22, el_front=68,
                seated=True, draw_rods=True
            )
            self._draw_skia_embers(canvas, t)
            return self._surface_to_rgb_f32()

        # ----------------------------------------------------------------------
        # SCENE 04 (19.95–22.68s): WRATHFUL MAHADEV MANIFESTS & CURSES THE PROUD DISCIPLE!
        # ----------------------------------------------------------------------
        elif scene_id == "s04":
            rig.draw_shiva_temple_interior(canvas, W, H, t, wrath_glow=1.0)
            fy = H * 0.805

            # Shock tremor during Mahadev's wrath!
            shk = 7.0 * math.sin(t * 42.0) * (1.0 - u * 0.4)
            canvas.save(); canvas.translate(shk, shk * 0.5)

            # Towering Luminous Lord Shiva rising from glowing cosmic energy & billowing lotus clouds above Shivalinga!
            sh_u = _ease(_clamp(u / 0.45))
            my = fy - 210 + (1.0 - sh_u) * 85
            # Radiant cosmic energy beam & lotus cloud pedestal rising from Shivalinga under Mahadev's feet!
            p_cl = skia.Paint(AntiAlias=True)
            p_cl.setShader(skia.GradientShader.MakeRadial(
                center=(435, my + 24), radius=245,
                colors=[rig._c("#ffeaa8", 185), rig._c("#8cd4ff", 110), rig._c("#ff6a18", 0)], positions=[0.0, 0.48, 1.0]
            ))
            canvas.drawCircle(435, my + 24, 245, p_cl)
            for cx_o, cy_o, rx_o, ry_o in [(-78, 18, 86, 32), (0, 26, 108, 36), (82, 18, 84, 30)]:
                canvas.drawOval(skia.Rect.MakeXYWH(375 + cx_o - rx_o, my + cy_o - ry_o, rx_o * 2, ry_o * 2),
                                rig._shade("#e6f2ff", "#6e90b8", 290, my - 20, 480, my + 60, 210))
                canvas.drawOval(skia.Rect.MakeXYWH(375 + cx_o - rx_o, my + cy_o - ry_o, rx_o * 2, ry_o * 2),
                                rig._dots(2.2, 8.5, "#ffffff", 195))

            s_pts = rig.draw_character_puppet(
                canvas, "shiva", 375, my, t, facing=1, scale=1.32,
                torso_tilt=6, head_tilt=4,
                sh_back=-20, el_back=12,
                sh_front=78 + 14 * sh_u + 10 * audio, el_front=10,
                hand_front_gesture="point", prop="trishul",
                draw_rods=True, halo_boost=1.48
            )

            # Glowing fiery golden-crimson curse lightning stream striking toward the kneeling Brahmin!
            if u > 0.22:
                cu = _ease((u - 0.22) / 0.50)
                hx, hy = s_pts["hand_front"]
                tx, ty = 785, fy - 145
                ex = hx + (tx - hx) * cu
                ey = hy + (ty - hy) * cu
                bolt = skia.Path()
                bolt.moveTo(hx, hy)
                for k in range(1, 6):
                    ku = k / 5.0
                    bx = hx + (ex - hx) * ku + 14 * math.sin(t * 36 + k * 2.1)
                    by = hy + (ey - hy) * ku + 16 * math.cos(t * 32 + k * 1.7)
                    bolt.lineTo(bx, by)
                canvas.drawPath(bolt, rig._ink(16.0, "#ff480a", 155))
                canvas.drawPath(bolt, rig._ink(5.2, "#fff4b5", 245))
                # Pulsing crimson impact aura around terrified Brahmin
                if cu > 0.7:
                    ia = int(165 * (cu - 0.7) / 0.3)
                    p_imp = skia.Paint(AntiAlias=True)
                    p_imp.setShader(skia.GradientShader.MakeRadial(center=(tx, ty), radius=150, colors=[rig._c("#ff7828", ia), rig._c("#ff2200", 0)], positions=[0.0, 1.0]))
                    canvas.drawCircle(tx, ty, 150, p_imp)

            # Trembling Brahmin falling to knees in terror on right!
            rig.draw_character_puppet(
                canvas, "brahmin", 805 + 5 * math.sin(t * 28), fy, t, facing=-1, scale=1.18,
                torso_tilt=-14, head_tilt=-12,
                sh_back=78, el_back=44, sh_front=86, el_front=38,
                kneeling=True, draw_rods=True
            )
            canvas.restore()
            self._draw_skia_embers(canvas, t, tint="#ff6a18")
            return self._surface_to_rgb_f32()

        # ----------------------------------------------------------------------
        # SCENE 05 (22.68–26.12s): SIGNATURE MACRO RITUAL CLOSE-UP — GURUJI'S RUDRASHTAKAM!
        # ----------------------------------------------------------------------
        elif scene_id == "s05":
            # Exact 04_closeup_feet_washing.png plain warm glowing amber backlit parchment screen!
            p_bg = skia.Paint(AntiAlias=True)
            p_bg.setShader(skia.GradientShader.MakeRadial(
                center=(W * 0.5, H * 0.52), radius=W * 0.90,
                colors=[rig._c("#f8df9f"), rig._c("#d49244"), rig._c("#7d4214")], positions=[0.0, 0.56, 1.0],
            ))
            canvas.drawRect(skia.Rect.MakeWH(W, H), p_bg)

            # Expanding golden Rudrashtakam chant resonance rings around Shivalinga!
            lx, ly = 720, H * 0.72
            for ri in range(4):
                ru = (t * 0.85 + ri * 0.25) % 1.0
                rad = 95 + ru * 420
                ra = int(190 * (1.0 - ru))
                canvas.drawCircle(lx, ly - 170, rad, rig._dots(3.6, 13.0, "#fff4c4", ra))

            # Oversized Carved Stone Shivalinga + 2 Flickering Brass Altar Diyas!
            yn = skia.Path(); yn.moveTo(lx - 210, ly + 40); yn.lineTo(lx - 175, ly - 55); yn.lineTo(lx + 260, ly - 55); yn.lineTo(lx + 215, ly + 40); yn.close()
            canvas.drawPath(yn, rig._shade("#54463d", "#241d1a", lx - 210, ly - 55, lx + 260, ly + 40))
            canvas.drawPath(yn, rig._ink(4.0))
            canvas.drawLine(lx - 165, ly - 10, lx + 210, ly - 10, rig._dots(3.8, 12.0))
            canvas.drawRoundRect(skia.Rect.MakeXYWH(lx - 98, ly - 340, 196, 290), 98, 98, rig._shade("#3d424f", "#14161f", lx - 98, ly - 340, lx + 98, ly - 50))
            canvas.drawRoundRect(skia.Rect.MakeXYWH(lx - 98, ly - 340, 196, 290), 98, 98, rig._ink(4.2))
            for ty in (-250, -222, -194):
                canvas.drawLine(lx - 62, ly + ty, lx + 62, ly + ty, rig._ink(5.2, "#fff8e8"))
            canvas.drawCircle(lx, ly - 222, 11.0, skia.Paint(AntiAlias=True, Color=rig._c("#d92414")))
            # Flanking golden altar diyas
            for dx in (lx - 270, lx + 275):
                dy = ly + 36
                dg = skia.Paint(AntiAlias=True)
                dg.setShader(skia.GradientShader.MakeRadial(center=(dx, dy - 38), radius=95, colors=[rig._c("#ffec9c", 165), rig._c("#ff8824", 0)], positions=[0.0, 1.0]))
                canvas.drawCircle(dx, dy - 38, 95, dg)
                dp = skia.Path(); dp.moveTo(dx - 34, dy - 18); dp.quadTo(dx, dy + 10, dx + 34, dy - 18); dp.close()
                canvas.drawPath(dp, rig._shade("#e6aa38", "#783a0a", dx - 34, dy - 18, dx + 34, dy + 10)); canvas.drawPath(dp, rig._ink(2.4))
                fl = 5.0 * math.sin(t * 10.0 + dx)
                flp = skia.Path(); flp.moveTo(dx - 9, dy - 18); flp.quadTo(dx + fl, dy - 64, dx + 9, dy - 18); flp.close()
                canvas.drawPath(flp, rig._shade("#fffbe0", "#ff6614", dx, dy - 64, dx, dy - 18))

            # Oversized Articulated Tholu Bommalata Guruji Hand Offering Sacred 3-Lobed Belpatra & Ganga-jal!
            sw = 12.0 * math.sin(t * 2.4) + 10.0 * audio
            ang_h = -10 + 4 * math.sin(t * 2.2)
            canvas.save(); canvas.translate(-20, 745 + sw); canvas.rotate(ang_h)
            arm = skia.Path(); arm.moveTo(0, -64); arm.lineTo(365, -44); arm.lineTo(365, 44); arm.lineTo(0, 64); arm.close()
            canvas.drawPath(arm, rig._shade("#cfa072", "#8c5c36", 0, -64, 365, 64))
            canvas.drawPath(arm, rig._ink(4.2))
            canvas.drawLine(30, 0, 330, 0, rig._dots(4.0, 14.0))
            # Ornate Gold Cuff + Sacred Red Kalava Wrist Thread + Brass Puppet Rivet!
            canvas.drawRect(skia.Rect.MakeXYWH(318, -46, 22, 92), rig._shade("#f5c242", "#9e5c10", 318, -46, 340, 46))
            canvas.drawRect(skia.Rect.MakeXYWH(318, -46, 22, 92), rig._ink(2.5))
            canvas.drawRect(skia.Rect.MakeXYWH(344, -46, 22, 92), skia.Paint(AntiAlias=True, Color=rig._c("#b81e12")))
            canvas.drawLine(355, -40, 355, 40, rig._dots(4.8, 10.0, "#ffd866"))
            rig.draw_rivet(canvas, 365, 0, 7.5)
            # Graceful Articulated Palm + Curved Thumb + 3 Tapered Fingers!
            hd = skia.Path()
            hd.moveTo(365, -42)
            hd.quadTo(435, -56, 505, -42); hd.quadTo(536, -34, 530, -18); hd.lineTo(478, -14)   # index finger
            hd.lineTo(548, -10); hd.quadTo(564, 2, 542, 12); hd.lineTo(476, 12)                  # middle finger
            hd.lineTo(522, 22); hd.quadTo(532, 34, 506, 40); hd.lineTo(458, 32)                  # ring finger
            hd.quadTo(435, 64, 412, 74); hd.quadTo(392, 76, 396, 52); hd.lineTo(365, 42); hd.close()  # graceful thumb!
            canvas.drawPath(hd, rig._shade("#d4a474", "#8c5c36", 365, -56, 564, 76))
            canvas.drawPath(hd, rig._ink(3.8))
            canvas.drawLine(385, -18, 495, -24, rig._dots(2.8, 10.0, "#fff2d4", 215))
            canvas.restore()
            # Live dark wooden puppet control rod anchored to Guruji's wrist!
            rig.draw_control_rod(canvas, 338, 745 + sw - 54, bottom_y=H, tilt_dx=-18, w=6.2)

            # Authentic 3-Lobed Sacred Bilva (Belpatra) Trifoliate Leaves + Glistening Golden Water Drops!
            for bi in range(5):
                bu = (t * 0.68 + bi * 0.20) % 1.0
                bx = 495 + bu * 225 + 16 * math.sin(t * 3.2 + bi)
                by = 705 + bu * 335
                canvas.save(); canvas.translate(bx, by); canvas.rotate(bu * 75 + bi * 35)
                # 3-lobed trifoliate Bilva leaf!
                for la, lx_o, ly_o in [(0, 0, -14), (-52, -16, 6), (52, 16, 6)]:
                    canvas.save(); canvas.translate(lx_o, ly_o); canvas.rotate(la)
                    canvas.drawOval(skia.Rect.MakeXYWH(-11, -18, 22, 34), rig._shade("#4d9436", "#1e4714", -11, -18, 11, 16))
                    canvas.drawOval(skia.Rect.MakeXYWH(-11, -18, 22, 34), rig._ink(1.8, "#0f240a"))
                    canvas.drawLine(0, -12, 0, 12, rig._dots(1.8, 5.5, "#e6f7cc"))
                    canvas.restore()
                canvas.restore()
                # Shimmering golden Ganga-jal droplet falling beside Belpatra
                du = (t * 1.15 + bi * 0.20) % 1.0
                dx_w = 505 + du * 210
                dy_w = 695 + du * 365
                canvas.drawOval(skia.Rect.MakeXYWH(dx_w - 5, dy_w - 9, 10, 18), skia.Paint(AntiAlias=True, Color=rig._c("#d8f4ff", 215)))

            self._draw_skia_embers(canvas, t)
            return self._surface_to_rgb_f32()

        # ----------------------------------------------------------------------
        # SCENE 06 (26.12–31.55s): MAHADEV GRANTS BOON OF ETERNAL RAM BHAKTI!
        # ----------------------------------------------------------------------
        elif scene_id == "s06":
            rig.draw_shiva_temple_interior(canvas, W, H, t, wrath_glow=0.0)
            fy = H * 0.805

            # Serene Lord Shiva standing left raising Abhaya Blessing Hand!
            s_pts = rig.draw_character_puppet(
                canvas, "shiva", 265, fy, t, facing=1, scale=1.28,
                torso_tilt=2, head_tilt=2,
                sh_back=22, el_back=28,
                sh_front=64 + 8 * math.sin(t * 2.4) + 10 * audio, el_front=24,
                prop="trishul", draw_rods=True, halo_boost=1.35 + 0.25 * audio
            )

            # Humble Brahmin kneeling right receiving golden stream of eternal Ram Bhakti!
            rig.draw_character_puppet(
                canvas, "brahmin", 795, fy, t, facing=-1, scale=1.20,
                torso_tilt=12, head_tilt=4,
                sh_back=58, el_back=72, sh_front=54, el_front=76,
                kneeling=True, draw_rods=True
            )

            # RADIANT GOLDEN HEART VISION OF SAGUNA SHRI RAMA BLOSSOMING IN CENTER-UPPER SKY!
            vis_u = _ease(_clamp((u - 0.15) / 0.45))
            if vis_u > 0.02:
                vcx, vcy = 555, 650
                rig.draw_sun_halo(canvas, vcx, vcy, r=195 * vis_u, rot_deg=t * 14.0, glow_boost=1.4)
                canvas.saveLayerAlpha(None, int(245 * vis_u))
                rig.draw_character_puppet(
                    canvas, "rama", vcx, vcy + 145 * vis_u, t, facing=1, scale=0.86 * vis_u,
                    sh_back=28, el_back=32, sh_front=54 + 6 * math.sin(t * 2.2), el_front=28,
                    prop="bow", draw_rods=False, halo_boost=0.4
                )
                canvas.restore()

            self._draw_skia_embers(canvas, t)
            return self._surface_to_rgb_f32()

        # ----------------------------------------------------------------------
        # SCENE 07 (31.55–37.68s): NEXT BIRTH — ARRIVING AT MOUNT SUMERU ASHRAM OF LOMASH RISHI!
        # ----------------------------------------------------------------------
        elif scene_id == "s07":
            rig.draw_sumeru_ashram_set(canvas, W, H, t, mode="sunset")
            fy = H * 0.805

            # Venerable Lomash Rishi seated peacefully outside his Himalayan Kutiya holding palm-leaf manuscript!
            rig.draw_character_puppet(
                canvas, "lomash", 785, fy, t, facing=-1, scale=1.24,
                torso_tilt=3, head_tilt=2 + 4 * audio,
                sh_back=24, el_back=38, sh_front=56 + 6 * math.sin(t * 2.2), el_front=34,
                prop="manuscript", seated=True, draw_rods=True, halo_boost=1.15
            )

            # Seeking Devotee walking rightward across Mount Sumeru courtyard & bowing in namaste!
            walk_u = _ease(_clamp(u / 0.68))
            dx = 165 + 245 * walk_u
            is_walk = u < 0.68
            stride = math.sin(t * 5.6) if is_walk else 0.0
            bob = abs(math.cos(t * 5.6)) * 12.0 if is_walk else 0.0
            bow = _ease(_clamp((u - 0.68) / 0.25))
            rig.draw_character_puppet(
                canvas, "brahmin", dx, fy - bob, t, facing=1, scale=1.20,
                torso_tilt=4 + 14 * bow, head_tilt=2 + 8 * bow,
                sh_back=56 if not is_walk else (22 - 18 * stride), el_back=70 if not is_walk else 28,
                sh_front=52 if not is_walk else (22 + 18 * stride), el_front=74 if not is_walk else 28,
                hip_back=-24 * stride, knee_back=max(0, 28 * stride),
                hip_front=24 * stride, knee_front=max(0, -28 * stride),
                draw_rods=True
            )
            self._draw_skia_embers(canvas, t)
            return self._surface_to_rgb_f32()

        # ----------------------------------------------------------------------
        # SCENE 08 (37.68–44.82s): NIRGUNA BRAHMA VS SAGUNA RAM BHAKTI DEBATE!
        # ----------------------------------------------------------------------
        elif scene_id == "s08":
            rig.draw_sumeru_ashram_set(canvas, W, H, t, mode="sunset", with_sun=False)
            fy = H * 0.805

            # First half: Lomash Rishi teaches Nirguna Brahma (abstract radiant white cosmic lotus-orb on left!)
            # Second half: Devotee insists on Saguna Sri Ram (radiant blue Sri Ram vision appears cleanly on right!)
            nirg_a = _ease(_clamp(1.0 - abs(u - 0.28) * 1.8))
            sag_a = _ease(_clamp((u - 0.34) / 0.24))

            if nirg_a > 0.04:
                nx, ny = 315, 675
                p_n = skia.Paint(AntiAlias=True)
                p_n.setShader(skia.GradientShader.MakeRadial(center=(nx, ny), radius=165, colors=[rig._c("#ffffff", int(235 * nirg_a)), rig._c("#d8ecff", int(135 * nirg_a)), rig._c("#ffffff", 0)], positions=[0.0, 0.48, 1.0]))
                canvas.drawCircle(nx, ny, 165, p_n)
                canvas.save(); canvas.translate(nx, ny); canvas.rotate(t * 22.0)
                canvas.drawCircle(0, 0, 118, rig._dots(3.4, 11.0, "#ffffff", int(235 * nirg_a)))
                canvas.drawCircle(0, 0, 76, rig._ink(2.6, "#fff8e0", int(220 * nirg_a)))
                canvas.drawCircle(0, 0, 18, skia.Paint(AntiAlias=True, Color=rig._c("#ffffff", int(240 * nirg_a))))
                canvas.restore()

            if sag_a > 0.04:
                sx, sy = 755, 675
                rig.draw_sun_halo(canvas, sx, sy, r=168 * sag_a, rot_deg=t * 16.0, glow_boost=1.35)
                canvas.saveLayerAlpha(None, int(245 * sag_a))
                rig.draw_character_puppet(
                    canvas, "rama", sx, sy + 125 * sag_a, t, facing=-1, scale=0.76 * sag_a,
                    sh_back=26, el_back=28, sh_front=52, el_front=26, prop="bow", draw_rods=False, halo_boost=0.3
                )
                canvas.restore()

            # Animated debating Lomash Rishi (left) vs passionate Devotee (right)!
            rishi_talk = (1.0 if u < 0.45 else 0.3) * audio
            bhakt_talk = (0.3 if u < 0.45 else 1.0) * audio
            rig.draw_character_puppet(
                canvas, "lomash", 285, fy, t, facing=1, scale=1.34,
                torso_tilt=4 * rishi_talk, head_tilt=-4 + 6 * rishi_talk,
                sh_back=24, el_back=34,
                sh_front=64 + 28 * rishi_talk * math.sin(t * 5.2), el_front=28,
                hand_front_gesture="point", draw_rods=True, halo_boost=1.15
            )
            rig.draw_character_puppet(
                canvas, "brahmin", 785, fy, t, facing=-1, scale=1.32,
                torso_tilt=6 * bhakt_talk, head_tilt=-6 * bhakt_talk,
                sh_back=46 + 18 * bhakt_talk, el_back=56,
                sh_front=68 + 32 * bhakt_talk * math.sin(t * 6.0), el_front=34,
                draw_rods=True
            )
            self._draw_skia_embers(canvas, t)
            return self._surface_to_rgb_f32()

        # ----------------------------------------------------------------------
        # SCENE 09 (44.82–54.18s): LOMASH RISHI'S CURSE -> LIVE REAL-TIME CROW TRANSFORMATION!!
        # ----------------------------------------------------------------------
        elif scene_id == "s09":
            rig.draw_sumeru_ashram_set(canvas, W, H, t, mode="dusk_storm")
            fy = H * 0.805

            # Split timeline inside Scene 09:
            # 0.00..0.42 (44.82..48.75s): Angry Rishi hurls glowing curse bolt at devotee!
            # 0.42..0.60 (48.75..50.45s): Swirl of 28 glowing feathers & magical golden-indigo burst!
            # 0.60..1.00 (50.45..54.18s): Joyful smiling Kakbhushundi Crow emerges, spreads wings & bows humbly!
            curse_u = _ease(_clamp(u / 0.40))
            morph_u = _clamp((u - 0.38) / 0.24)
            crow_u = _ease(_clamp((u - 0.50) / 0.20))

            # Lomash Rishi standing left raising cursing arm, then softening in astonishment!
            r_arm = 84 + 16 * math.sin(t * 8.0) if u < 0.48 else (84 - 46 * _ease((u - 0.48) / 0.35))
            l_pts = rig.draw_character_puppet(
                canvas, "lomash", 275, fy, t, facing=1, scale=1.32,
                torso_tilt=8 if u < 0.48 else -4, head_tilt=2,
                sh_back=24, el_back=30, sh_front=r_arm, el_front=14,
                hand_front_gesture="point" if u < 0.48 else "open", draw_rods=True
            )

            # Curse beam firing from Rishi's hand during u in [0.10, 0.46]!
            if 0.10 < u < 0.48:
                bu = _ease((u - 0.10) / 0.28)
                hx, hy = l_pts["hand_front"]
                tx, ty = 745, fy - 185
                ex, ey = hx + (tx - hx) * bu, hy + (ty - hy) * bu
                canvas.drawLine(hx, hy, ex, ey, rig._ink(14.0, "#ff6818", 160))
                canvas.drawLine(hx, hy, ex, ey, rig._ink(4.5, "#fff4c0", 245))

            # Human Brahmin fades cleanly out during morph_u (0 -> 1)
            if morph_u < 0.95:
                canvas.saveLayerAlpha(None, int(255 * (1.0 - _ease(morph_u))))
                rig.draw_character_puppet(
                    canvas, "brahmin", 755, fy, t, facing=-1, scale=1.26,
                    torso_tilt=10, head_tilt=4, sh_back=56, el_back=70, sh_front=54, el_front=74,
                    kneeling=True, draw_rods=True
                )
                canvas.restore()

            # Glowing Sacred Kakbhushundi Crow Puppet emerges & joyfully bows/flaps wings!
            if crow_u > 0.02:
                canvas.saveLayerAlpha(None, int(255 * crow_u))
                rig.draw_kakbhushundi_crow(
                    canvas, 745, fy - 120 - 24 * math.sin(t * 2.8) * crow_u, t, facing=-1, scale=1.32 * (0.78 + 0.22 * crow_u),
                    wing_angle=-18 + 24 * math.sin(t * 4.2),
                    head_nod=8 + 6 * math.sin(t * 2.6),
                    beak_open=0.25,
                    perched=False, with_halo=True, halo_boost=1.4, draw_rods=True
                )
                canvas.restore()

            # Swirling Magical Tapered Feather & Golden Starlight Transformation Vortex at morph peak!
            if 0.02 < morph_u < 0.98:
                peak = math.sin(morph_u * math.pi)
                vcx, vcy = 745, fy - 165
                p_v = skia.Paint(AntiAlias=True)
                p_v.setShader(skia.GradientShader.MakeRadial(center=(vcx, vcy), radius=275 * peak + 40, colors=[rig._c("#fff5c2", int(230 * peak)), rig._c("#4a78d6", int(155 * peak)), rig._c("#1b2a66", 0)], positions=[0.0, 0.50, 1.0]))
                canvas.drawCircle(vcx, vcy, 275 * peak + 40, p_v)
                canvas.drawCircle(vcx, vcy, 225 * morph_u + 30, rig._dots(3.6, 12.0, "#fff2c6", int(225 * peak)))
                for ang0, rmax, spd, spin in self.feathers:
                    ang = ang0 + morph_u * 4.2 * spd
                    rr = rmax * (0.3 + 0.72 * peak)
                    fx, fy_p = vcx + math.cos(ang) * rr, vcy + math.sin(ang) * rr
                    canvas.save(); canvas.translate(fx, fy_p); canvas.rotate(math.degrees(ang) + spin * morph_u)
                    ft = skia.Path(); ft.moveTo(-26, 0); ft.quadTo(-4, -10, 24, 0); ft.quadTo(-4, 10, -26, 0); ft.close()
                    canvas.drawPath(ft, rig._shade("#3d5ea0", "#0c142c", -26, -10, 24, 10, int(240 * peak)))
                    canvas.drawPath(ft, rig._ink(1.8, "#fff2c6", int(225 * peak)))
                    canvas.drawLine(-20, 0, 18, 0, rig._dots(1.8, 5.5, "#fff8e4", int(230 * peak)))
                    canvas.restore()

            self._draw_skia_embers(canvas, t)
            return self._surface_to_rgb_f32()

        # ----------------------------------------------------------------------
        # SCENE 10 (54.18–62.20s): LOMASH RISHI MELTS IN LOVE, CALLS CROW BACK & GRANTS IMMORTALITY!
        # ----------------------------------------------------------------------
        elif scene_id == "s10":
            rig.draw_sumeru_ashram_set(canvas, W, H, t, mode="sunset")
            fy = H * 0.805

            # Compassionate Lomash Rishi leaning gently forward with welcoming outstretched hands!
            rig.draw_character_puppet(
                canvas, "lomash", 295, fy, t, facing=1, scale=1.34,
                torso_tilt=10, head_tilt=6,
                sh_back=54 + 8 * audio, el_back=32,
                sh_front=64 + 10 * audio, el_front=26,
                draw_rods=True, halo_boost=1.30
            )

            # Kakbhushundi Crow gliding gracefully from upper-right down to perch solidly on courtyard floor before Rishi!
            fly_u = _ease(_clamp(u / 0.52))
            boon_u = _ease(_clamp((u - 0.48) / 0.35))
            cx = 925 - 195 * fly_u
            land_y = fy - 90
            cy = 760 + (land_y - 760) * fly_u
            perched = u > 0.52

            # Radiant Golden Circular Immortality Mandala expanding around Kakbhushundi!
            if boon_u > 0.02:
                canvas.save(); canvas.translate(cx, cy - 42); canvas.rotate(t * 20.0)
                canvas.drawCircle(0, 0, 205 * boon_u, rig._ink(4.0, "#ffd86e", int(225 * boon_u)))
                canvas.drawCircle(0, 0, 188 * boon_u, rig._dots(4.2, 11.0, "#fff8d4", int(245 * boon_u)))
                canvas.restore()

            rig.draw_kakbhushundi_crow(
                canvas, cx, cy, t, facing=-1, scale=1.32,
                wing_angle=(12 * math.sin(t * 2.5)) if perched else (-18 + 26 * math.sin(t * 6.5)),
                head_nod=6 * math.sin(t * 2.8),
                beak_open=0.15 + 0.35 * audio,
                perched=perched, with_halo=True, halo_boost=1.2 + 0.5 * boon_u, draw_rods=True
            )

            self._draw_skia_embers(canvas, t)
            return self._surface_to_rgb_f32()

        # ----------------------------------------------------------------------
        # SCENE 11 (62.20–68.08s): COSMIC KAILASH TO SUMERU — RAMCHARITMANAS LINEAGE!
        # Mahadev narrates Ram Katha to Maa Parvati in starry Kailash above -> Lomash Rishi to Kakbhushundi below!
        # ----------------------------------------------------------------------
        elif scene_id == "s11":
            # Deep Indigo Starry Cosmos transitioning down to golden backlit Mount Sumeru!
            p = skia.Paint(AntiAlias=True)
            p.setShader(skia.GradientShader.MakeLinear(
                points=[(0, 0), (0, H * 0.84)],
                colors=[rig._c("#050a2c"), rig._c("#122266"), rig._c("#473566"), rig._c("#c97e38")],
                positions=[0.0, 0.38, 0.66, 1.0],
            ))
            canvas.drawRect(skia.Rect.MakeWH(W, H), p)
            self._draw_skia_stars(canvas, t, max_y=0.55)

            # UPPER COSMIC KAILASH SNOWY SUMMIT (safely below top margin_v=255 Devanagari subtitle zone!):
            ky = 900
            # Draw Luminous Kailash Sacred Aura FIRST so snowy Kailash summit & clouds sit cleanly IN FRONT!
            rig.draw_sun_halo(canvas, 540, ky - 175, r=245, rot_deg=t * 8.0, glow_boost=1.18, tint="#9cd4ff")
            kmt = skia.Path(); kmt.moveTo(115, ky + 60); kmt.quadTo(540, ky - 65, 965, ky + 60); kmt.close()
            canvas.drawPath(kmt, rig._shade("#f2f7ff", "#6e88bd", 115, ky - 65, 965, ky + 60, 245))
            canvas.drawPath(kmt, rig._ink(2.4, "#243466"))
            # Billowing celestial white clouds cradling Kailash summit base
            for cx_c, cy_c, rx_c, ry_c in [(225, ky + 48, 125, 34), (420, ky + 56, 150, 38), (660, ky + 56, 150, 38), (855, ky + 48, 125, 34)]:
                canvas.drawOval(skia.Rect.MakeXYWH(cx_c - rx_c, cy_c - ry_c, rx_c * 2, ry_c * 2),
                                rig._shade("#ffffff", "#9bb4de", cx_c - rx_c, cy_c - ry_c, cx_c + rx_c, cy_c + ry_c, 225))
            rig.draw_character_puppet(
                canvas, "shiva", 385, ky + 12, t, facing=1, scale=0.90,
                sh_back=-16, el_back=18, sh_front=64 + 12 * audio, el_front=26,
                prop="trishul", seated=True, draw_rods=False, halo_boost=0.8
            )
            rig.draw_character_puppet(
                canvas, "parvati", 695, ky + 12, t, facing=-1, scale=0.86,
                torso_tilt=6, head_tilt=4, sh_back=56, el_back=70, sh_front=52, el_front=74,
                seated=True, draw_rods=False, halo_boost=0.7
            )

            # Cascading Golden Stream of Sacred Ramcharitmanas Light Descending From Kailash to Lomash Rishi!
            for si in range(12):
                su = (t * 0.65 + si * 0.083) % 1.0
                sx = 540 - 160 * su + 22 * math.sin(t * 3.0 + si)
                sy = ky + 50 + su * 320
                sa = int(225 * math.sin(su * math.pi))
                canvas.drawCircle(sx, sy, 6.5, skia.Paint(AntiAlias=True, Color=rig._c("#fff0a8", sa)))

            # LOWER GOLDEN STAGE: Lomash Rishi holding glowing Palm-Leaf Ramcharitmanas narrating to Kakbhushundi!
            fy = H * 0.805
            canvas.drawRect(skia.Rect.MakeXYWH(0, fy - 40, W, 120), rig._shade("#8a4e20", "#3d1c0a", 0, fy - 40, 0, fy + 80))
            rig.draw_character_puppet(
                canvas, "lomash", 315, fy, t, facing=1, scale=1.12,
                sh_back=24, el_back=38, sh_front=58 + 12 * audio, el_front=30,
                prop="manuscript", seated=True, draw_rods=True, halo_boost=1.2
            )
            rig.draw_kakbhushundi_crow(
                canvas, 745, fy - 86, t, facing=-1, scale=1.22,
                wing_angle=8 * math.sin(t * 2.2), head_nod=6 * math.sin(t * 2.8) + 5 * audio,
                beak_open=0.1, perched=True, with_halo=True, halo_boost=1.3, draw_rods=True
            )

            self._draw_skia_embers(canvas, t)
            return self._surface_to_rgb_f32()

        # ----------------------------------------------------------------------
        # SCENE 12 (68.08–77.25s): COSMIC NEELGIRI KALPAVRIKSHA FINALE + FLOATING DIYAS!
        # Loops visually back to Scene 01 in Deep Starry Cosmos!
        # ----------------------------------------------------------------------
        else:
            wl = 0.565
            hy = H * wl
            px, py = rig.draw_neelgiri_banyan_set(canvas, W, H, t, horizon_y=wl, cosmic=True)
            self._draw_skia_stars(canvas, t, max_y=0.52)

            # Giant Counter-Rotating Sacred Cosmic Kalpa Mandala Behind Immortal Kakbhushundi!
            mcx, mcy = px + 36, py - 95
            canvas.save(); canvas.translate(mcx, mcy); canvas.rotate(t * 14.0)
            canvas.drawCircle(0, 0, 215, rig._ink(3.5, "#ffd86e", 215))
            canvas.drawCircle(0, 0, 200, rig._dots(4.0, 11.5, "#fff8d4", 240))
            canvas.restore()

            # Immortal Kakbhushundi Crow Puppet gripping Banyan bough speaking eternal Ram Katha across Kalpas!
            rig.draw_kakbhushundi_crow(
                canvas, px + 24, py - 84, t, facing=1, scale=1.34,
                wing_angle=16 * math.sin(t * 2.6) + 16 * audio,
                head_nod=6 * math.sin(t * 3.0) + 6 * audio,
                beak_open=0.15 + 0.85 * audio,
                perched=True, with_halo=True, halo_boost=1.5 + 0.3 * audio,
                draw_rods=True, rod_bottom_y=hy + 220
            )

            # Devoted Garuda & Listening Sage seated in reverence under the Kalpavriksha on the starry riverbank!
            rig.draw_character_puppet(
                canvas, "garuda", 775, hy - 14, t, facing=-1, scale=0.92,
                torso_tilt=12, head_tilt=-10,
                sh_back=56, el_back=72, sh_front=52, el_front=76,
                garuda_wings=True, wing_flap=10 * math.sin(t * 2.2),
                seated=True, draw_rods=True, rod_bottom_y=hy + 220
            )

            self._draw_skia_embers(canvas, t)
            rgb = self._surface_to_rgb_f32()
            rgb = self.refl_s12.apply(rgb, t)
            rgb = self.overlays.draw(rgb, ["floating_diyas"], t, t)
            return rgb

    # ==========================================================================
    # MASTER FRAME EVALUATOR WITH SIGNATURE TRANSITIONS & BACKLIT STAGE LEDGE
    # ==========================================================================
    def _eval_scene(self, idx: int, gt: float, fidx: int) -> np.ndarray:
        st, et, sid, _, _ = SCENES[idx]
        u = _clamp((gt - st) / max(0.05, et - st))
        audio = float(self.vo_env[min(fidx, len(self.vo_env) - 1)])
        return self.render_scene(sid, gt, u, audio)

    def frame_at(self, gt: float, fidx: int) -> np.ndarray:
        i = next((k for k, s in enumerate(SCENES) if s[0] <= gt < s[1]), len(SCENES) - 1)
        out = None
        for j in (i, i + 1):
            if j <= 0 or j >= len(SCENES):
                continue
            c, _, _, typ, d = SCENES[j]
            if typ == "cut" or d <= 0:
                continue
            if c - d / 2 <= gt < c + d / 2:
                u = (gt - (c - d / 2)) / d
                prev = self._eval_scene(j - 1, gt, fidx)
                nxt = self._eval_scene(j, gt, fidx)
                if typ == "tree_wipe":
                    out = cpr.tree_wipe(prev, nxt, u, self.tree_disc)
                elif typ == "diya_fade":
                    out = cpr.diya_fade(prev, nxt, u, gt, self.stage_look.ledge_top)
                elif typ == "light_bloom":
                    out = cpr.light_bloom(prev, nxt, u)
                else:
                    out = cpr.crossfade(prev, nxt, u)
                break
        if out is None:
            out = self._eval_scene(i, gt, fidx)

        k = min(1.0, gt / 0.45, (DURATION - gt) / 0.85)
        if k < 1.0:
            out = out * max(0.0, k)

        out = self.stage_look.apply(out, gt, fidx)
        return np.clip(out, 0, 255).astype(np.uint8)


def main():
    preview_mode = "--preview" in sys.argv
    director = KakbhushundiPuppetDirector()

    if preview_mode:
        times = [2.0, 10.5, 17.5, 21.4, 24.5, 29.0, 31.55, 35.0, 41.5, 49.4, 52.0, 58.5, 65.5, 72.5, 75.5]
        pdir = PROJECT_DIR / "previews"
        pdir.mkdir(exist_ok=True)
        thumbs = []
        t0 = time.time()
        for tt in times:
            fidx = min(TOTAL_FRAMES - 1, int(round(tt * FPS)))
            img = director.frame_at(tt, fidx)
            pil = Image.fromarray(img)
            pil.save(pdir / f"kp2_t{tt:05.2f}.png")
            thumbs.append(pil.resize((W // 3, H // 3), Image.Resampling.LANCZOS))
        cols, rows = 5, 3
        sheet = Image.new("RGB", (cols * (W // 3), rows * (H // 3)), (10, 8, 6))
        for k, th in enumerate(thumbs):
            sheet.paste(th, ((k % cols) * (W // 3), (k // cols) * (H // 3)))
        sheet_p = ARTIFACT_DIR / "kakbhushundi_p2_preview_sheet.jpg"
        sheet.save(sheet_p, quality=92)
        print(f"Rendered 15 Kakbhushundi Part 2 preview frames in {time.time() - t0:.2f}s -> {sheet_p}")
        return

    # FULL 1080x1920 @ 30 FPS RENDER WITH LIBASS NOTOSANSDEVANAGARI-BOLD & -14 LUFS AUDIO!
    work = Path(tempfile.mkdtemp(prefix="kakbhushundi_p2_"))
    try:
        font_dir = PUPPET_SKILL / "resources" / "fonts"
        if font_dir.exists():
            for f in font_dir.iterdir():
                shutil.copy(f, work / f.name)
        cpr.write_ass(work / "lyrics.ass", LYRICS, W, H, {
            "font": "Noto Sans Devanagari",
            "size": 48,
            "margin_v": 255,
            "outline": 2.0,
            "shadow": 3.5,
            "fade_ms": [120, 120],
        })
        cmd = [
            "ffmpeg", "-v", "error", "-y",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
            "-t", f"{DURATION:.3f}", "-i", str(AUDIO_WAV),
            "-vf", "ass=lyrics.ass:fontsdir=.",
            "-map", "0:v", "-map", "1:a",
            "-c:v", "libx264", "-preset", "medium", "-crf", "17",
            "-profile:v", "high", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            "-c:a", "aac", "-b:a", "192k",
            "-af", f"afade=t=in:d=0.3,afade=t=out:st={DURATION - 1.2:.2f}:d=1.2,loudnorm=I=-14:TP=-1.5:LRA=7",
            "-t", f"{DURATION:.3f}", str(OUT_MP4),
        ]
        print(f"Rendering {TOTAL_FRAMES} FULL-MOTION 30 FPS Kakbhushundi Part 2 Frames -> {OUT_MP4}")
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, cwd=str(work))
        t0 = time.time()
        for fidx in range(TOTAL_FRAMES):
            gt = fidx / float(FPS)
            proc.stdin.write(director.frame_at(gt, fidx).tobytes())
            if fidx % 150 == 0 or fidx == TOTAL_FRAMES - 1:
                el = time.time() - t0
                fps_e = (fidx + 1) / max(0.1, el)
                eta = (TOTAL_FRAMES - fidx - 1) / max(0.1, fps_e)
                print(f"  [KAKBHUSHUNDI P2] {fidx + 1}/{TOTAL_FRAMES} ({gt:5.1f}s) | {fps_e:.2f} fps | ETA={eta:.0f}s", flush=True)
        proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"ffmpeg failed with exit code {rc}")
        shutil.copy2(OUT_MP4, OUT_ARTIFACT_MP4)
        mb = OUT_MP4.stat().st_size / (1024 * 1024)
        print(f"SUCCESS! Kakbhushundi Part 2 Full-Motion Puppet Reel ({mb:.2f} MB) -> {OUT_MP4}")
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
