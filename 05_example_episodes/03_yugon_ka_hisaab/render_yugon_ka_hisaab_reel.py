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
PROJECT_DIR = Path.home() / ".gemini" / "antigravity" / "scratch" / "yugon_ka_hisaab"
ARTIFACT_DIR = Path.home() / ".gemini" / "antigravity" / "brain" / "YOUR_BRAIN_SESSION_ID"

sys.path.insert(0, str(PUPPET_SKILL / "scripts"))
sys.path.insert(0, str(ANIM_SKILL / "scripts"))
sys.path.insert(0, str(PROJECT_DIR))

import compose_puppet_reel as cpr
from skeletal_camera_engine import extract_voiceover_envelope
import yuga_skia_rigs as rig

W, H, FPS = 1080, 1920, 30
DURATION = 78.289
TOTAL_FRAMES = int(round(DURATION * FPS))  # 2,349 frames!

VO_WAV = PROJECT_DIR / "vo_yuga.wav"
AUDIO_WAV = PROJECT_DIR / "mixed_yuga_audio.wav"
OUT_MP4 = Path("./output/yugon_ka_hisaab_FULL_MOTION_PUPPET_reel.mp4")
OUT_ARTIFACT_MP4 = ARTIFACT_DIR / "yugon_ka_hisaab_full_motion_puppet_reel.mp4"

# ==============================================================================
# EXACT MILLISECOND-LOCKED SHUDDH DEVANAGARI LYRICS (21 CUES, ASS `\\N` WRAPS!)
# ==============================================================================
LYRICS = [
    {"start": 0.00,  "end": 1.45,  "text": "कलियुग कब ख़त्म होगा?"},
    {"start": 2.00,  "end": 4.20,  "text": "क्या सच में दुनिया जल्द ही\\Nसमाप्त होने वाली है…"},
    {"start": 4.70,  "end": 6.75,  "text": "या अभी कलियुग सिर्फ़ शुरू ही हुआ है?"},
    {"start": 7.48,  "end": 11.55, "text": "सूर्य सिद्धांत और विष्णु पुराण में\\Nचारों युगों का सटीक गणित लिखा है—"},
    {"start": 11.80, "end": 15.65, "text": "जो बिल्कुल 4 : 3 : 2 : 1 के\\Nअनुपात में चलता है।"},
    {"start": 16.08, "end": 19.85, "text": "पहला है सतयुग— 17,28,000 साल,"},
    {"start": 20.18, "end": 22.85, "text": "जब धर्म अपने चारों पैरों पर\\Nअडिग खड़ा था।"},
    {"start": 23.38, "end": 26.95, "text": "दूसरा है त्रेतायुग— 12,96,000 साल,"},
    {"start": 27.15, "end": 28.60, "text": "प्रभु श्री राम का युग।"},
    {"start": 29.10, "end": 32.55, "text": "तीसरा है द्वापरयुग— 8,64,000 साल,"},
    {"start": 32.85, "end": 35.10, "text": "भगवान श्री कृष्ण की लीला का युग।"},
    {"start": 35.34, "end": 39.45, "text": "और चौथा है हमारा कलियुग—\\N4,32,000 साल…"},
    {"start": 39.80, "end": 45.45, "text": "चारों में सबसे छोटा, पर सबसे कठिन युग—\\Nजहाँ धर्म केवल एक पैर पर टिका है।"},
    {"start": 46.00, "end": 50.52, "text": "शास्त्रों के अनुसार कलियुग की शुरुआत\\N3102 BCE में हुई थी—"},
    {"start": 50.80, "end": 54.72, "text": "ठीक उसी दिन, जब श्री कृष्ण ने\\Nधरती से गोलोक प्रस्थान किया।"},
    {"start": 55.15, "end": 59.45, "text": "मतलब आज तक कलियुग के केवल\\N5,127 साल ही बीते हैं…"},
    {"start": 59.80, "end": 63.60, "text": "और अभी 4,26,873 साल बाक़ी हैं!"},
    {"start": 63.95, "end": 66.35, "text": "यानी कलियुग अभी अपने पहले ही चरण में है।"},
    {"start": 66.66, "end": 70.35, "text": "जब अधर्म चरम पर होगा,\\Nतब भगवान कल्कि अवतार लेंगे—"},
    {"start": 70.55, "end": 73.05, "text": "और समय का यह महाचक्र फिर से घूमेगा।"},
    {"start": 73.40, "end": 78.20, "text": "अब कमेंट में ज़रूर बताइए— कलियुग के बाद\\Nक्या होगा, क्या सतयुग वापस आएगा?"},
]

