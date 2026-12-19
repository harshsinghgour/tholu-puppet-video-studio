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

# Hook into puppet-bhajan-reel & kathamotion-animator studio modules!
PUPPET_SKILL = Path.home() / ".gemini" / "config" / "skills" / "puppet-bhajan-reel"
ANIM_SKILL = Path.home() / ".gemini" / "config" / "skills" / "kathamotion-animator"
PROJECT_DIR = Path.home() / ".gemini" / "antigravity" / "scratch" / "trishul_rahasya"
ARTIFACT_DIR = Path.home() / ".gemini" / "antigravity" / "brain" / "YOUR_BRAIN_SESSION_ID"

sys.path.insert(0, str(PUPPET_SKILL / "scripts"))
sys.path.insert(0, str(ANIM_SKILL / "scripts"))
sys.path.insert(0, str(PROJECT_DIR))

import compose_puppet_reel as cpr
from skeletal_camera_engine import extract_voiceover_envelope
import trishul_skia_rigs as rig

W, H, FPS = 1080, 1920, 30
DURATION = 79.726
TOTAL_FRAMES = int(round(DURATION * FPS))  # 2,392 frames!

VO_WAV = PROJECT_DIR / "vo_trishul.wav"
AUDIO_WAV = PROJECT_DIR / "mixed_trishul_audio.wav"
OUT_MP4 = Path("./output/trishul_ka_rahasya_FULL_MOTION_PUPPET_reel.mp4")
OUT_ARTIFACT_MP4 = ARTIFACT_DIR / "trishul_ka_rahasya_full_motion_puppet_reel.mp4"

# ==============================================================================
# EXACT MILLISECOND-LOCKED SHUDDH DEVANAGARI LYRICS (22 CUES, ZERO-TYPO HARFBUZZ!)
# ==============================================================================
LYRICS = [
    {"start": 0.00,  "end": 2.35,  "text": "शिव जी का त्रिशूल आख़िर बना कैसे था?"},
    {"start": 2.70,  "end": 6.15,  "text": "ज़्यादातर लोग सोचते हैं कि त्रिशूल\\Nसिर्फ़ महादेव का एक हथियार है…"},
    {"start": 6.42,  "end": 10.78, "text": "पर इसका असली रहस्य खुद सूर्य देव के\\Nजलते हुए तेज से जुड़ा है!"},
    {"start": 11.12, "end": 13.28, "text": "विष्णु पुराण और मत्स्य पुराण के अनुसार,"},
    {"start": 13.30, "end": 17.95, "text": "देवशिल्पी विश्वकर्मा की पुत्री देवी संज्ञा का\\Nविवाह सूर्य देव से हुआ था।"},
    {"start": 18.00, "end": 20.38, "text": "लेकिन सूर्य देव की अग्नि इतनी प्रचंड थी—"},
    {"start": 20.42, "end": 22.90, "text": "कि स्वयं देवी संज्ञा भी उसे सहन नहीं कर पाईं।"},
    {"start": 23.40, "end": 26.70, "text": "तब विश्वकर्मा ने सूर्य देव को\\Nअपने दिव्य भ्रमि चक्र पर चढ़ाया…"},
    {"start": 27.10, "end": 30.22, "text": "और उनके तेज का आठवाँ हिस्सा\\Nछीलकर अलग कर दिया।"},
    {"start": 30.66, "end": 33.36, "text": "पर सूर्य से झड़ा वह असीम तेज\\Nबेकार नहीं गया!"},
    {"start": 33.84, "end": 39.22, "text": "उसी दहकते सूर्य-तेज से विश्वकर्मा ने\\Nब्रह्मांड के सबसे महाशक्तिशाली अस्त्र गढ़े—"},
    {"start": 39.60, "end": 41.58, "text": "भगवान विष्णु के लिए सुदर्शन चक्र,"},
    {"start": 41.85, "end": 43.20, "text": "कार्तिकेय के लिए शक्ति…"},
    {"start": 43.40, "end": 46.42, "text": "और देवाधिदेव महादेव के लिए प्रचंड त्रिशूल!"},
    {"start": 46.80, "end": 49.42, "text": "लेकिन शिव पुराण एक और गहरा सत्य बताता है।"},
    {"start": 49.70, "end": 53.06, "text": "त्रिशूल के यह तीन शूल\\Nकेवल धातु की नोक नहीं हैं…"},
    {"start": 53.08, "end": 56.66, "text": "यह ब्रह्मांड के तीन गुण—\\Nसत्व, रजस और तमस—"},
    {"start": 56.66, "end": 61.08, "text": "और तीनों कालों—\\Nभूत, वर्तमान और भविष्य— का प्रतीक हैं!"},
    {"start": 61.08, "end": 65.52, "text": "जिसमें सृष्टि, स्थिति और संहार…\\Nतीनों एक साथ समाहित हैं।"},
    {"start": 65.52, "end": 69.25, "text": "और इन तीनों पर नियंत्रण सिर्फ़\\Nकालों के काल, महाकाल का है।"},
    {"start": 69.25, "end": 74.50, "text": "इसीलिए महादेव त्रिशूल क्रोध में नहीं…\\Nबल्कि अहंकार का अंत करने के लिए उठाते हैं।"},
    {"start": 74.55, "end": 79.68, "text": "अब कमेंट में ज़रूर बताइए— त्रिशूल, पिनाक\\Nऔर सुदर्शन में सबसे शक्तिशाली कौन है?"},
]

