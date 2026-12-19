---
name: tholu-puppet-reel-studio
description: >-
  End-to-end production pipeline for 100% full-motion, pure code-animated
  backlit Tholu Bommalata leather shadow-puppet vertical 9:16 Hindi mythology
  Reels and YouTube Shorts (1080x1920 @ 30 FPS, zero static AI video/stills),
  bundled with procedural devotional BGM, HarfBuzz Devanagari subtitles, and
  high-CTR Nano Banana 9:16 Covers & 16:9 YouTube Thumbnails. Use when the user
  asks to write a viral Hindi mythology script, animate a voiceover MP3 into a
  full-motion shadow-puppet reel, or generate matching high-CTR covers and
  thumbnails.
---

# Tholu Puppet Reel Studio (Full-Motion Code-Animated Reels + High-CTR Covers)

This skill orchestrates the complete studio workflow from raw topic idea to a
broadcast-ready `1080x1920 @ 30 FPS`, `-14 LUFS` full-motion shadow-puppet reel
plus high-CTR `9:16` Cover and `16:9` YouTube Thumbnail.

> [!IMPORTANT]
> **Hard Quality Rules (Never Violate):**
> 1. **100% Pure Code-Animated Full-Motion Puppets (`skia-python`):** NEVER use
>    static AI stills or Ken Burns pan/zoom on images for the video scenes.
>    Every single frame (`30 FPS`) must animate articulated limbs, rivets, live
>    wooden control rods, props, particles, and camera reflections in code.
> 2. **Zero Recycled Sets:** Build bespoke characters, props, and 4 fresh
>    environments for every new story — never reuse sets from a previous story.
> 3. **Always Bundle High-CTR Covers & Thumbnails:** Generate text-free Nano
>    Banana (`image-generator`) art for `9:16` Cover + `16:9` Thumbnail and
>    composite 3D metallic gold HarfBuzz Devanagari typography via `studio_cli.py`.
> 4. **Visual QA Gate Before Full Render:** Always run `--preview` (15-frame
>    contact sheet + close-ups) and inspect every frame with `read_file` BEFORE
>    launching the full 30 FPS render.

## Dependencies

This skill builds on two sibling global skills (reference them rather than
duplicating their modules):
- **`puppet-bhajan-reel`** (`~/.gemini/config/skills/puppet-bhajan-reel/`):
  Provides `compose_puppet_reel.py` (`StageLook`, `Reflection`, `Overlays`,
  `make_tree_disc`, `tree_wipe`, `diya_fade`, `light_bloom`, `write_ass`) and
  bundled `resources/fonts/NotoSansDevanagari-Bold.ttf`.
- **`kathamotion-animator`** (`~/.gemini/config/skills/kathamotion-animator/`):
  Provides `skeletal_camera_engine.py` (`extract_voiceover_envelope`) for
  audio-reactive puppet gestures and speaking animations.

## Two Entry Modes

- **Mode A — Topic Given (No Audio Yet):** Follow **Stage 1** to write a viral
  `200–218` word (`~74–78s`) Shuddh Devanagari script ready for ElevenLabs, and
  stop to await the user's MP3 path.
- **Mode B — ElevenLabs Voiceover MP3 Provided:** Run **Stages 2–7** end-to-end
  in a fresh scratch directory (`~/.gemini/antigravity/scratch/<story_slug>/`).

---

## Production Pipeline

### Stage 1: Viral Shastric Script (Mode A)
Read [viral_script_blueprint.md](./references/viral_script_blueprint.md).
- Target `200–218` words (`~74–78s` at ~2.7 words/sec).
- Open with a **0–3s curiosity hook** directly naming the twist.
- Write ALL large numbers in **natural spoken Devanagari words** inside the
  ElevenLabs script (e.g., `सत्रह लाख अट्ठाईस हज़ार`, never raw `17,28,000`) so
  Hindi TTS pronounces them cleanly; show crisp digits on-screen in the video.
- End with a debate-sparking comment question.

### Stage 2: Exact Audio Transcription & Devotional BGM (Parallel With Stage 3)
Run the unified CLI helper [studio_cli.py](./scripts/studio_cli.py):

```powershell
python "$HOME\.gemini\config\skills\tholu-puppet-reel-studio\scripts\studio_cli.py" transcribe `
  --mp3 "<PATH_TO_MP3>" --out-dir "<PROJECT_DIR>"

python "$HOME\.gemini\config\skills\tholu-puppet-reel-studio\scripts\studio_cli.py" mix-bgm `
  --wav "<PROJECT_DIR>\vo.wav" --out "<PROJECT_DIR>\mixed_audio.wav" `
  --raga shaiva --bells "0.1,23.4,43.2,68.5"