# ==============================================================================
# 12 BESPOKE FULL-MOTION YUGA SCENES + SIGNATURE PUPPET-BHAJAN TRANSITIONS!
# ==============================================================================
SCENES = [
    (0.00,  7.48,  "s01", "cut",         0.0),   # Hook: Cosmic Kaal-Sagar Hourglass + Chaturyuga Wheel + Starry Reflection!
    (7.48,  16.08, "s02", "light_bloom", 0.55),  # Surya Siddhanta Rishi + 4:3:2:1 Proportioned Cosmic Wheel!
    (16.08, 23.38, "s03", "tree_wipe",   0.85),  # Satyug (17,28,000) — Golden Lotus Sanctuary & 4-Legged Dharma Bull!
    (23.38, 29.10, "s04", "diya_fade",   0.65),  # Treta Yug (12,96,000) — Ayodhya Sri Ram & 3-Legged Dharma Bull!
    (29.10, 35.34, "s05", "cut",         0.0),   # Dwapar Yug (8,64,000) — Sri Krishna & 2-Legged Dharma Bull!
    (35.34, 46.00, "s06", "diya_fade",   0.70),  # Kaliyug (4,32,000) — Eclipse Storm & 1-Legged Trembling Dharma Bull!
    (46.00, 54.70, "s07", "light_bloom", 0.55),  # 3102 BCE — Sri Krishna Ascending to Golok in Heavenly Light!
    (54.70, 59.80, "s08", "cut",         0.0),   # Signature Macro Close-Up: Golden Hourglass (5,127 Years Elapsed!)
    (59.80, 66.66, "s09", "light_bloom", 0.50),  # Mind-Blowing Reveal: 4,26,873 Years Still Remaining (1.18% Dial)!
    (66.66, 70.34, "s10", "diya_fade",   0.65),  # Climax: Bhagwan Kalki Avatar Riding White Steed Devadatta!
    (70.34, 73.40, "s11", "tree_wipe",   0.80),  # Mahachakra Rebirth — Wheel Turns Back to Golden Satyug!
    (73.40, 78.29, "s12", "crossfade",   0.65),  # Cosmic Dawn Kaal-Sagar Finale + Kalki + Hourglass + Floating Diyas!
]


def _clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, v))


def _ease(u: float) -> float:
    u = _clamp(u)
    return u * u * (3.0 - 2.0 * u)


