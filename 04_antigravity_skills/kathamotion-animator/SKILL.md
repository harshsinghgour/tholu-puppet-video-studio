---
name: kathamotion-animator
description: >-
  Studio-grade 2D/2.5D skeletal character animation, multi-plane parallax camera
  cinematography, audio-reactive gesture sync, and smooth scene transitions for
  backlit Tholu Bommalata leather shadow-puppet
  and Madhubani folk-art vertical 9:16 reels. Activate this skill whenever creating,
  animating, or upgrading mythological video reels or character animations.
---

# `kathamotion-animator` — Studio-Grade 2D/2.5D Folk-Art Animation Skill

## Overview

This skill upgrades vertical `9:16` (`1080x1920`) mythological reels from stepped sprite loops into **fluid, continuous skeletal & cinematic animation** while preserving the viral backlit *Tholu Bommalata* (leather puppet) + *Madhubani* folk-art aesthetic.

## Core Animation Stack Installed

- **`skia-python`**: Sub-pixel hardware-grade 2D Bezier paths, gradients, and anti-aliased strokes.
- **`opencv-python` (`cv2`)**: High-speed sub-pixel affine limb rotation (`cv2.warpAffine`), multi-plane parallax camera zoom/pan, and motion blur.
- **`scipy` & `numpy`**: Cubic-spline keyframe interpolation, spring-damper physics, and particle systems.
- **`soundfile` & `moviepy`**: Voiceover RMS amplitude extraction (`audio_env[frame]`) for real-time speech-synchronized hand gestures, head nods, and divine aura pulsation.
- **`gdi32` (Windows Uniscribe)**: Native Devanagari shaping (`Nirmala UI Bold`) for word-by-word `#63e6be` cyan-highlighted Hindi subtitles.

---

## 6 Mandatory Rules for Fluid Animation & Originality

### 0. 100% Original Bespoke Backgrounds, Borders & Props Per Reel (ZERO Recycled Sets)
- **NEVER reuse background sets, arch borders, portals, sky panoramas, or mandala wheels from a previous video's script.**
- Every new episode MUST have its own bespoke regional Indian folk-art sub-style and 10–12 brand-new environment sets tailored to that scripture:
  - *Ramayana / Garuda & Kakbhushundi*: Andhra *Tholu Bommalata* & Mithila *Madhubani* stepped temple arches.
  - *Krishna Leela / Bhagavatam (Brahma Vimohana)*: Nathdwara *Pichwai* peacock-and-lotus arches, *Kadamba* groves, *Govardhan* hills, *Yamuna* lotus ghats, *Hamsa-Vahana* cloud chariots, and *Brahmanda-Kamala* lotus portals.
- Every background set must contain **live animated environmental elements** (rippling river waves, bobbing lotuses, swinging temple bells, swaying *Kadamba* blossoms, spinning *Sudarshana Chakras*, and cycling weather/seasons) so the background itself feels alive.

### 1. Continuous Sub-Pixel Joint Kinematics (Never Use 4-Frame Stepped Loops)
- **Bad:** `pose_idx = (frame_idx // 3) % 4` (causes robotic 8 FPS stepping).
- **Good:** Compute continuous floating-point joint angles on every frame `t = frame_idx / FPS` using `skeletal_camera_engine.py`:
  - **Breathing & Torso Float:** `breath_y = 5.5 * math.sin(t * 2.2)`
  - **Articulated Arm & Hand Arcs:** Rotate upper arm, forearm, and hand around brass rivet pivots `(px, py)` using `cv2.warpAffine` with `cv2.INTER_LINEAR` sub-pixel interpolation.
  - **Ease-In-Out Keyframes:** Use `ease_in_out_cubic(u)` or `spring_step(u)` for dramatic actions (drawing a bow, bowing in *Pranam*, raising *Sudarshana Chakra*, lifting calves with *Maya*).

### 2. Audio-Reactive Speech & Aura Synchronization
- Extract the voiceover's frame-by-frame RMS energy using `extract_voiceover_envelope(mp3_path, fps, total_frames)` in [skeletal_camera_engine.py](./scripts/skeletal_camera_engine.py).
- Multiply the speaking character's **gesture amplitude**, **subtle head tilt (`±2.5°`)**, and **halo/Nada ripple brightness** by `0.35 + 0.65 * env[frame_idx]` so the character visibly speaks in exact sync with the narrator's voice!

### 3. Locked Static Stage Frame (NO Camera Zoom/Pan Effect)
- **DO NOT apply whole-frame camera zoom or pan (`apply_camera_zoom_pan`) to the canvas.**
- Keep the outer folk-art temple arch border (`Torana`), pillars, and stage floor **100% locked and rock-steady** across the entire video (matching our original viral reels), while animating the characters, props, and sacred geometry wheels smoothly inside the stage!

### 4. Secondary Motion & Overlapping Action
Every scene must include at least **3 continuous secondary motions**:
- Flickering *Deepastambha* oil-lamp flames (`flame_phase = t * 5.2`);
- Rising golden *Prana* ember particles with horizontal sine drift;
- Rotating sacred geometry rings (*Sudarshana Chakra*, *Kalachakra*, dotted *Prabhavali* aura arcs).

### 5. Smooth 8-Frame Cross-Dissolve & Light-Bloom Scene Transitions
- Never hard-cut abruptly between all 35–36 scenes.
- Within `±0.18s` (`4 frames` before and `4 frames` after each `SCENE_BOUNDARIES[i]`), apply `blend_scene_transition(frame_a, frame_b, u, mode="dissolve_bloom")` so scenes flow seamlessly into one another.

### 6. Mandatory Social Media Delivery Package & `< 2.5 Minute` (`< 145s`) Duration Rule
- **Strict Reel & Script Duration Limit (`< 2.5 Minutes` / `< 140 Seconds`):** Every reel MUST be strictly below `2.5 minutes` (`115s–138s`). **Keep all Hindi voiceover scripts strictly between `200–230` words (`~1,100–1,300` characters)** so that ElevenLabs generates a raw MP3 under `2.5 minutes` directly without needing heavy speed-up. If an ElevenLabs MP3 still exceeds `140s`, automatically compact inter-sentence silences (`<= 80ms`) so the final MP4 is always `< 140s`.
- Always stick to the signature **Backlit Folk-Art (*Tholu Bommalata* + *Pichwai* + *Madhubani*)** visual style with a **100% locked stage frame (ZERO camera zoom effect)**.
- **Every time a script or finished video reel is delivered**, ALWAYS include a ready-to-copy publishing block (in English & Hindi) containing:
  1. **Instagram Reel Full Caption** (engaging hook, story summary, call-to-action, and **exactly 5 high-reach hashtags** at the end).
  2. **YouTube Title** (high-CTR, curiosity-driven title under 70–85 characters) & **Full YouTube Description** (story overview, scripture reference, chapter/timestamps, and 5 hashtags).

---

## Quick Start Usage

Import the helper engine in any reel renderer script:

```python
from pathlib import Path
import sys
sys.path.insert(0, str(Path.home() / ".gemini/config/skills/kathamotion-animator/scripts"))
import skeletal_camera_engine as sce
```