```
Supported `--raga` moods: `devotional` (D major/Bansuri), `shaiva` (Raga Bhairav
+ Damaru pulse), `cosmic` (C# drone + Kaal-Chakra pulse).
Inspect `vo_words.json` (`segments` + RMS `pauses`) to lock every subtitle cue
and scene cut to the exact centisecond.

### Stage 3: High-CTR Nano Banana Cover (`9:16`) & Thumbnail (`16:9`)
Launch two `image-generator` subagents in parallel using the zero-text templates
in [viral_script_blueprint.md](./references/viral_script_blueprint.md):
1. **`9:16` Reel/Shorts Cover:** Clean starry/dark top 24% and carved wooden
   bottom 14%; center 58% crops cleanly into a `1:1` Instagram profile grid.
2. **`16:9` YouTube Thumbnail:** Dramatic split-contrast hero subjects left and
   right framing a spotless dark upper-center negative-space pocket for giant
   3D metallic gold Hindi title text.

Inspect both raw images via `read_file`. Once clean, composite 3D metallic gold
HarfBuzz Devanagari titles (using `Spacing=0, Bold=-1` — never `Spacing=1`):

```powershell
python "$HOME\.gemini\config\skills\tholu-puppet-reel-studio\scripts\studio_cli.py" compose-covers `
  --cover-raw "<RAW_9x16_JPG>" --thumb-raw "<RAW_16x9_JPG>" `
  --slug "<STORY_SLUG>" `
  --badge "<PILL_BADGE_HINDI>" `
  --line1 "<HERO_LINE_1_HINDI>" --line2 "<HERO_LINE_2_HINDI>" `
  --bottom-tag "<BOTTOM_HOOK_HINDI>" --handle "@yourhandle"
```
Inspect both final composited JPGs via `read_file` to verify zero overlap and
perfect Devanagari matras.

### Stage 4: Build Bespoke Story Rigs & 12-Scene Director
Import reusable primitives from [puppet_engine_base.py](./scripts/puppet_engine_base.py)
and build story-specific characters, signature props, and 4 new backlit sets:
- **S01 (Hook):** Cosmic horizon set (`waterline=0.565`) with live `Reflection`.
- **S02–S05:** Story setup & rising tension across bespoke palace/temple/forge sets.
- **S06 (Signature Macro Close-Up):** Plain backlit amber parchment screen with
  oversized articulated forearm/hand + brass wrist rivet + live wooden rod
  performing the iconic ritual/action.
- **S07–S11:** Escalation, climax transformation/reveal, cosmic meaning, using
  `tree_wipe`, `diya_fade`, and `light_bloom` transitions.
- **S12 (Finale & Comment CTA):** Starry dawn/night horizon with live
  `Reflection` + `floating_diyas` overlay.

### Stage 5: Mandatory 15-Frame Preview & Visual QA Gate
Run `render_<slug>_reel.py --preview` to render a `5x3` contact sheet plus
full-resolution close-ups. Check every item in
[style_and_qa_checklist.md](./references/style_and_qa_checklist.md) via
`read_file` (grounding, rod locks, zero tofu fonts, subtitle safe zone `y > 400`).
Fix every defect and re-run `--preview` until all 15 tiles are museum-grade.

### Stage 6: Full `1080x1920 @ 30 FPS` Render & Live MP4 Verification
Run the full render in the background (`NotificationTimeoutSeconds: 2100`, do
not poll). Once exited with code `0`, run stream + live frame verification:

```powershell
python "$HOME\.gemini\config\skills\tholu-puppet-reel-studio\scripts\studio_cli.py" verify-mp4 `
  --mp4 ".\output\<slug>_FULL_MOTION_PUPPET_reel.mp4" `
  --out-dir "<ARTIFACT_DIR>" --prefix "<short>_mp4" `
  --times "1.2,18.0,32.0,52.0,66.0,76.0"
```
Inspect all 6 extracted live MP4 JPGs via `read_file` to confirm `libass`
Devanagari shaping, `\\N` line wraps, and YouTube Shorts Safe-Zone clearance.

### Stage 7: Delivery Pack
Deliver to the user:
1. Clickable `file:///` links to the MP4, `9:16` Cover, `16:9` Thumbnail, clean
   masters, and scripts.
2. Ready-to-copy **YouTube Shorts Title & Description** and **Instagram Reel
   Caption (exactly 5 hashtags)**.

---

## Common Mistakes to Avoid
- **Dotted circles (`◌`) on Hindi covers:** Always set `Spacing=0` and `Bold=-1`
  in `libass` ASS styles; any non-zero `Spacing` breaks HarfBuzz Devanagari.
- **Literal `\n` in ASS subtitles:** Always use double-escaped `\\N` inside
  `LYRICS` strings for `write_ass()`.
- **Tofu boxes (`▯▯▯`) in Skia text:** `NotoSansDevanagari-Bold.ttf` lacks
  Latin `A–Z`. Use `C:\Windows\Fonts\segoeuib.ttf` for English/numeric plaques.
- **Floating seated puppets:** Keep `pelvis_off = -58.0` for `seated=True` and
  `-60.0` for `kneeling=True` (included automatically in `puppet_engine_base.py`).
- **Faster-Whisper PyAV crash on Windows:** Always decode audio via `ffmpeg` to
  16 kHz mono `f32le` NumPy array (`studio_cli.py transcribe` handles this).
