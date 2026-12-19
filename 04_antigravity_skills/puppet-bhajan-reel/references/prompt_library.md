# Prompt Library (works with any image / video model)

How to use: **MASTER STYLE BLOCK + CHARACTER TEXT(s) + SHOT TEXT + framing note**, then the negative
prompt. Attach 1–3 of your own reference images (e.g. from a `resources/reference_frames/` folder you create - reference frames are not included in this kit) as style references whenever the model
supports it. Always 9:16.

Model-specific switches
* Midjourney: add `--ar 9:16 --style raw --sref <ref frame url> --cref <character frame url> --cw 60`
* Flux / SDXL: use IP-Adapter / Redux with a reference frame at 0.5–0.7 strength; CFG 3.5 (Flux) / 6 (SDXL).
* Gemini / Imagen / GPT-Image / Ideogram: upload reference frame(s) and say *"Match the exact art style, lighting, puppet design and character designs of the attached image."*
* Kling / Veo / Runway / Hailuo / Wan image-to-video: use the still as first frame, 5 s, **camera: static**, motion prompt from section D.

---
## A. MASTER STYLE BLOCK (prepend to every image prompt)
```
Traditional Indian leather shadow puppet theatre (Tholu Bommalata / Togalu Gombeyaata style), flat 2D
articulated puppet characters in strict side profile with one almond kohl eye, visible round rivet
joints at shoulders, elbows, wrists and knees, intricate white perforated dot patterns tracing every
garment edge and jewellery, thin dark wooden control rods attached to the hands running down out of
frame. Backlit warm parchment screen glow, hand-painted Madhubani and Pattachitra folk-art scenery with
dotted outlines, translucent painted leather texture, visible paper grain, soft vignette, warm amber and
ochre palette with deep indigo night tones. Straight-on theatrical stage view, vertical 9:16 composition,
bottom 18% simple dark ground, top 12% clean sky space for text. Devotional, serene, cinematic, highly detailed.
```

## B. CHARACTER TEXT (paste the ones on screen — never paraphrase)
* **RAM:** `Lord Ram puppet: steel-blue teal skin, tall black hair-knot crown with gold ornaments, round golden sun-ray halo with dotted rim behind his head, long golden bow and quiver, saffron-rust dhoti with white dotted borders, pearl necklaces and armlets, serene expression`
* **SITA:** `Sita puppet: fair golden skin, deep red saree with gold dotted floral motifs, red veil covering her head with gold border, nose ring and gold jewellery, graceful`
* **LAKSHMAN:** `Lakshman puppet: golden wheat skin, hair-knot crown, bow on shoulder, maroon dhoti with dotted armour lines`
* **KEVAT:** `Kevat the boatman puppet: dark brown skin, red and white tied turban, bare chest with white dotted patterns, short off-white dhoti with beige wrap, holding a long bamboo pole, humble devoted posture`
* **KEVAT WIFE:** `Kevat's wife puppet: brown skin, dark green saree with gold dots, veil over head, red bangles, seated`
* **KEVAT SON:** `small boy puppet: brown skin, top-knot hair, white dhoti, dotted chest`
* **SAGE:** `old sage puppet: saffron robes, long white beard, rudraksha beads`
* **HANUMAN:** `Hanuman puppet: orange-red monkey face in profile, golden crown, golden mace, red langot, long curled tail with dotted pattern`
* **KRISHNA:** `Krishna puppet: dark blue skin, peacock feather crown, yellow pitambar with dotted borders, bamboo flute, golden halo`
* **SHIVA:** `Shiva puppet: ash-blue skin, matted hair with crescent moon and Ganga, snake around neck, trishul with damaru, tiger-skin wrap`

## C. SHOT TEXT (the reference's shot types — swap characters/props for new stories)
1. **Divine-reflection boat (hook / journey)**
   `Wide side view of a carved wooden boat with a red stripe on a calm river at sunset; [KEVAT] standing at the back poling, [RAM] seated in front. Spiky golden Madhubani sun upper right, palm silhouettes, temple spire on the far bank, two flamingos flying. The waterline is exactly at 50% of the image height, boat sitting on it; below the waterline only calm dark water.`
   (the renderer creates the cosmic starry reflection below — or generate it directly: `below the waterline the reflection shows a deep indigo starry night where the deity holds the oar`)