# ==============================================================================
# 12 BESPOKE FULL-MOTION SCENES + SIGNATURE PUPPET-BHAJAN TRANSITIONS!
# ==============================================================================
SCENES = [
    (0.00,  6.42,  "s01", "cut",         0.0),   # Hook: Kailash Mansarovar Mahadev + Blazing Trishul + Cosmic Reflection!
    (6.42,  11.12, "s02", "light_bloom", 0.55),  # Surya Dev's Blazing Solar Fire Secret -> Trishul silhouette!
    (11.12, 18.00, "s03", "tree_wipe",   0.85),  # Vishwakarma blessing Devi Sanjna & Surya Dev marriage in Surya-Lok!
    (18.00, 23.40, "s04", "cut",         0.0),   # Unbearable Solar Heat — Devi Sanjna overwhelmed!
    (23.40, 30.66, "s05", "diya_fade",   0.70),  # Vishwakarma mounts Surya Dev on spinning Bhrami Chakra!
    (30.66, 35.75, "s06", "cut",         0.0),   # Signature Macro Forging Close-Up: Vishwakarma Hammer forging Molten Trishul!
    (35.75, 43.40, "s07", "light_bloom", 0.50),  # Forging Universe's Greatest Astras: Vishnu Sudarshana + Kartikeya Shakti!
    (43.40, 46.80, "s08", "light_bloom", 0.45),  # Climax Reveal: Vishwakarma presents Molten Trishul to Mahadev!
    (46.80, 56.66, "s09", "diya_fade",   0.75),  # Shiva Purana Cosmic Truth: Giant 3-Prong Sattva–Rajas–Tamas Trishul!
    (56.66, 65.52, "s10", "crossfade",   0.55),  # Bhoot–Vartamaan–Bhavishya + Srishti–Sthiti–Sanhaar Kaal-Chakra Mahakaal!
    (65.52, 74.55, "s11", "tree_wipe",   0.85),  # Mahakaal on Kailash dissolving Ahankaar (Ego) into golden stardust!
    (74.55, 79.73, "s12", "crossfade",   0.65),  # Viral Finale Debate: Pinaka vs Trishul vs Sudarshana over Cosmic Lake + Diyas!
]


def _clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, v))


def _ease(u: float) -> float:
    u = _clamp(u)
    return u * u * (3.0 - 2.0 * u)


