# Story & Music Adaptation Guide

Goal: produce a NEW reel with the same storyline *shape*, characters, sets and edit rhythm as the
reference — for any bhajan, katha moment or devotional song.

## 1. The 10-beat devotional story template (from the reference)
| Beat | Purpose | Reference example | Typical length |
|---|---|---|---|
| 1 Hook image | devotee + deity in one iconic wide frame, divine reflection hints the truth | Kevat poling, Ram seated, cosmic reflection | 2 s |
| 2 Arrival | characters enter, devotee's humble greeting | Ram-Sita-Lakshman meet Kevat at the ghat | 6–8 s |
| 3 Ritual close-up | the single most emotional physical act, macro | washing Ram's feet | 4–5 s |
| 4 Community | family/villagers react, share grace | wife & son with the basin | 2–3 s |
| 5 Journey | crossing / travel wide | boat departs | 2–5 s |
| 6 Metaphor | inverse reflection = roles reverse | Ram holds the pole, Kevat sits | 4–5 s |
| 7 Offer & refusal | material vs spiritual | Sita's ring declined | 8–10 s |
| 8 Service montage | time passes, devotion continues | ferrying a sage at dusk | 4–5 s |
| 9 Cosmic resolution | night, diyas, deity's divine form appears | Ram takes the pole in the cosmos | 5 s |
| 10 Loop | repeat hook composition on the refrain | boat at sunset | 6–12 s |

## 2. Ready story mappings (same characters/sets)
* **Shabari ke ber** — Hook: Shabari sweeping the path, Ram's reflection in a pond · Ritual close-up: tasting berries · Offer: Lakshman hesitates, Ram eats · Cosmic: Shabari ascends with diyas.
* **Sudama–Krishna** — Hook: Sudama walking, Krishna reflection · Ritual: Krishna washing Sudama's feet with tears · Offer: handful of rice (poha) · Montage: Sudama's hut turns golden · Loop.
* **Hanuman meets Ram (Kishkindha)** — Ritual: Hanuman touching Ram's feet · Metaphor: Hanuman opens chest showing Ram-Sita · Cosmic: flying over the ocean at night.
* **Mirabai** — Hook: Mira with tanpura, Krishna reflection · Ritual: drinking the poison cup that turns to nectar · Cosmic: merging into Krishna's idol.
* **Bharat milap / paduka** — Ritual: placing Ram's padukas on head · Montage: padukas on the throne through seasons.
* **Ganga avtaran, Ahilya uddhar, Jatayu, Vibhishan sharan** — same beat map.

## 3. Lyric-to-shot rules
1. One lyric line ≈ 8 beats (≈ 5 s at 90–95 BPM) ≈ 1 shot (refrain may span several shots).
2. The image must **literally illustrate the line** ("main nadi-naal ka kevat hoon" → boat wide; "tum bhavsagar ke malik ho" → cosmic/inverse shot).
3. Chapter change (new place/time/emotion) → **diya_fade**. New couplet/section → **tree_wipe**. Same scene continuing → **cut**.
4. Repeat lines get a *new* angle on the same set (not the same image).
5. Start and end on the refrain with the same composition → seamless Reels loop.
6. Lyrics: max 2 lines, max ~28 Devanagari characters per line, keep original spelling of the bhajan (chandrabindu, nukta).

## 4. Storyboard table (fill this before generating anything)
| # | start–end | lyric | beat | set | characters | action | device (reflection/overlay) | transition_in | image prompt id |
|---|---|---|---|---|---|---|---|---|---|

## 5. Timing a song
* Run `scripts/analyze_reference.py song.mp4` (or on the audio) → `meta.json` has `tempo_bpm` + `beats`.
* Mark where each sung line starts (listen, or Whisper with word timestamps: `whisper song.mp3 --language hi --word_timestamps True`).
* ffmpeg builds with `--enable-whisper` can also transcribe directly: `ffmpeg -i song.mp3 -af "whisper=model=ggml-base.bin:language=hi:destination=lyrics.srt:format=srt" -f null -` (needs a whisper.cpp ggml model file).
* Snap shot boundaries to the nearest beat (`"snap_to_beats": true` in the EDL does it automatically within ±0.35 s).
* Target length 45–75 s for Reels/Shorts; trim the song with `audio_start` + `duration`.

## 6. Caption block template (deliver with every reel)
```
INSTAGRAM: <hook line in Hindi> 🙏 <2-line story summary> | <CTA: "Jai Shri Ram likhiye"> 
#jaishriram #bhajan #ramayan #shadowpuppet #reels
YOUTUBE TITLE (<80 chars): <Bhajan name> | <Prasang> | Puppet Animation 🙏
YOUTUBE DESCRIPTION: story, scripture reference (e.g. Ramcharitmanas, Ayodhya Kand), lyrics, credits, 5 hashtags
```