class YugaPuppetDirector:
    def __init__(self):
        print("Extracting voiceover RMS envelope for audio-reactive puppet acting...", flush=True)
        self.vo_env = extract_voiceover_envelope(str(VO_WAV), fps=FPS, total_frames=TOTAL_FRAMES)

        self.surface = skia.Surface(W, H)
        self._info = skia.ImageInfo.Make(W, H, skia.ColorType.kRGBA_8888_ColorType, skia.AlphaType.kUnpremul_AlphaType)
        self._buf = np.zeros((H, W, 4), dtype=np.uint8)

        self.stage_look = cpr.StageLook(W, H, {
            "stage_ledge": {"enabled": True, "height": 0.18},
            "grain": 0.065, "vignette": 0.36, "lamp_flicker": 0.024, "warmth": 0.06,
        })
        self.tree_disc = cpr.make_tree_disc(int(H * 0.62))
        self.overlays = cpr.Overlays(W, H, seed=26)
        self.refl_s01 = cpr.Reflection({"mode": "cosmic", "waterline": 0.565, "stars": 30}, W, H, seed=261)
        self.refl_s12 = cpr.Reflection({"mode": "cosmic", "waterline": 0.565, "stars": 36}, W, H, seed=269)

        rng = np.random.default_rng(20261216)
        self.embers = [(rng.uniform(40, W - 40), rng.uniform(0, 1.0), rng.uniform(28, 72), rng.uniform(3.5, 9.0), rng.uniform(0, 6.28)) for _ in range(32)]
        self.stars = [(rng.uniform(35, W - 35), rng.uniform(45, H * 0.52), rng.uniform(0, 6.28), rng.uniform(1.6, 3.6), rng.random() < 0.42) for _ in range(46)]

    def _draw_skia_embers(self, canvas: skia.Canvas, t: float, tint: str = "#ffd26e"):
        for x0, ph, spd, rad, wph in self.embers:
            u = (ph + t * (spd / H)) % 1.0
            y = H * 0.82 - u * (H * 0.78)
            x = x0 + 24.0 * math.sin(t * 1.4 + wph)
            a = int(165 * math.sin(u * math.pi))
            p = skia.Paint(AntiAlias=True)
            p.setShader(skia.GradientShader.MakeRadial(center=(x, y), radius=rad * 2.2, colors=[rig._c("#fff6d4", a), rig._c(tint, int(a * 0.5)), rig._c(tint, 0)], positions=[0.0, 0.45, 1.0]))
            canvas.drawCircle(x, y, rad * 2.2, p)

    def _draw_skia_stars(self, canvas: skia.Canvas, t: float, max_y: float = 0.52):
        for sx, sy, ph, sz, is_cross in self.stars:
            if sy > H * max_y:
                continue
            tw = 0.45 + 0.55 * math.sin(t * 2.6 + ph)
            a = int(235 * tw)
            if is_cross:
                p = rig._ink(2.0, "#eef6ff", a)
                L = sz * 3.0
                canvas.drawLine(sx - L, sy, sx + L, sy, p)
                canvas.drawLine(sx, sy - L, sx, sy + L, p)
            else:
                canvas.drawCircle(sx, sy, sz, skia.Paint(AntiAlias=True, Color=rig._c("#fff6dd", a)))

    def _surface_to_rgb_f32(self) -> np.ndarray:
        img = self.surface.makeImageSnapshot()
        img.readPixels(self._info, self._buf, W * 4)
        return self._buf[:, :, :3].astype(np.float32)

    def render_scene(self, scene_id: str, t: float, u: float, audio: float) -> np.ndarray:
        canvas = self.surface.getCanvas()
        canvas.clear(skia.ColorBLACK)

        # ----------------------------------------------------------------------
        # SCENE 01 (0.00–7.48s): HOOK — KAAL-SAGAR COSMIC HOURGLASS + CHATURYUGA WHEEL + REFLECTION!
        # ----------------------------------------------------------------------
        if scene_id == "s01":
            wl = 0.565
            hy = H * wl
            rig.draw_kaal_sagar_set(canvas, W, H, t, horizon_y=wl, dawn=False)
            self._draw_skia_stars(canvas, t, max_y=0.48)

            # Giant Ornate Golden Sand Hourglass on Left & Spinning Chaturyuga Wheel on Right!
            rig.draw_cosmic_hourglass(canvas, 310, hy - 225 + 10 * math.sin(t * 2.2), h=360, t=t, elapsed_frac=0.05)
            rig.draw_chaturyuga_wheel(canvas, 755, hy - 225 + 10 * math.cos(t * 2.0), r=185, t=t, highlight_idx=3, spin_speed=16.0)
            rig.draw_control_rod(canvas, 310, hy - 65, bottom_y=hy + 220, tilt_dx=-10, w=4.4)
            rig.draw_control_rod(canvas, 755, hy - 55, bottom_y=hy + 220, tilt_dx=10, w=4.4)

            self._draw_skia_embers(canvas, t)
            rgb = self._surface_to_rgb_f32()
            return self.refl_s01.apply(rgb, t)

        # ----------------------------------------------------------------------
        # SCENE 02 (7.48–16.08s): SURYA SIDDHANTA RISHI + EXACT 4 : 3 : 2 : 1 WHEEL!
        # ----------------------------------------------------------------------
        elif scene_id == "s02":
            rig.draw_era_courtyard_set(canvas, W, H, t, era="dwapar")
            self._draw_skia_stars(canvas, t, max_y=0.44)
            fy = H * 0.805

            # Highlight sectors sequentially during 11.8..15.6s ("चार, तीन, दो और एक"!)
            hi = -1
            if u > 0.52:
                step = int(_clamp((u - 0.52) / 0.44) * 4.0)
                hi = min(3, step)
            rig.draw_chaturyuga_wheel(canvas, 685, 865, r=245, t=t, highlight_idx=hi, spin_speed=10.0)

            # Glowing Golden Ratio Plaque safely below subtitle safe-zone!
            if u > 0.44:
                rig.draw_number_plaque(canvas, "4 : 3 : 2 : 1", 685, 535, size=62, accent="#ffd648", alpha=_ease((u - 0.44) / 0.16), sub_tag="CHATURYUGA RATIO")

            # Wise Vedic Astronomer Rishi holding glowing Surya Siddhanta scroll pointing to wheel!
            rig.draw_deity_puppet(
                canvas, "rishi", 265, fy, t, facing=1, scale=1.28,
                torso_tilt=6, head_tilt=-4,
                sh_back=38, el_back=34,
                sh_front=76 + 12 * audio, el_front=22,
                prop="scroll", draw_rods=True, halo_boost=1.3
            )
            self._draw_skia_embers(canvas, t)
            return self._surface_to_rgb_f32()

        # ----------------------------------------------------------------------
        # SCENE 03 (16.08–23.38s): SATYUG — 17,28,000 YEARS & DHARMA BULL ON ALL 4 LEGS!
        # ----------------------------------------------------------------------
        elif scene_id == "s03":
            rig.draw_satyug_golden_tapovan_set(canvas, W, H, t)
            fy = H * 0.805

            # Giant Golden Satyug Sun-Halo + Crisp Numeric Plaque
            rig.draw_sun_halo(canvas, 540, 745, r=195, rot_deg=t * 10.0, glow_boost=1.35, tint="#ffe478")
            rig.draw_number_plaque(canvas, "17,28,000", 540, 545, size=76, accent="#ffe066", alpha=_ease(u / 0.18), sub_tag="SATYUG  •  4 LEGS OF DHARMA")

            # Sacred Pearl-White Dharma Bull standing proud & unshakable on ALL 4 LEGS!
            rig.draw_dharma_bull(canvas, 540, fy - 4, t, legs_standing=4, facing=1, scale=1.46, draw_rods=True)
            self._draw_skia_embers(canvas, t, tint="#fff2a8")
            return self._surface_to_rgb_f32()

        # ----------------------------------------------------------------------
        # SCENE 04 (23.38–29.10s): TRETA YUG — 12,96,000 YEARS, PRABHU SRI RAM & 3 LEGS OF DHARMA!
        # ----------------------------------------------------------------------
        elif scene_id == "s04":
            rig.draw_era_courtyard_set(canvas, W, H, t, era="treta")
            fy = H * 0.805

            rig.draw_number_plaque(canvas, "12,96,000", 540, 545, size=76, accent="#ffaa38", alpha=_ease(u / 0.18), sub_tag="TRETA YUG  •  3 LEGS OF DHARMA")

            # Prabhu Sri Ram standing left holding Golden Kodanda Bow!
            rig.draw_deity_puppet(
                canvas, "rama", 300, fy, t, facing=1, scale=1.32,
                torso_tilt=3, sh_back=24, el_back=26, sh_front=64 + 8 * audio, el_front=24,
                prop="bow", draw_rods=True, halo_boost=1.45
            )
            # Sacred Dharma Bull standing right on 3 legs!
            rig.draw_dharma_bull(canvas, 760, fy - 4, t, legs_standing=3, facing=-1, scale=1.18, draw_rods=True)
            self._draw_skia_embers(canvas, t, tint="#ffba52")
            return self._surface_to_rgb_f32()

        # ----------------------------------------------------------------------
        # SCENE 05 (29.10–35.34s): DWAPAR YUG — 8,64,000 YEARS, SRI KRISHNA & 2 LEGS OF DHARMA!
        # ----------------------------------------------------------------------
        elif scene_id == "s05":
            rig.draw_era_courtyard_set(canvas, W, H, t, era="dwapar")
            self._draw_skia_stars(canvas, t, max_y=0.40)
            fy = H * 0.805

            rig.draw_number_plaque(canvas, "8,64,000", 540, 545, size=78, accent="#78c4ff", alpha=_ease(u / 0.18), sub_tag="DWAPAR YUG  •  2 LEGS OF DHARMA")

            # Bhagwan Sri Krishna standing left playing golden Bansuri flute with peacock crown!
            rig.draw_deity_puppet(
                canvas, "krishna", 300, fy, t, facing=1, scale=1.32,
                torso_tilt=4, head_tilt=4, sh_back=56, el_back=62, sh_front=68 + 8 * math.sin(t * 2.5), el_front=54,
                prop="flute", draw_rods=True, halo_boost=1.45
            )
            # Sacred Dharma Bull standing right on 2 legs!
            rig.draw_dharma_bull(canvas, 760, fy - 4, t, legs_standing=2, facing=-1, scale=1.18, draw_rods=True)
            self._draw_skia_embers(canvas, t, tint="#9ecbff")
            return self._surface_to_rgb_f32()

        # ----------------------------------------------------------------------
        # SCENE 06 (35.34–46.00s): KALIYUG — 4,32,000 YEARS & DHARMA BULL ON 1 TREMBLING LEG!
        # ----------------------------------------------------------------------
        elif scene_id == "s06":
            rig.draw_kaliyug_eclipse_set(canvas, W, H, t, storm=1.0)
            self._draw_skia_stars(canvas, t, max_y=0.38)
            fy = H * 0.805

            rig.draw_number_plaque(canvas, "4,32,000", 460, 545, size=78, accent="#ff5a36", alpha=_ease(u / 0.15), sub_tag="KALIYUG  •  ONLY 1 LEG OF DHARMA")

            # Sacred Dharma Bull balancing precariously on 1 single trembling leg under crimson eclipse!
            rig.draw_dharma_bull(canvas, 540, fy - 4, t, legs_standing=1, facing=1, scale=1.44, draw_rods=True)
            self._draw_skia_embers(canvas, t, tint="#ff5a24")
            return self._surface_to_rgb_f32()

        # ----------------------------------------------------------------------
        # SCENE 07 (46.00–54.70s): 3102 BCE — SRI KRISHNA DEPARTS EARTH FOR GOLOK!
        # ----------------------------------------------------------------------
        elif scene_id == "s07":
            rig.draw_era_courtyard_set(canvas, W, H, t, era="dwapar")
            self._draw_skia_stars(canvas, t, max_y=0.44)
            fy = H * 0.805

            # Descending Column of Pure Celestial Golok Light lifting Sri Krishna gracefully skyward!
            asc = _ease(_clamp((u - 0.25) / 0.72))
            p_col = skia.Paint(AntiAlias=True)
            p_col.setShader(skia.GradientShader.MakeLinear(points=[(540, 380), (540, fy)], colors=[rig._c("#fff9d6", 195), rig._c("#ffe078", 110), rig._c("#ffe078", 0)], positions=[0.0, 0.55, 1.0]))
            beam = skia.Path(); beam.moveTo(435, 380); beam.lineTo(645, 380); beam.lineTo(750, fy); beam.lineTo(330, fy); beam.close()
            canvas.drawPath(beam, p_col)

            rig.draw_number_plaque(canvas, "3102 BCE", 540, 540, size=76, accent="#ffe066", alpha=_ease(u / 0.16), sub_tag="KALIYUG BEGINS  •  GOLOK PRASHTHAN")

            # Bhagwan Sri Krishna ascending peacefully inside celestial white-gold cloud halo!
            ky = fy - 30 - 210 * asc
            for cx_c, cy_c, rx_c, ry_c in [(445, ky + 18, 95, 28), (540, ky + 24, 130, 34), (635, ky + 18, 95, 28)]:
                canvas.drawOval(skia.Rect.MakeXYWH(cx_c - rx_c, cy_c - ry_c, rx_c * 2, ry_c * 2), rig._shade("#fff8dc", "#9cb8e8", cx_c - rx_c, cy_c - ry_c, cx_c + rx_c, cy_c + ry_c, 210))
            rig.draw_deity_puppet(
                canvas, "krishna", 540, ky, t, facing=1, scale=1.22,
                sh_back=34, el_back=36, sh_front=64, el_front=44,
                prop="flute", draw_rods=True, halo_boost=1.65
            )
            self._draw_skia_embers(canvas, t, tint="#fff2a8")
            return self._surface_to_rgb_f32()

        # ----------------------------------------------------------------------
        # SCENE 08 (54.70–59.80s): SIGNATURE MACRO CLOSE-UP — GOLDEN HOURGLASS (ONLY 5,127 YEARS!)
        # ----------------------------------------------------------------------
        elif scene_id == "s08":
            # Plain warm glowing amber backlit parchment macro stage (exact puppet-bhajan style!)
            p_bg = skia.Paint(AntiAlias=True)
            p_bg.setShader(skia.GradientShader.MakeRadial(center=(W * 0.5, H * 0.58), radius=W * 0.90, colors=[rig._c("#fff0b8"), rig._c("#d6842c"), rig._c("#66280c")], positions=[0.0, 0.54, 1.0]))
            canvas.drawRect(skia.Rect.MakeWH(W, H), p_bg)

            # Giant Oversized Ornate Golden Sand Hourglass centered right-of-middle!
            rig.draw_cosmic_hourglass(canvas, 650, 1075, h=690, t=t, elapsed_frac=0.04)

            # Articulated Macro Vedic Astronomer Forearm & Hand gesturing toward the tiny bottom sand mound!
            sw = 12 * math.sin(t * 2.6) + 10 * audio
            ox, oy = -20.0, 1185.0 + sw
            canvas.save(); canvas.translate(ox, oy); canvas.rotate(-6)
            arm = skia.Path(); arm.moveTo(0, -56); arm.lineTo(315, -38); arm.lineTo(315, 38); arm.lineTo(0, 56); arm.close()
            canvas.drawPath(arm, rig._shade("#d49c6a", "#8f5c34", 0, -56, 315, 56)); canvas.drawPath(arm, rig._ink(4.0))
            canvas.drawLine(25, 0, 285, 0, rig._dots(3.8, 13.0))
            canvas.drawRect(skia.Rect.MakeXYWH(278, -40, 22, 80), rig._shade("#f5c242", "#9e5c10", 278, -40, 300, 40))
            canvas.drawRect(skia.Rect.MakeXYWH(302, -40, 18, 80), skia.Paint(AntiAlias=True, Color=rig._c("#b81e12")))
            rig.draw_rivet(canvas, 320, 0, 7.0)
            # Pointing Hand with extended index finger!
            hd = skia.Path()
            hd.moveTo(320, -34); hd.lineTo(445, -24); hd.quadTo(465, -14, 445, -4); hd.lineTo(378, 2)
            hd.quadTo(395, 22, 365, 36); hd.quadTo(340, 42, 320, 34); hd.close()
            canvas.drawPath(hd, rig._shade("#d49c6a", "#8f5c34", 320, -34, 465, 42)); canvas.drawPath(hd, rig._ink(3.6))
            canvas.restore()
            rig.draw_control_rod(canvas, 298, oy + 2, bottom_y=H, tilt_dx=-16, w=6.0)

            # Crisp Golden Numeric Plaque cleanly below subtitle zone!
            rig.draw_number_plaque(canvas, "5,127", 540, 545, size=82, accent="#ffd84a", alpha=_ease(u / 0.20), sub_tag="YEARS ELAPSED  •  ONLY 1.18%")
            self._draw_skia_embers(canvas, t)
            return self._surface_to_rgb_f32()

        # ----------------------------------------------------------------------
        # SCENE 09 (59.80–66.66s): MIND-BLOWING COUNTDOWN — 4,26,873 YEARS STILL REMAINING!
        # ----------------------------------------------------------------------
        elif scene_id == "s09":
            rig.draw_kaliyug_eclipse_set(canvas, W, H, t, storm=0.85)
            self._draw_skia_stars(canvas, t, max_y=0.45)

            # Giant Cosmic Progress Ring showing 1.18% Elapsed (Crimson) vs 98.82% Remaining (Blazing Gold)!
            cx, cy, rr = 540, 1085, 310
            rect = skia.Rect.MakeXYWH(cx - rr, cy - rr, rr * 2, rr * 2)
            canvas.drawCircle(cx, cy, rr + 24, rig._dots(3.2, 12.0, "#ffe4a0", 160))
            # 98.82% blazing gold remaining arc
            sweep_gold = 354.0 * _ease(_clamp(u / 0.45))
            canvas.drawArc(rect, -84.0, sweep_gold, False, rig._ink(28.0, "#ffcf48", 235))
            canvas.drawArc(rect, -84.0, sweep_gold, False, rig._dots(4.2, 14.0, "#ffffff", 235))
            # Tiny 1.18% elapsed crimson sliver at 12 o'clock
            canvas.drawArc(rect, -90.0, 6.0, False, rig._ink(30.0, "#ff2a14", 250))

            # Center Glowing Live Hourglass inside the Progress Ring!
            rig.draw_cosmic_hourglass(canvas, cx, cy, h=420, t=t, elapsed_frac=0.012)

            # Giant Blazing Countdown Number Plaque!
            rig.draw_number_plaque(canvas, "4,26,873", 540, 560, size=86, accent="#ffcf38", alpha=_ease(u / 0.16), sub_tag="YEARS LEFT IN KALIYUG (98.8%)")
            self._draw_skia_embers(canvas, t, tint="#ffae24")
            return self._surface_to_rgb_f32()

        # ----------------------------------------------------------------------
        # SCENE 10 (66.66–70.34s): CLIMAX — BHAGWAN KALKI AVATAR ON WHITE STEED DEVADATTA!
        # ----------------------------------------------------------------------
        elif scene_id == "s10":
            rig.draw_kaliyug_eclipse_set(canvas, W, H, t, storm=1.2)
            self._draw_skia_stars(canvas, t, max_y=0.42)
            fy = H * 0.805

            # Dramatic Lightning Bolt cracking the dark Kaliyug sky behind Kalki Avatar!
            if math.sin(t * 18.0) > -0.2:
                lt = skia.Path(); lt.moveTo(790, 380); lt.lineTo(725, 560); lt.lineTo(775, 620); lt.lineTo(680, 840)
                canvas.drawPath(lt, rig._ink(16.0, "#ffae24", 130))
                canvas.drawPath(lt, rig._ink(4.5, "#ffffff", 245))

            # HEROIC BHAGWAN KALKI AVATAR leaping across stage on prancing white stallion Devadatta!
            ent = _ease(_clamp(u / 0.55))
            kx = 280 + 265 * ent
            rig.draw_kalki_on_devadatta(
                canvas, kx, fy, t, facing=1, scale=1.36,
                sword_swing=18.0 * math.sin(t * 7.0) + 12.0 * audio,
                draw_rods=True
            )
            self._draw_skia_embers(canvas, t, tint="#ffae24")
            return self._surface_to_rgb_f32()

        # ----------------------------------------------------------------------
        # SCENE 11 (70.34–73.40s): MAHACHAKRA REBIRTH — TIME WHEEL TURNS BACK TO GOLDEN SATYUG!
        # ----------------------------------------------------------------------
        elif scene_id == "s11":
            rig.draw_satyug_golden_tapovan_set(canvas, W, H, t)
            # Giant Fast-Spinning Golden Chaturyuga Wheel radiating pure Satyug rebirth light!
            rig.draw_chaturyuga_wheel(canvas, 540, 1020, r=320, t=t, highlight_idx=0, spin_speed=52.0)
            rig.draw_number_plaque(canvas, "43,20,000", 540, 545, size=76, accent="#ffe470", alpha=_ease(u / 0.25), sub_tag="1 MAHAYUGA  •  CYCLE REBORN")
            self._draw_skia_embers(canvas, t, tint="#fff5b8")
            return self._surface_to_rgb_f32()

        # ----------------------------------------------------------------------
        # SCENE 12 (73.40–78.29s): COSMIC DAWN KAAL-SAGAR FINALE + KALKI + FLOATING DIYAS!
        # ----------------------------------------------------------------------
        else:
            wl = 0.565
            hy = H * wl
            rig.draw_kaal_sagar_set(canvas, W, H, t, horizon_y=wl, dawn=True)
            self._draw_skia_stars(canvas, t, max_y=0.44)

            # Giant Radiant Golden Chaturyuga Wheel rising behind Dawn Horizon!
            rig.draw_chaturyuga_wheel(canvas, 540, hy - 235, r=215, t=t, highlight_idx=-1, spin_speed=14.0)
            # Cosmic Golden Hourglass on left + Heroic Kalki on White Steed Devadatta on right!
            rig.draw_cosmic_hourglass(canvas, 200, hy - 180 + 8 * math.sin(t * 2.2), h=290, t=t, elapsed_frac=0.012)
            rig.draw_kalki_on_devadatta(
                canvas, 735, hy - 12, t, facing=-1, scale=0.92,
                sword_swing=10 * math.sin(t * 3.8), draw_rods=True, rod_bottom_y=hy + 220
            )

            self._draw_skia_embers(canvas, t)
            rgb = self._surface_to_rgb_f32()
            rgb = self.refl_s12.apply(rgb, t)
            rgb = self.overlays.draw(rgb, ["floating_diyas"], t, t)
            return rgb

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
    director = YugaPuppetDirector()

    if preview_mode:
        times = [2.0, 13.5, 16.08, 19.5, 26.2, 32.0, 41.0, 50.5, 57.5, 62.5, 68.5, 70.34, 72.0, 75.5, 77.2]
        pdir = PROJECT_DIR / "previews"
        pdir.mkdir(exist_ok=True)
        thumbs = []
        t0 = time.time()
        for tt in times:
            fidx = min(TOTAL_FRAMES - 1, int(round(tt * FPS)))
            img = director.frame_at(tt, fidx)
            pil = Image.fromarray(img)
            pil.save(pdir / f"yg_t{tt:05.2f}.png")
            thumbs.append(pil.resize((W // 3, H // 3), Image.Resampling.LANCZOS))
        cols, rows = 5, 3
        sheet = Image.new("RGB", (cols * (W // 3), rows * (H // 3)), (10, 8, 6))
        for k, th in enumerate(thumbs):
            sheet.paste(th, ((k % cols) * (W // 3), (k // cols) * (H // 3)))
        sheet_p = ARTIFACT_DIR / "yugon_ka_hisaab_preview_sheet.jpg"
        sheet.save(sheet_p, quality=92)
        print(f"Rendered 15 Yugon ka Hisaab preview frames in {time.time() - t0:.2f}s -> {sheet_p}")
        return

    work = Path(tempfile.mkdtemp(prefix="yugon_hisaab_"))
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
        print(f"Rendering {TOTAL_FRAMES} FULL-MOTION 30 FPS Yugon ka Hisaab Frames -> {OUT_MP4}")
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, cwd=str(work))
        t0 = time.time()
        for fidx in range(TOTAL_FRAMES):
            gt = fidx / float(FPS)
            proc.stdin.write(director.frame_at(gt, fidx).tobytes())
            if fidx % 150 == 0 or fidx == TOTAL_FRAMES - 1:
                el = time.time() - t0
                fps_e = (fidx + 1) / max(0.1, el)
                eta = (TOTAL_FRAMES - fidx - 1) / max(0.1, fps_e)
                print(f"  [YUGON KA HISAAB] {fidx + 1}/{TOTAL_FRAMES} ({gt:5.1f}s) | {fps_e:.2f} fps | ETA={eta:.0f}s", flush=True)
        proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"ffmpeg failed with exit code {rc}")
        shutil.copy2(OUT_MP4, OUT_ARTIFACT_MP4)
        mb = OUT_MP4.stat().st_size / (1024 * 1024)
        print(f"SUCCESS! Yugon ka Hisaab Full-Motion Puppet Reel ({mb:.2f} MB) -> {OUT_MP4}")
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