class TrishulPuppetDirector:
    def __init__(self):
        print("Extracting voiceover RMS envelope for audio-reactive puppet acting...", flush=True)
        self.vo_env = extract_voiceover_envelope(str(VO_WAV), fps=FPS, total_frames=TOTAL_FRAMES)

        self.surface = skia.Surface(W, H)
        self._info = skia.ImageInfo.Make(W, H, skia.ColorType.kRGBA_8888_ColorType, skia.AlphaType.kUnpremul_AlphaType)
        self._buf = np.zeros((H, W, 4), dtype=np.uint8)

        # Signature backlit oiled parchment stage look, dark wooden ledge (bottom 18%), reflections & floating diyas!
        self.stage_look = cpr.StageLook(W, H, {
            "stage_ledge": {"enabled": True, "height": 0.18},
            "grain": 0.065, "vignette": 0.36, "lamp_flicker": 0.024, "warmth": 0.06,
        })
        self.tree_disc = cpr.make_tree_disc(int(H * 0.62))
        self.overlays = cpr.Overlays(W, H, seed=25)
        self.refl_s01 = cpr.Reflection({"mode": "cosmic", "waterline": 0.565, "stars": 28}, W, H, seed=21)
        self.refl_s12 = cpr.Reflection({"mode": "cosmic", "waterline": 0.565, "stars": 32}, W, H, seed=29)

        rng = np.random.default_rng(20261212)
        self.embers = [(rng.uniform(40, W - 40), rng.uniform(0, 1.0), rng.uniform(28, 72), rng.uniform(3.5, 9.0), rng.uniform(0, 6.28)) for _ in range(30)]
        self.stars = [(rng.uniform(35, W - 35), rng.uniform(45, H * 0.50), rng.uniform(0, 6.28), rng.uniform(1.6, 3.6), rng.random() < 0.42) for _ in range(44)]
        self.sparks = [(rng.uniform(-2.6, 0.4), rng.uniform(95, 360), rng.uniform(0.7, 1.8), rng.uniform(3.0, 7.0)) for _ in range(32)]

    def _draw_skia_embers(self, canvas: skia.Canvas, t: float, tint: str = "#ffd26e"):
        for x0, ph, spd, rad, wph in self.embers:
            u = (ph + t * (spd / H)) % 1.0
            y = H * 0.82 - u * (H * 0.78)
            x = x0 + 26.0 * math.sin(t * 1.4 + wph)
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

    def _draw_solar_sparks(self, canvas: skia.Canvas, ox: float, oy: float, t: float, spread: float = 1.0, dir_x: float = 1.0):
        for ang0, rmax, spd, sz in self.sparks:
            u = (t * spd * 0.9 + abs(ang0)) % 1.0
            ang = ang0 * spread
            sx = ox + dir_x * math.cos(ang) * rmax * u
            sy = oy + math.sin(ang) * rmax * u + 125.0 * (u * u)
            a = int(245 * (1.0 - u))
            canvas.drawLine(sx, sy, sx - dir_x * math.cos(ang) * 16.0, sy - math.sin(ang) * 16.0, rig._ink(sz * 0.65, "#fff2a8", a))
            canvas.drawCircle(sx, sy, sz * 0.7, skia.Paint(AntiAlias=True, Color=rig._c("#ff9c24", a)))

    def _surface_to_rgb_f32(self) -> np.ndarray:
        img = self.surface.makeImageSnapshot()
        img.readPixels(self._info, self._buf, W * 4)
        return self._buf[:, :, :3].astype(np.float32)

    def render_scene(self, scene_id: str, t: float, u: float, audio: float) -> np.ndarray:
        canvas = self.surface.getCanvas()
        canvas.clear(skia.ColorBLACK)

        # ----------------------------------------------------------------------
        # SCENE 01 (0.00–6.42s): HOOK — MAHADEV ON KAILASH MANSAROVAR + BLAZING TRISHUL + COSMIC REFLECTION!
        # ----------------------------------------------------------------------
        if scene_id == "s01":
            wl = 0.565
            hy = H * wl
            rig.draw_kailash_cosmic_lake_set(canvas, W, H, t, horizon_y=wl, dawn_amber=False)
            self._draw_skia_stars(canvas, t, max_y=0.48)

            # Towering Cosmic Mahadev standing heroically on Lake Mansarovar shore gesturing toward blazing Hero Trishul!
            rig.draw_character_puppet(
                canvas, "shiva", 345, hy - 14, t, facing=1, scale=1.08,
                torso_tilt=4, head_tilt=-2,
                sh_back=24, el_back=34,
                sh_front=74 + 14 * audio, el_front=18,
                hand_front_gesture="open", prop="none",
                draw_rods=True, rod_bottom_y=hy + 220, halo_boost=1.45
            )
            # Giant Luminous Hovering Trishul Emblem glowing on right-center above starry lake!
            canvas.save()
            canvas.translate(745, hy - 145 + 12 * math.sin(t * 2.5))
            rig.draw_sun_halo(canvas, 0, -165, r=135, rot_deg=t * 16.0, glow_boost=1.40, tint="#ffd25a")
            rig.draw_trishul_prop(canvas, t, scale=1.18, molten=0.85, triguna_glow=True)
            canvas.restore()

            self._draw_skia_embers(canvas, t)
            rgb = self._surface_to_rgb_f32()
            return self.refl_s01.apply(rgb, t)

        # ----------------------------------------------------------------------
        # SCENE 02 (6.42–11.12s): THE SECRET — SURYA DEV'S BLAZING SOLAR FIRE FORGING THE TRISHUL!
        # ----------------------------------------------------------------------
        elif scene_id == "s02":
            rig.draw_surya_lok_palace_set(canvas, W, H, t, heat_intensity=1.0)
            fy = H * 0.805

            # Blazing Surya Dev on left radiating giant sun-crown & pouring golden solar fire stream rightward!
            s_pts = rig.draw_character_puppet(
                canvas, "surya", 300, fy, t, facing=1, scale=1.34,
                torso_tilt=5, head_tilt=-2,
                sh_back=32, el_back=28,
                sh_front=76 + 14 * audio, el_front=14,
                draw_rods=True, halo_boost=1.65, halo_r_mult=1.55
            )

            # Radiant Golden River of Solar Fire arcing from Surya Dev's outstretched hand into a Giant Hovering Trishul!
            hx, hy = s_pts["hand_front"]
            tx, ty = 785, fy - 295
            fire = skia.Path(); fire.moveTo(hx, hy)
            fire.cubicTo(hx + 140, hy - 80 + 22 * math.sin(t * 6.0), tx - 140, ty + 60, tx, ty)
            canvas.drawPath(fire, rig._ink(24.0, "#ff7b14", 150))
            canvas.drawPath(fire, rig._ink(9.0, "#fff8cc", 240))
            self._draw_solar_sparks(canvas, tx, ty, t, spread=1.4, dir_x=-0.5)

            # Giant Molten Trishul emerging from the blazing solar fire on right!
            canvas.save()
            canvas.translate(tx, fy - 125 + 10 * math.sin(t * 3.0))
            rig.draw_sun_halo(canvas, 0, -165, r=145, rot_deg=-t * 18.0, glow_boost=1.5, tint="#ffae24")
            rig.draw_trishul_prop(canvas, t, scale=1.35, molten=1.0)
            canvas.restore()

            self._draw_skia_embers(canvas, t, tint="#ffae24")
            return self._surface_to_rgb_f32()

        # ----------------------------------------------------------------------
        # SCENE 03 (11.12–18.00s): VISHWAKARMA'S DAUGHTER DEVI SANJNA MARRIES SURYA DEV!
        # ----------------------------------------------------------------------
        elif scene_id == "s03":
            rig.draw_surya_lok_palace_set(canvas, W, H, t, heat_intensity=0.75)
            fy = H * 0.805

            # Dev-Shilpi Vishwakarma standing far-left raising blessing hand over his daughter's union!
            rig.draw_character_puppet(
                canvas, "vishwakarma", 185, fy, t, facing=1, scale=1.18,
                torso_tilt=4, sh_back=20, el_back=26, sh_front=64 + 8 * audio, el_front=22,
                draw_rods=True, halo_boost=1.1
            )

            # Graceful Devi Sanjna walking gently right toward Surya Dev in ceremonial folded namaste!
            walk_u = _ease(_clamp(u / 0.55))
            sx = 385 + 95 * walk_u
            stride = math.sin(t * 4.5) if u < 0.55 else 0.0
            bob = abs(math.cos(t * 4.5)) * 8.0 if u < 0.55 else 0.0
            rig.draw_character_puppet(
                canvas, "sanjna", sx, fy - bob, t, facing=1, scale=1.16,
                torso_tilt=8, head_tilt=6,
                sh_back=54, el_back=68, sh_front=50, el_front=72,
                hip_back=-16 * stride, knee_back=max(0, 18 * stride),
                hip_front=16 * stride, knee_front=max(0, -18 * stride),
                draw_rods=True
            )

            # Radiant Surya Dev standing right welcoming Devi Sanjna with blazing sun-halo!
            rig.draw_character_puppet(
                canvas, "surya", 815, fy, t, facing=-1, scale=1.28,
                torso_tilt=4, sh_back=22, el_back=28, sh_front=58 + 8 * math.sin(t * 2.2), el_front=24,
                draw_rods=True, halo_boost=1.45, halo_r_mult=1.35
            )

            # Shower of falling golden-crimson wedding marigold petals in center sky!
            for pi in range(14):
                pu = (t * 0.42 + pi * 0.072) % 1.0
                px = 340 + (pi * 37) % 420 + 20 * math.sin(t * 2.8 + pi)
                py = 440 + pu * 960
                canvas.save(); canvas.translate(px, py); canvas.rotate(pu * 180 + pi * 25)
                col = "#ff9914" if pi % 2 == 0 else "#d92616"
                canvas.drawOval(skia.Rect.MakeXYWH(-10, -5, 20, 10), skia.Paint(AntiAlias=True, Color=rig._c(col, 220)))
                canvas.restore()

            self._draw_skia_embers(canvas, t)
            return self._surface_to_rgb_f32()

        # ----------------------------------------------------------------------
        # SCENE 04 (18.00–23.40s): UNBEARABLE SOLAR FIRE — DEVI SANJNA OVERWHELMED!
        # ----------------------------------------------------------------------
        elif scene_id == "s04":
            rig.draw_surya_lok_palace_set(canvas, W, H, t, heat_intensity=1.45)
            fy = H * 0.805

            # Scorching expanding concentric solar heat waves radiating from Surya Dev on left!
            for wi in range(5):
                wu = (t * 0.95 + wi * 0.20) % 1.0
                rad = 110 + wu * 720
                wa = int(210 * (1.0 - wu))
                canvas.drawCircle(310, fy - 365, rad, rig._dots(4.2, 14.0, "#fff4b8", wa))
                canvas.drawCircle(310, fy - 365, rad * 0.92, rig._ink(2.6, "#ff7b14", int(wa * 0.75)))

            # Intense Blazing Surya Dev on left
            rig.draw_character_puppet(
                canvas, "surya", 300, fy, t, facing=1, scale=1.36,
                torso_tilt=0, head_tilt=-2,
                sh_back=38, el_back=24, sh_front=48 + 10 * math.sin(t * 4.0), el_front=22,
                draw_rods=True, halo_boost=1.85, halo_r_mult=1.65 + 0.15 * math.sin(t * 7.0)
            )

            # Devi Sanjna on right leaning back & shielding her eyes with raised hand against the scorching solar glare!
            recoil = _ease(_clamp(u / 0.6))
            rig.draw_character_puppet(
                canvas, "sanjna", 770 + 38 * recoil, fy, t, facing=-1, scale=1.22,
                torso_tilt=-16 * recoil, head_tilt=-12 * recoil,
                sh_back=56, el_back=44,
                sh_front=92 + 12 * recoil, el_front=58,   # forearm lifted right in front of eyes shielding glare!
                draw_rods=True
            )

            self._draw_skia_embers(canvas, t, tint="#ff6a18")
            return self._surface_to_rgb_f32()

        # ----------------------------------------------------------------------
        # SCENE 05 (23.40–30.66s): VISHWAKARMA MOUNTS SURYA DEV ON SPINNING BHRAMI CHAKRA!
        # ----------------------------------------------------------------------
        elif scene_id == "s05":
            rig.draw_vishwakarma_forge_set(canvas, W, H, t, glow_boost=1.25)
            fy = H * 0.805

            # Giant Spinning Golden Bhrami Chakra Cosmic Lathe Wheel right at center!
            rig.draw_bhrami_chakra(canvas, 540, fy - 245, r=175, t=t, speed=180.0, floor_y=fy)

            # Surya Dev standing right leaning his solar aura onto the spinning Bhrami Chakra!
            rig.draw_character_puppet(
                canvas, "surya", 785, fy, t, facing=-1, scale=1.28,
                torso_tilt=12, head_tilt=4,
                sh_back=42, el_back=30, sh_front=64, el_front=28,
                draw_rods=True, halo_boost=1.55 - 0.35 * _ease(u), halo_r_mult=1.45 - 0.25 * _ease(u)
            )

            # Dev-Shilpi Vishwakarma standing left swinging celestial hammer against the Bhrami Chakra shaving 1/8th solar fire!
            strike = math.sin(t * 7.5)
            rig.draw_character_puppet(
                canvas, "vishwakarma", 245, fy, t, facing=1, scale=1.30,
                torso_tilt=8 + 5 * strike, head_tilt=2,
                sh_back=38, el_back=34,
                sh_front=76 + 24 * strike, el_front=26 - 10 * strike,
                prop="hammer", draw_rods=True, halo_boost=1.25
            )

            # Blinding Golden Solar Sparks & Molten Ribbons peeling off the spinning Bhrami Chakra!
            self._draw_solar_sparks(canvas, 540, fy - 335, t, spread=1.35, dir_x=-1.0)
            self._draw_solar_sparks(canvas, 540, fy - 335, t + 0.35, spread=1.2, dir_x=1.0)
            self._draw_skia_embers(canvas, t, tint="#ffae24")
            return self._surface_to_rgb_f32()

        # ----------------------------------------------------------------------
        # SCENE 06 (30.66–35.75s): SIGNATURE MACRO FORGING CLOSE-UP — MOLTEN TRISHUL ON COSMIC ANVIL!
        # ----------------------------------------------------------------------
        elif scene_id == "s06":
            # Plain warm backlit glowing amber-gold parchment screen (exact puppet-bhajan macro style!)
            p_bg = skia.Paint(AntiAlias=True)
            p_bg.setShader(skia.GradientShader.MakeRadial(
                center=(W * 0.55, H * 0.62), radius=W * 0.90,
                colors=[rig._c("#fff0b8"), rig._c("#df862c"), rig._c("#6e2a0c")], positions=[0.0, 0.52, 1.0],
            ))
            canvas.drawRect(skia.Rect.MakeWH(W, H), p_bg)

            # Expanding golden forging resonance rings on each hammer strike!
            ax, ay = 640, H * 0.68
            for ri in range(4):
                ru = (t * 1.15 + ri * 0.25) % 1.0
                rad = 95 + ru * 440
                ra = int(205 * (1.0 - ru))
                canvas.drawCircle(ax, ay - 90, rad, rig._dots(3.8, 13.0, "#fff8d4", ra))

            # Sculpted Classic Blacksmith Horn Anvil Pedestal with glowing forge ember base!
            anv = skia.Path()
            anv.moveTo(ax - 235, ay - 46)
            anv.lineTo(ax + 215, ay - 46)
            anv.quadTo(ax + 295, ay - 40, ax + 245, ay - 12)   # tapered anvil horn right!
            anv.lineTo(ax + 150, ay - 4)
            anv.cubicTo(ax + 125, ay + 35, ax + 145, ay + 75, ax + 195, ay + 112)
            anv.lineTo(ax - 210, ay + 112)
            anv.cubicTo(ax - 155, ay + 75, ax - 135, ay + 35, ax - 165, ay - 4)
            anv.lineTo(ax - 235, ay - 12)
            anv.close()
            canvas.drawPath(anv, rig._shade("#544b45", "#1c1816", ax - 235, ay - 46, ax + 295, ay + 112))
            canvas.drawPath(anv, rig._ink(4.0))
            canvas.drawLine(ax - 175, ay + 96, ax + 165, ay + 96, rig._dots(3.6, 12.0))
            canvas.drawLine(ax - 200, ay - 26, ax + 185, ay - 26, rig._dots(3.0, 11.0, "#ffcf78", 185))

            # Oversized White-Hot Molten Golden TRISHUL resting solidly flat on the anvil face!
            canvas.save(); canvas.translate(ax + 35, ay - 62); canvas.rotate(90)
            rig.draw_trishul_prop(canvas, t, scale=1.55, molten=1.0)
            canvas.restore()

            # Oversized Articulated Tholu Bommalata Vishwakarma Forearm, Hand & Hammer striking directly onto molten Trishul!
            strike_ph = (t * 1.45) % 1.0
            lift = math.sin(strike_ph * math.pi)
            ox, oy = -20.0, 995.0 - 150.0 * lift
            swing = 14.0 - 34.0 * lift
            rad_s = math.radians(swing)
            # Exact world wrist coordinate so control rod locks 100% onto wrist brass rivet!
            wx = ox + 356.0 * math.cos(rad_s)
            wy = oy + 356.0 * math.sin(rad_s)
            canvas.save(); canvas.translate(ox, oy); canvas.rotate(swing)
            arm = skia.Path(); arm.moveTo(0, -62); arm.lineTo(355, -42); arm.lineTo(355, 42); arm.lineTo(0, 62); arm.close()
            canvas.drawPath(arm, rig._shade("#dba878", "#96643c", 0, -62, 355, 62))
            canvas.drawPath(arm, rig._ink(4.2))
            canvas.drawLine(30, 0, 320, 0, rig._dots(4.0, 14.0))
            # Gold Cuff + Red Kalava + Brass Rivet!
            canvas.drawRect(skia.Rect.MakeXYWH(312, -45, 22, 90), rig._shade("#f5c242", "#9e5c10", 312, -45, 334, 45))
            canvas.drawRect(skia.Rect.MakeXYWH(312, -45, 22, 90), rig._ink(2.5))
            canvas.drawRect(skia.Rect.MakeXYWH(338, -45, 20, 90), skia.Paint(AntiAlias=True, Color=rig._c("#b81e12")))
            canvas.drawLine(348, -38, 348, 38, rig._dots(4.8, 10.0, "#ffd866"))
            rig.draw_rivet(canvas, 356, 0, 7.5)
            # Gripping Fist + Giant Golden Forge Hammer!
            canvas.drawRoundRect(skia.Rect.MakeXYWH(355, -42, 86, 84), 24, 24, rig._shade("#dba878", "#96643c", 355, -42, 441, 42))
            canvas.drawRoundRect(skia.Rect.MakeXYWH(355, -42, 86, 84), 24, 24, rig._ink(3.8))
            canvas.drawLine(400, -125, 400, 160, rig._ink(16.0, "#241106"))
            canvas.drawLine(400, -125, 400, 160, rig._ink(10.0, "#a86224"))
            canvas.drawRoundRect(skia.Rect.MakeXYWH(335, 130, 130, 62), 10, 10, rig._shade("#ffe88a", "#a85e10", 335, 130, 465, 192))
            canvas.drawRoundRect(skia.Rect.MakeXYWH(335, 130, 130, 62), 10, 10, rig._ink(3.5))
            canvas.drawLine(350, 161, 450, 161, rig._dots(3.2, 9.0, "#fff8e0"))
            canvas.restore()
            # Live wooden puppet control rod locked directly onto wrist brass rivet!
            rig.draw_control_rod(canvas, wx, wy, bottom_y=H, tilt_dx=-16, w=6.2)

            # Burst of blinding white-gold forging sparks flying out from anvil contact!
            self._draw_solar_sparks(canvas, ax - 95, ay - 66, t, spread=1.5, dir_x=1.0)
            self._draw_solar_sparks(canvas, ax - 95, ay - 66, t + 0.5, spread=1.4, dir_x=-1.0)
            self._draw_skia_embers(canvas, t, tint="#ffae24")
            return self._surface_to_rgb_f32()

        # ----------------------------------------------------------------------
        # SCENE 07 (35.75–43.40s): FORGING SUDARSHANA CHAKRA (VISHNU) & SHAKTI VEL (KARTIKEYA)!
        # ----------------------------------------------------------------------
        elif scene_id == "s07":
            rig.draw_vishwakarma_forge_set(canvas, W, H, t, glow_boost=1.15)
            fy = H * 0.805

            # Dev-Shilpi Vishwakarma standing center-bottom conducting rising molten solar streams upward!
            rig.draw_character_puppet(
                canvas, "vishwakarma", 540, fy, t, facing=1, scale=1.22,
                torso_tilt=0, head_tilt=-10,
                sh_back=128 + 10 * math.sin(t * 3.0), el_back=24,
                sh_front=128 - 10 * math.sin(t * 3.0), el_front=24,
                draw_rods=True, halo_boost=1.3
            )

            # LEFT VISION MEDALLION (39.3s+): Bhagwan Vishnu holding Blazing Spinning Sudarshana Chakra!
            vis_u = _ease(_clamp((u - 0.35) / 0.25))
            if vis_u > 0.02:
                vx, vy = 295, 765
                rig.draw_sun_halo(canvas, vx, vy, r=195 * vis_u, rot_deg=t * 14.0, glow_boost=1.35, tint="#ffd85a")
                canvas.saveLayerAlpha(None, int(248 * vis_u))
                rig.draw_character_puppet(
                    canvas, "vishnu", vx, vy + 125 * vis_u, t, facing=1, scale=0.80 * vis_u,
                    sh_back=24, el_back=28, sh_front=78, el_front=26, prop="chakra",
                    draw_rods=False, halo_boost=0.35
                )
                canvas.restore()

            # RIGHT VISION MEDALLION (41.4s+): Bhagwan Kartikeya gripping Blazing Solar Shakti Vel!
            kar_u = _ease(_clamp((u - 0.68) / 0.22))
            if kar_u > 0.02:
                kx, ky = 785, 765
                rig.draw_sun_halo(canvas, kx, ky, r=195 * kar_u, rot_deg=-t * 14.0, glow_boost=1.35, tint="#ff9e3d")
                canvas.saveLayerAlpha(None, int(248 * kar_u))
                rig.draw_character_puppet(
                    canvas, "kartikeya", kx, ky + 125 * kar_u, t, facing=-1, scale=0.80 * kar_u,
                    sh_back=22, el_back=28, sh_front=64, el_front=24, prop="vel",
                    draw_rods=False, halo_boost=0.35
                )
                canvas.restore()

            # Rising streams of golden solar fire feeding both heavenly medallions!
            self._draw_solar_sparks(canvas, 540, fy - 280, t, spread=1.1, dir_x=-1.0)
            self._draw_solar_sparks(canvas, 540, fy - 280, t + 0.4, spread=1.1, dir_x=1.0)
            self._draw_skia_embers(canvas, t)
            return self._surface_to_rgb_f32()

        # ----------------------------------------------------------------------
        # SCENE 08 (43.40–46.80s): CLIMAX REVEAL — VISHWAKARMA PRESENTS BLAZING TRISHUL TO MAHADEV!
        # ----------------------------------------------------------------------
        elif scene_id == "s08":
            rig.draw_vishwakarma_forge_set(canvas, W, H, t, glow_boost=1.55)
            fy = H * 0.805

            # Shockwave flash of divine golden-cyan power as Mahadev grasps the new Trishul!
            rad = 140 + _ease(u) * 520
            canvas.drawCircle(685, fy - 335, rad, rig._dots(4.2, 13.0, "#fff8d4", int(225 * (1.0 - 0.45 * u))))

            # Humble Dev-Shilpi Vishwakarma bowing deeply on left in folded namaste!
            rig.draw_character_puppet(
                canvas, "vishwakarma", 265, fy, t, facing=1, scale=1.24,
                torso_tilt=18, head_tilt=10,
                sh_back=56, el_back=72, sh_front=52, el_front=76,
                draw_rods=True, halo_boost=1.1
            )

            # Towering Majestic Lord Shiva on right raising the freshly forged Blazing Molten Trishul triumphantly!
            rig.draw_character_puppet(
                canvas, "shiva", 735, fy, t, facing=-1, scale=1.36,
                torso_tilt=-4, head_tilt=-4,
                sh_back=38 + 20 * _ease(u), el_back=16,
                sh_front=72 + 12 * audio, el_front=20,
                prop="trishul_molten", draw_rods=True, halo_boost=1.75, halo_r_mult=1.25
            )

            self._draw_solar_sparks(canvas, 695, fy - 420, t, spread=1.5, dir_x=-1.0)
            self._draw_skia_embers(canvas, t, tint="#ffd25a")
            return self._surface_to_rgb_f32()

        # ----------------------------------------------------------------------
        # SCENE 09 (46.80–56.66s): SHIVA PURANA TRUTH — 3 PRONGS = SATTVA, RAJAS & TAMAS!
        # ----------------------------------------------------------------------
        elif scene_id == "s09":
            rig.draw_triguna_mandala_cosmos_set(canvas, W, H, t)
            self._draw_skia_stars(canvas, t, max_y=0.55)

            # Enormous Hero Cosmic Trishul hovering majestically at dead center (below top subtitle zone!)
            tx, ty = 540, 1265 + 12 * math.sin(t * 2.2)
            canvas.save(); canvas.translate(tx, ty)
            rig.draw_trishul_prop(canvas, t, scale=2.15, molten=0.25, triguna_glow=True)
            canvas.restore()

            # Sequential ignition of the 3 Cosmic Triguna Orbs on the 3 Razor Prongs (synced to VO 53.1s..56.6s!)
            sattva_u = _ease(_clamp((u - 0.54) / 0.14))
            rajas_u  = _ease(_clamp((u - 0.64) / 0.14))
            tamas_u  = _ease(_clamp((u - 0.74) / 0.14))

            prongs = [
                (tx - 82, ty - 485, "#ffffff", "#d8f0ff", sattva_u),   # Sattva (Pure Luminous White)
                (tx,      ty - 555, "#ffcf48", "#ff6814", rajas_u),    # Rajas (Blazing Fiery Saffron)
                (tx + 82, ty - 485, "#78a6ff", "#3848b8", tamas_u),    # Tamas (Deep Cosmic Indigo)
            ]
            for px, py, c_hi, c_lo, pu in prongs:
                if pu > 0.02:
                    r_o = (46 + 10 * math.sin(t * 5.0)) * pu
                    pg = skia.Paint(AntiAlias=True)
                    pg.setShader(skia.GradientShader.MakeRadial(center=(px, py), radius=r_o * 2.4, colors=[rig._c(c_hi, int(235 * pu)), rig._c(c_lo, int(130 * pu)), rig._c(c_lo, 0)], positions=[0.0, 0.45, 1.0]))
                    canvas.drawCircle(px, py, r_o * 2.4, pg)
                    canvas.drawCircle(px, py, r_o * 0.62, rig._dots(3.0, 8.0, "#ffffff", int(245 * pu)))

            self._draw_skia_embers(canvas, t, tint="#9ecbff")
            return self._surface_to_rgb_f32()

        # ----------------------------------------------------------------------
        # SCENE 10 (56.66–65.52s): THREE TIMES & SRISHTI–STHITI–SANHAAR — KAAL-CHAKRA MAHAKAAL!
        # ----------------------------------------------------------------------
        elif scene_id == "s10":
            rig.draw_triguna_mandala_cosmos_set(canvas, W, H, t)
            self._draw_skia_stars(canvas, t, max_y=0.55)

            # Luminous Celestial White-Blue Cloud Pedestal floating in cosmic Kaal-Chakra!
            my = 1235 + 14 * math.sin(t * 2.0)
            for cx_c, cy_c, rx_c, ry_c in [(345, my + 24, 145, 36), (540, my + 34, 195, 44), (735, my + 24, 145, 36)]:
                canvas.drawOval(skia.Rect.MakeXYWH(cx_c - rx_c, cy_c - ry_c, rx_c * 2, ry_c * 2),
                                rig._shade("#e6f2ff", "#5c78b8", cx_c - rx_c, cy_c - ry_c, cx_c + rx_c, cy_c + ry_c, 225))
                canvas.drawOval(skia.Rect.MakeXYWH(cx_c - rx_c, cy_c - ry_c, rx_c * 2, ry_c * 2), rig._dots(2.2, 9.0, "#ffffff", 185))

            # Meditating All-Powerful Mahakaal seated solidly on celestial clouds holding Triguna Trishul!
            rig.draw_character_puppet(
                canvas, "shiva", 540, my + 16, t, facing=1, scale=1.34,
                torso_tilt=0, head_tilt=0,
                sh_back=-18, el_back=14,
                sh_front=52 + 10 * audio, el_front=44,
                prop="trishul_triguna", seated=True, draw_rods=True, halo_boost=1.65, halo_r_mult=1.25
            )

            # 3 Orbiting Luminous Cosmic Spheres (Bhoot/Srishti | Vartamaan/Sthiti | Bhavishya/Sanhaar)!
            for oi, (col_hi, col_lo) in enumerate([("#ffffff", "#8cd4ff"), ("#ffe480", "#ff8414"), ("#9cb4ff", "#4c36a8")]):
                ang = t * 1.45 + oi * (2 * math.pi / 3.0)
                ox = 540 + math.cos(ang) * 340
                oy = my - 195 + math.sin(ang) * 145
                pg = skia.Paint(AntiAlias=True)
                pg.setShader(skia.GradientShader.MakeRadial(center=(ox, oy), radius=64, colors=[rig._c(col_hi, 235), rig._c(col_lo, 120), rig._c(col_lo, 0)], positions=[0.0, 0.45, 1.0]))
                canvas.drawCircle(ox, oy, 64, pg)
                canvas.drawCircle(ox, oy, 22, rig._dots(2.6, 6.5, "#ffffff", 240))

            self._draw_skia_embers(canvas, t, tint="#ffd86e")
            return self._surface_to_rgb_f32()

        # ----------------------------------------------------------------------
        # SCENE 11 (65.52–74.55s): MAHAKAAL ON MOUNT KAILASH — DISSOLVING AHANKAAR (EGO) INTO LIGHT!
        # ----------------------------------------------------------------------
        elif scene_id == "s11":
            wl = 0.565
            hy = H * wl
            rig.draw_kailash_cosmic_lake_set(canvas, W, H, t, horizon_y=wl, dawn_amber=True)
            self._draw_skia_stars(canvas, t, max_y=0.42)

            # Serene All-Powerful Mahadev on left-center raising Triguna Trishul calmly to dissolve Ego!
            s_pts = rig.draw_character_puppet(
                canvas, "shiva", 335, hy - 14, t, facing=1, scale=1.08,
                torso_tilt=4, head_tilt=-2,
                sh_back=-16, el_back=14,
                sh_front=76 + 10 * audio, el_front=14,
                hand_front_gesture="open", prop="trishul_triguna",
                draw_rods=True, rod_bottom_y=hy + 220, halo_boost=1.55
            )

            # Dissolving Dark Crimson-Smoke Shards of Ahankaar (Ego) on right turning into Peaceful Golden Stardust!
            hx, hy_p = s_pts["hand_front"]
            ex, ey = 775, hy - 210
            beam = skia.Path(); beam.moveTo(hx, hy_p); beam.quadTo((hx + ex) * 0.5, hy_p - 60, ex, ey)
            canvas.drawPath(beam, rig._ink(16.0, "#ffd86e", 130))
            canvas.drawPath(beam, rig._ink(4.5, "#ffffff", 230))

            dissolve = _ease(_clamp(u / 0.78))
            for k in range(10):
                ang = (2 * math.pi * k) / 10.0 + t * 0.8
                rr = 42 + dissolve * 155
                sx = ex + math.cos(ang) * rr
                sy = ey + math.sin(ang) * rr - dissolve * 55
                # Dark ego shard fading out -> bright golden lotus spark blooming!
                dark_a = int(220 * (1.0 - dissolve))
                if dark_a > 5:
                    sh = skia.Path(); sh.moveTo(sx, sy - 22); sh.lineTo(sx + 16, sy + 14); sh.lineTo(sx - 18, sy + 8); sh.close()
                    canvas.drawPath(sh, skia.Paint(AntiAlias=True, Color=rig._c("#3b0e14", dark_a)))
                gold_a = int(240 * dissolve)
                if gold_a > 5:
                    canvas.drawCircle(sx, sy, 9.0, skia.Paint(AntiAlias=True, Color=rig._c("#ffe88a", gold_a)))

            self._draw_skia_embers(canvas, t)
            rgb = self._surface_to_rgb_f32()
            return self.refl_s01.apply(rgb, t)

        # ----------------------------------------------------------------------
        # SCENE 12 (74.55–79.73s): VIRAL FINALE DEBATE — PINAKA vs TRISHUL vs SUDARSHANA + FLOATING DIYAS!
        # ----------------------------------------------------------------------
        else:
            wl = 0.565
            hy = H * wl
            rig.draw_kailash_cosmic_lake_set(canvas, W, H, t, horizon_y=wl, dawn_amber=False)
            self._draw_skia_stars(canvas, t, max_y=0.48)

            # 1) LEFT: Mahadev's Sapphire-Gold PINAKA DHANUSH (with glowing halo + subtle wooden rod!)
            py_bob = 12 * math.sin(t * 2.5)
            rig.draw_sun_halo(canvas, 215, hy - 215 + py_bob, r=105, rot_deg=t * 12.0, glow_boost=1.15, tint="#8cd4ff")
            rig.draw_pinaka_bow(canvas, 215, hy - 215 + py_bob, h=290, t=t, tilt_deg=-8)
            rig.draw_control_rod(canvas, 215, hy - 115 + py_bob, bottom_y=hy + 220, tilt_dx=-10, w=4.4)

            # 2) CENTER HERO: Blazing Golden TRISHUL inside counter-rotating cosmic mandala!
            ty_bob = 10 * math.sin(t * 2.2 + 1.0)
            canvas.save(); canvas.translate(540, hy - 220 + ty_bob); canvas.rotate(t * 16.0)
            canvas.drawCircle(0, 0, 175, rig._ink(3.4, "#ffd86e", 215))
            canvas.drawCircle(0, 0, 160, rig._dots(3.8, 11.0, "#fff8d4", 240))
            canvas.restore()
            canvas.save(); canvas.translate(540, hy - 105 + ty_bob)
            rig.draw_trishul_prop(canvas, t, scale=1.28, molten=0.55, triguna_glow=True)
            canvas.restore()
            rig.draw_control_rod(canvas, 540, hy - 55 + ty_bob, bottom_y=hy + 220, tilt_dx=0, w=4.8)

            # 3) RIGHT: Blazing Spinning SUDARSHANA CHAKRA!
            sy_bob = 12 * math.sin(t * 2.5 + 2.2)
            rig.draw_sudarshana_chakra(canvas, 865, hy - 215 + sy_bob, r=112, t=t, speed=130.0)
            rig.draw_control_rod(canvas, 865, hy - 115 + sy_bob, bottom_y=hy + 220, tilt_dx=10, w=4.4)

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
    director = TrishulPuppetDirector()

    if preview_mode:
        times = [2.0, 8.8, 11.12, 15.0, 21.0, 27.0, 33.2, 42.2, 45.2, 55.2, 61.5, 65.52, 71.0, 77.2, 78.8]
        pdir = PROJECT_DIR / "previews"
        pdir.mkdir(exist_ok=True)
        thumbs = []
        t0 = time.time()
        for tt in times:
            fidx = min(TOTAL_FRAMES - 1, int(round(tt * FPS)))
            img = director.frame_at(tt, fidx)
            pil = Image.fromarray(img)
            pil.save(pdir / f"tr_t{tt:05.2f}.png")
            thumbs.append(pil.resize((W // 3, H // 3), Image.Resampling.LANCZOS))
        cols, rows = 5, 3
        sheet = Image.new("RGB", (cols * (W // 3), rows * (H // 3)), (10, 8, 6))
        for k, th in enumerate(thumbs):
            sheet.paste(th, ((k % cols) * (W // 3), (k // cols) * (H // 3)))
        sheet_p = ARTIFACT_DIR / "trishul_rahasya_preview_sheet.jpg"
        sheet.save(sheet_p, quality=92)
        print(f"Rendered 15 Trishul Rahasya preview frames in {time.time() - t0:.2f}s -> {sheet_p}")
        return

    # FULL 1080x1920 @ 30 FPS RENDER WITH LIBASS NOTOSANSDEVANAGARI-BOLD & -14 LUFS AUDIO!
    work = Path(tempfile.mkdtemp(prefix="trishul_rahasya_"))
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
        print(f"Rendering {TOTAL_FRAMES} FULL-MOTION 30 FPS Trishul Rahasya Frames -> {OUT_MP4}")
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, cwd=str(work))
        t0 = time.time()
        for fidx in range(TOTAL_FRAMES):
            gt = fidx / float(FPS)
            proc.stdin.write(director.frame_at(gt, fidx).tobytes())
            if fidx % 150 == 0 or fidx == TOTAL_FRAMES - 1:
                el = time.time() - t0
                fps_e = (fidx + 1) / max(0.1, el)
                eta = (TOTAL_FRAMES - fidx - 1) / max(0.1, fps_e)
                print(f"  [TRISHUL RAHASYA] {fidx + 1}/{TOTAL_FRAMES} ({gt:5.1f}s) | {fps_e:.2f} fps | ETA={eta:.0f}s", flush=True)
        proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"ffmpeg failed with exit code {rc}")
        shutil.copy2(OUT_MP4, OUT_ARTIFACT_MP4)
        mb = OUT_MP4.stat().st_size / (1024 * 1024)
        print(f"SUCCESS! Trishul Rahasya Full-Motion Puppet Reel ({mb:.2f} MB) -> {OUT_MP4}")
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
