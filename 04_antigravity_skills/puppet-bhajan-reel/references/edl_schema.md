# EDL schema — `compose_puppet_reel.py`

Paths are relative to the EDL file. Times in seconds.

```jsonc
{
  "output": "reel.mp4",
  "width": 1080, "height": 1920, "fps": 30,
  "audio": "song.mp3",          // optional; trimmed with audio_start / duration, loudnorm −14 LUFS
  "audio_start": 0,
  "duration": null,             // default = last shot end
  "snap_to_beats": true,        // needs librosa; moves cuts to nearest beat (±0.35 s)
  "fade_in": 0.4, "fade_out": 0.8,

  "stage_ledge": {"enabled": true, "height": 0.18},
  "grain": 0.07, "vignette": 0.38, "lamp_flicker": 0.025, "warmth": 0.06,

  "lyric_style": {              // all optional
    "font": "Noto Sans Devanagari",   // or "Nirmala UI"; fonts from resources/fonts are auto-loaded
    "size": 46,                       // px at render height (default 2.4 % of H)
    "margin_v": 115,                  // px from top (default 6 % of H)
    "outline": 1.6, "shadow": 3, "fade_ms": [120, 120]
  },

  "shots": [
    {
      "src": "shots/01.png",        // image (png/jpg/webp) or video (mp4/mov/webm)
      "start": 0.0, "end": 1.9,     // or "dur": 1.9 (chains after previous shot)
      "src_in": 0, "speed": 1.0,    // video only: in-point and speed
      "focus": [0.5, 0.5],          // cover-crop anchor (x,y 0..1)
      "motion": "none",             // none | breathe | sway | push_in | pull_out | pan_left | pan_right | rise
      "motion_amount": 1.0,
      "reflection": {               // optional water split
        "mode": "cosmic",           // cosmic | inverse | mirror
        "waterline": 0.5,           // fraction of height
        "src": null,                // optional separate image/video for the reflection (e.g. divine form)
        "stars": 26
      },
      "overlays": ["birds"],        // birds | stars | embers | fireflies | floating_diyas
      "transition_in": "cut"        // cut | diya_fade | tree_wipe | crossfade | light_bloom
                                    // or {"type": "tree_wipe", "dur": 1.2}; centred on this shot's start
    }
  ],

  "lyrics": [
    {"start": 0.0, "end": 20.4, "text": "केवट ने कहा रघुराई से,\\Nउतराई ना लूँगा हे भगवान"}
  ]
}
```

Notes
* Transitions overlap both shots by `dur/2` on each side; video clips hold their last frame if they run out.
* `--stills 1,5,10` renders PNGs + `contact_sheet.jpg` without encoding (lyrics are not burned in stills).
* `--preview` renders at half resolution for a quick check.
* Typical durations: tree_wipe 1.1–1.3 s, diya_fade 0.6–0.9 s, crossfade 0.5 s.
