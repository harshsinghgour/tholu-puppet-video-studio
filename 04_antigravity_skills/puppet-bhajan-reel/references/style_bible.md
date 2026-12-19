# Style Bible — Backlit Leather-Puppet Bhajan Reel

## 1. Look in one sentence
*Traditional South-Indian leather shadow puppets (Tholu Bommalata / Togalu Gombeyaata) — flat,
side-profile, jointed figures decorated with white perforation dots and held by thin dark rods —
performing on a warm backlit parchment screen with hand-painted Madhubani/Pattachitra scenery,
filmed straight-on like a theatre stage, 9:16.*

## 2. Frame layout (1080×1920)
```
 0 % ┌──────────────────────┐
     │  sky / glow           │  lyric text block: top edge ≈ 6 %, 1–2 lines, centred
 ~8% │   « lyric line »      │
     │  sun disc, birds,     │  sun/moon disc upper-right (spiky Madhubani sun)
     │  tree canopy corner   │  big dotted tree canopy top-left in ghat shots
~45% │──── horizon/hills ────│
45-60│ characters / boat on  │  ← waterline for reflection shots (45–60 %)
     │ the waterline         │
     │ reflection / ground   │
 82% ├══════════════════════┤  carved border line
     │  dark wooden stage    │  ledge 18 %, #2b1a0d → #0f0905, never moves
100% └──────────────────────┘
```

## 3. Palette (sampled from the reference)
| Role | Hex |
|---|---|
| Sunset sky top / mid / glow | `#b17841` / `#d6a052` / `#f3d9a4` |
| Sun disc core | `#eeebc7` with ochre spiky rim `#c27e38` |
| Hills & silhouettes | `#6c4423`, temple/palms `#8a5a35` at 50 % opacity |
| Stone ghat wall / ground | `#7d603c` / `#7a3918` |
| Grass bands (with dotted lines) | `#4f6b3a` → `#875e3a` |
| Night water / cosmos | `#2a326c` → `#121442`, deepest `#060d3a` |
| Stars | pure white 4-point sparkles + tiny dots |
| Tree-wipe disc | centre `#b8661c`, rim `#5e2808`, leaves `#28522a`, flowers `#b9281e`, sparkles `#ffe196` |
| Diya flame / glow | `#fff5d2` core, `#ffaa46` glow |
| Stage ledge | `#2b1a0d` → `#0f0905`, border line `#8a6a45` |
| Dip-to-dark colour | `#1a0f07` (warm, never pure black) |

## 4. Character model sheets (keep these EXACT in every prompt)
All characters: side profile facing left or right, single almond eye with heavy kohl, long nose
line, articulated limbs with visible round rivet joints, **white dotted perforation lines** along
every garment edge/necklace/armlet, thin black rods attached to hands and back, flat painted
leather texture with slight translucency when backlit.

| Character | Fixed description |
|---|---|
| **Shri Ram** | steel-blue / teal skin `#4a86b0`; tall black hair-knot crown (jata mukut) with small gold ornaments; **golden sun-ray halo** (circular, dotted rim) behind head; long bow (golden-yellow) + quiver; saffron-rust dhoti `#873610` with dotted borders; pearl necklaces, armlets; calm, serene. |
| **Sita** | fair-golden skin; **red saree `#870e03` with gold dotted floral buttis**, red veil (odhni) `#b22111` covering head, gold border; nose ring, jewellery; graceful posture. |
| **Lakshman** | golden-wheat skin `#ab5822`; hair-knot crown; bow on shoulder; maroon dhoti `#7b2207`; dotted armour lines; slightly behind Ram. |
| **Kevat (boatman)** | dark brown skin `#6c3415`; **red-and-white tied turban (pagdi) `#902c1e`**; bare dotted chest; short **off-white dhoti `#e8dcc0`** with beige wrap `#b08252`; holds a long bamboo pole/oar; humble namaste / bowing poses. |
| **Kevat's wife** | brown skin; **dark green saree with gold dots**, veil over head, red bangles; sits by the basin. |
| **Kevat's son** | small boy, brown skin, top-knot (choti), white dhoti, dotted chest. |
| **Sage / passenger** | saffron robes, white beard, rudraksha; used in montage. |
| Extensible (same rules) | **Hanuman** (orange-red monkey face, golden mace, red langot, dotted tail); **Krishna** (dark blue, peacock feather crown, yellow pitambar, flute); **Shiva** (ash-blue, crescent moon, snake, trishul, tiger skin); **Ravana** (ten heads in a row, green/black, crown); **Radha** (pink-red lehenga). |

Props: wooden boat (dark brown hull `#522b16`, red stripe, curled prow), brass lota, **wooden basin
(kathauta) with marigold/rose petals**, glowing gold ring, clay diyas on leaf boats, bamboo pole.

## 5. Sets library (reused from the reference)
1. **Sunset river crossing** — water split at 45–55 %, palms, spiky sun, temple spire right, flamingos.
2. **Riverside ghat** — stone platform with steps, huge dotted green tree canopy top-left, temple silhouette, sun.
3. **Macro ritual** — plain warm amber backlit glow, oversized hand/foot/lota/basin.
4. **Golden field bank** — horizontal grass bands with dotted lines, palm, hills, little flower dots on soil.
5. **Cosmic night river** — deep indigo, stars, nebula glow on one side, floating diyas.
6. **Inverse** — night sky on top, warm sunset world blurred in the reflection.
7. **Dusk-to-magenta montage** — same river, sky goes orange → magenta → violet.

## 6. Motion language
* Puppets move like rod puppets: **pivoting at joints**, small vertical bobs while "walking", no lip-sync, no facial animation, limbs keep rigid shapes.
* Environment moves constantly but gently: birds glide R→L, water shimmer, reflection ripple, twinkling stars, diya flicker, embers.
* Camera locked. Allowed: ≤6 % slow push-in or pan for emphasis.

## 7. DO / DON'T
✅ flat 2D cut-out leather look · dotted perforations · visible rods · warm backlight · paper grain · one lyric line at a time · beats-aligned cuts · loop ending
❌ 3D/Pixar render · anime faces · front-facing characters · realistic photo humans · fast zooms/whip pans · neon colours · karaoke word highlights · busy English text · emojis/stickers