2. **Ghat lineup / arrival**
   `Riverside stone ghat platform with steps, huge green tree canopy with dotted leaf outlines in the top-left corner, temple silhouette and palm trees, sun disc. From left: [LAKSHMAN], [SITA], [RAM] facing right toward [KEVAT] who greets with folded hands; a wooden basin filled with flower petals between them; boat moored at the right edge.`
3. **Macro ritual close-up**
   `Extreme close-up on a plain warm amber glowing backlit screen: [RAM]'s blue foot resting in a large carved wooden basin filled with rose and marigold petals, a dark brown hand with a red thread bracelet pouring a glowing stream of water from a brass lota onto the foot. Oversized puppet parts with dotted perforations.`
   (variants: offering a garland, tying rakhi, feeding prasad, touching feet, lighting a diya)
4. **Family reaction**
   `Same ghat without the tree: [KEVAT WIFE] seated beside the wooden basin, [KEVAT SON] standing and gesturing excitedly, stone wall with dotted bands behind, sun upper right.`
5. **Departure wide**
   `Boat leaving the ghat: [RAM], [SITA], [LAKSHMAN] seated in the boat, [KEVAT] poling at the back, [KEVAT WIFE] and [KEVAT SON] watching from the shore at left, flamingos, misty river below.`
6. **Inverse / role reversal (metaphor)**
   `Upper half: deep indigo night sky full of white four-point sparkle stars, [RAM] standing at the back of the boat holding the bamboo pole, [KEVAT] seated in front with folded hands. Waterline at 55%; lower half shows a warm sunset-coloured blurred reflection.`
7. **Offer & refusal**
   `Golden field bank with horizontal grass bands outlined by dotted lines, palm tree and hills. [RAM] at left raising his palm in blessing, [SITA] centre offering a glowing gold ring with outstretched hand, [KEVAT] right with folded hands politely refusing, boat prow at right edge.`
8. **Everyday-service montage**
   `River at dusk, magenta and violet sky, [KEVAT] poling the boat carrying [SAGE] (or a villager, a covered clay pot), sun setting at the left.`
9. **Cosmic night resolution**
   `Deep indigo cosmos over a dark river, glowing nebula light on the right, many floating clay diyas on leaf boats glowing on the water, [KEVAT] alone in the boat with folded hands, [RAM] appearing behind him as a luminous blue divine form holding the pole.`
10. **Loop shot** — repeat prompt 1 with the same seed / first frame.

Tree-of-life disc wipe, diya fade, stage ledge, grain and lyrics are added by the renderer — **do not**
put text, borders or watermarks in generated images.

## D. IMAGE-TO-VIDEO MOTION PROMPTS (5 s, static camera)
* Generic: `Leather shadow puppet animation, characters move only by pivoting at their joints like rod puppets, slight bobbing, rods sway with the hands, flat 2D cut-out, no facial animation, static locked camera, gentle water shimmer, birds gliding right to left, warm light flicker.`
* Walk-on: `the puppets glide in from the left with small up-down bobbing steps, arms swinging stiffly from the shoulder joint.`
* Pour: `the hand tilts the brass lota slowly and a glowing stream of water flows onto the foot, petals float.`
* Poling: `the boatman pushes the bamboo pole down and back in a slow rhythmic loop, boat drifts slightly, reflection ripples.`
* Offer: `Sita extends her arm from the shoulder joint, the ring glows and pulses; the boatman bows with folded hands.`
* Night: `stars twinkle, diyas flicker and bob on the water, the divine figure fades in with a soft glow.`
Negative (video): `camera movement, zoom, morphing faces, 3D, realistic humans, lip sync, extra limbs, text`.

## E. NEGATIVE PROMPT (images)
```
3d render, pixar, anime, manga, photorealistic, realistic human skin, front-facing face, two eyes visible,
extra limbs, deformed hands, modern clothes, neon, glossy plastic, lens flare, text, letters, subtitles,
watermark, logo, frame border, blurry, low detail, cropped heads
```

## F. MUSIC / VOICE PROMPTS (if the user has no song)
* Suno / Udio / Lyria / ElevenLabs Music:
  `Hindi devotional bhajan, 92 BPM, soft male lead vocal with gentle chorus, harmonium, bansuri flute, light tabla and manjira, warm reverb, serene and emotional, 60 seconds, lyrics: <your lines>`
* Keep each lyric line ≈ 8 beats (≈ 5.2 s at 92 BPM); structure: refrain → couplet → couplet → resolution → refrain.
