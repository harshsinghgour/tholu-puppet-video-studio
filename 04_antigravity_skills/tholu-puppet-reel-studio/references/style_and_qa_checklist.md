# Tholu Bommalata Visual Style Bible & 10-Point QA Checklist

## 1. Signature Visual Grammar (Locked Stage Frame)
- **Canvas:** `1080x1920` (`9:16`), `30 FPS`, H.264 High (`crf=17`, `yuv420p`,
  `+faststart`), AAC `192 kbps` stereo mastered to `-14 LUFS` (`TP=-1.5, LRA=7`).
- **Stage Ledge (`StageLook`):** Dark carved wooden shadow-theatre ledge occupying
  the bottom `18%` (`height: 0.18`), warm parchment grain (`0.065`), oil-lamp
  flicker (`0.024`), soft vignette (`0.36`), warm glow (`0.06`).
- **Puppet Anatomy:**
  - Strict side-profile flat 2D translucent leather silhouettes with 2-stop warm
    linear gradients (`_shade`), crisp dark ink outlines (`_ink(2.2)`), white
    perforated pinprick dot seams (`_dots`), visible brass rivets (`draw_rivet`),
    and live-tracking thin dark wooden control rods (`draw_control_rod`).
  - **Seated/Kneeling Grounding:** `pelvis_off = -58.0` (seated) and `-60.0`
    (kneeling) so cushions/knees rest flush (`+0px` gap) on floor `fy = H*0.805`.
- **Signature Transitions:**
  - `tree_wipe` (Madhubani Tree-of-Life disc wipe — 1–2 per reel),
  - `diya_fade` (oil-lamp dip-to-dark fade — 2–3 per reel),
  - `light_bloom` (radiant white-gold flash for divine reveals),
  - `crossfade` (smooth atmospheric transition into cosmic finale).

## 2. YouTube Shorts Safe-Zone & Typography Specs
- **Subtitles (`libass`):**
  - Font: `Noto Sans Devanagari` (`NotoSansDevanagari-Bold.ttf` bundled in
    `puppet-bhajan-reel/resources/fonts/`).
  - `size: 48`, `margin_v: 255` (places 1–2 line subtitles cleanly at
    `y = 255..375`, safely BELOW YouTube Shorts' top UI controls and ABOVE
    all character halos at `y > 410`!).
  - `outline: 2.0`, `shadow: 3.5`, `fade_ms: [120, 120]`, centred pure white
    (no karaoke highlight boxes).
  - **Line breaks:** ALWAYS use `\\N` in ASS `LYRICS` dicts (never `\n`).
- **Cover & Thumbnail 3D Gold Titles (`studio_cli.py compose-covers`):**
  - **CRITICAL:** In ASS style definition, ALWAYS set `Spacing=0` and `Bold=-1`.
    Non-zero `Spacing` disables HarfBuzz Devanagari shaping and causes broken
    dotted circles (`◌`) on vowel matras!
- **In-Scene Numeric Plaques (`skia.Font`):**
  - Use `C:\Windows\Fonts\segoeuib.ttf` (Segoe UI Bold) — NEVER
    `NotoSansDevanagari-Bold.ttf` for Latin letters (`BCE`, `SATYUG`, `YEARS`),
    because Noto Devanagari lacks `A–Z` and draws tofu boxes (`▯▯▯`).

## 3. Mandatory 10-Point Pre-Render Visual QA Checklist (`--preview`)
Inspect the `5x3` preview contact sheet AND at least 5 full-res PNGs via
`read_file` before running the full 30 FPS render:
1. [ ] **Zero Floating Puppets:** Feet, seated dhotis, talons, and pedestals
       touch floor `fy` or branch perch cleanly (`0px` air gap).
2. [ ] **Zero Subtitle Zone Collisions:** All deity crowns, halos, and numeric
       plaques stay below `y = 405` so top `margin_v=255` subtitles sit in clear
       sky/backdrop.
3. [ ] **Zero Prop/Face Overlaps:** Trishuls, bows, flutes, and swords never cut
       awkwardly across a character's eye or face.
4. [ ] **Locked Control Rods:** Macro close-up hand rods attach cleanly to the
       wrist brass rivet throughout the full animation cycle.
5. [ ] **Zero Double-Sun Collisions:** Background sun is hidden (`with_sun=False`)
       whenever sky medallions or divine visions appear.
6. [ ] **Zero Tofu Glyphs:** All numeric plaques and sub-tags render crisp Latin
       characters with generous inner padding inside dotted borders.
7. [ ] **Synchronized Wing/Limb Motion:** Flying bird wings flap together with
       natural 2.5D parallax (never scissor-inverted).
8. [ ] **Clean Cosmic Reflections:** S01 & S12 horizon waterlines (`0.565`)
       mirror puppets, props, rods, and floating clay diyas cleanly.
9. [ ] **Cover/Thumbnail Inspection:** Zero garbled AI glyphs, single crescent
       moon on Mahadev, zero title overlap over eyes/halos, clean `1:1` center
       crop on `9:16` Cover.
10. [ ] **Live MP4 Post-Render Check:** Extract 6 frames from the encoded MP4
        and visually confirm `libass` HarfBuzz Hindi conjuncts (`त्रि`, `श्व`,
        `भुशुं`, `ह्मां`, `ख़त्म`) + `ffmpeg -i` stream specs (`1080x1920`,
        `30 fps`, `h264 High`, `aac` stereo).
