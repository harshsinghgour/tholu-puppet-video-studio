---
name: puppet-bhajan-reel
description: >-
  Recreate the "backlit leather-puppet bhajan" music/lyric reel style (reference:
  Kevat Prasang - "Kevat ne kaha Raghurai se") for ANY devotional song, katha or
  story: 9:16 vertical, Tholu Bommalata / Togalu Gombeyaata articulated puppets with
  white perforation dots and visible rods, parchment-lit stage with a dark wooden
  ledge, divine water reflection (earthly scene above, cosmic indigo starry
  reflection below), Madhubani tree-of-life disc wipes, diya dip-to-dark
  transitions, and centred white Devanagari lyric lines. Use when the user wants a
  same-style storyline video, bhajan/song lyric edit, music edit, mythological reel,
  same characters/models (Ram, Sita, Lakshman, Kevat, Hanuman, Krishna...) or asks
  to "make a video like this puppet reel". Works with any LLM + any image/video model.
---

# Puppet Bhajan Reel — style-locked lyric/music video recipe

A **model-agnostic** pipeline: any LLM can follow these steps; any image model
(Gemini/Imagen, Midjourney, Flux, SDXL, GPT-Image, Ideogram) and any image-to-video
model (Kling, Veo, Runway, Hailuo, Wan, Pika, Luma) can produce the shots; the
included Python renderer assembles the final reel with the signature look.

## Files in this skill

| File | Use |
|---|---|
| [references/reference_breakdown.md](references/reference_breakdown.md) | Second-by-second study of the original reel (shots, lyrics, timing, transitions, audio). Read FIRST. |
| [references/style_bible.md](references/style_bible.md) | Visual rules, palette hex codes, character model sheets, set/prop library, DO/DON'T. |
| [references/prompt_library.md](references/prompt_library.md) | Copy-paste image + video prompts (master style block, every character, every shot type, negative prompt). |
| [references/story_and_music_adaptation.md](references/story_and_music_adaptation.md) | How to turn any song/story into a storyboard: lyric-to-shot mapping, pacing, beat rules, story templates. |
| [references/edl_schema.md](references/edl_schema.md) | JSON format for the renderer. |
| `resources/reference_frames/` | **Not included in this kit.** Create this folder and add your own style/character reference images here (for Midjourney `--sref/--cref`, Flux Redux/IP-Adapter, Gemini/GPT image "match this style", Kling/Veo image-to-video start frames). |
| `resources/fonts/NotoSansDevanagari-Bold.ttf` | Lyric font (correct Hindi shaping via libass). |
| `scripts/analyze_reference.py` | Study ANY new reference video: scene cuts, contact sheets, keyframes, tempo/beats, EDL skeleton. |
| `scripts/compose_puppet_reel.py` | Renderer: shots + song + lyrics → finished 1080×1920 reel with stage ledge, grain, reflections, transitions, overlays, lyrics. |
| `examples/kevat_prasang_edl.json` | Exact shot-by-shot reconstruction of the reference reel (template to copy). |

## Workflow (follow in order)

1. **Understand the brief.** Get: song/audio file (or lyrics + desired voice/music), story/prasang, language (default Hindi Devanagari), length (reference = 64 s; keep 30–90 s), characters. If the user only gives a topic, pick a well-known bhajan/katha moment and write lyrics (see adaptation guide).
2. **(If there is a new reference video)** run
   `python scripts/analyze_reference.py ref.mp4` and *look* at `sheet_*.jpg` / `scene_*.png` with vision. Otherwise use `reference_breakdown.md`.
3. **Lyric timing.** Write `lyrics` lines with start/end seconds (listen, or use beat grid from analyzer/`audio.wav`; Whisper word timestamps if available). One lyric line = one story beat. Lines change on a beat, often at a transition.
4. **Storyboard.** Map every lyric line to 1–3 shots following the *shot grammar* (wide establishing → character lineup → macro close-up of the key ritual action → reaction → journey wide with divine reflection → transition → night/cosmic resolution → loop back to opening). Fill the table in `story_and_music_adaptation.md`.
5. **Generate stills** with `prompt_library.md`: always prepend the **MASTER STYLE BLOCK**, add the character model-sheet text for each character on screen, attach 1–3 of your own reference frames as style refs (not included in this kit), generate 9:16 (1080×1920 or 768×1344). Keep character descriptions *identical* across shots (same colours, turban, halo, saree) — that is what keeps "same models".
   - Leave the bottom ~18 % of the image as simple foreground ground/water — the renderer covers it with the wooden stage ledge.
   - For reflection shots, put the **waterline at 45–60 % height** with the boat/characters sitting on it; the renderer builds the cosmic reflection below.
6. **Animate (optional but recommended)** each still with an image-to-video model using the *video motion prompts* (puppet-style jointed limb motion, locked camera, 5 s). If no video model: use stills — the renderer adds breathing/sway, flicker, birds, stars, diyas, embers.
7. **Write the EDL** (`edl_schema.md`, start from `examples/kevat_prasang_edl.json`): shots with start/end, `motion`, `reflection`, `overlays`, `transition_in`; lyrics; audio. Set `snap_to_beats: true`.
8. **Check stills first:** `python scripts/compose_puppet_reel.py edl.json --stills 1,5,10,20,...` → inspect `*_stills/contact_sheet.jpg`. Fix framing/colour issues.
9. **Render:** `--preview` (half-res, fast) then full. Output: H.264 1080×1920 30 fps, AAC, loudness −14 LUFS.
10. **Deliver** the MP4 + a caption block (Instagram caption with 5 hashtags, YouTube Shorts title & description) and the prompt list used, so the user can regenerate shots.

### No-code / no-Python fallback
Any editor (CapCut, Premiere, DaVinci, InShot) can follow `reference_breakdown.md`: 9:16, place
stills/clips per the storyboard, add a dark wood bar over the bottom 18 %, warm paper-grain
overlay at 8 % multiply, vignette, white Devanagari bold lyrics top-centre at ~7.5 % from top
with soft shadow, transitions = hard cut / 0.9 s dip-to-dark with diya glow / 1.2 s circular
orange tree-of-life disc wipe right→left.

## Non-negotiable style rules (summary — details in style_bible.md)
1. **Puppets, not cartoons**: flat side-profile figures, one visible eye, articulated joints (shoulder/elbow/wrist/knee), **white perforation dot lines** tracing garment edges and jewellery, thin dark **control rods** running down from hands to below frame.
2. **Backlit parchment light**: warm amber screen glow (#f3d9a4 → #c9894a), hand-painted paper/leather grain everywhere, soft vignette; night scenes = deep indigo (#0a1450–#3352c4) with white 4-point sparkle stars.
3. **Locked theatrical camera**: no fast camera moves; at most a gentle 6 % push/pan. Life comes from puppet motion + environment (birds, water shimmer, flame flicker).
4. **Stage ledge**: dark wooden strip at the bottom 18 % of every frame, never moves.
5. **Signature devices**: divine reflection water split; macro close-up of a ritual (feet washing, offering, garland); Madhubani tree-of-life disc wipe at chorus/section changes; diya dip-to-dark between story chapters; ending loops back to the opening shot.
6. **Lyrics**: one or two short Devanagari lines, white bold, top-centre, no karaoke colouring, change only on musical phrase boundaries.
7. **Music**: devotional bhajan, ~85–100 BPM, harmonic (vocal + harmonium/flute/tabla soft), mastered ≈ −14 LUFS; cuts on beats.

## Dependencies
`pip install numpy opencv-python pillow` (+ `librosa` optional) and ffmpeg with libass on PATH.
