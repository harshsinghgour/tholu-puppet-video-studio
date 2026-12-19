# Tholu Puppet Video Studio Kit — Complete Step-by-Step Setup & Usage Guide

Is ek folder mein aapko **100% Full-Motion, Pure Code-Animated Backlit *Tholu Bommalata* Leather Shadow-Puppet Reels (`1080x1920 @ 30 FPS`) + Procedural Raga BGM + HarfBuzz Devanagari Subtitles + High-CTR Nano Banana `9:16` Covers & `16:9` YouTube Thumbnails** banane ka poora studio setup mil jayega!

---

## Folder Contents (Is Folder Mein Kya-Kya Hai)

| File / Folder | Purpose |
| :--- | :--- |
| `00_START_HERE_SETUP_GUIDE.md` | Ye complete step-by-step setup & daily production guide |
| `01_Antigravity_Master_Guide.pdf` | **Not included in this kit** (illustrated playbook PDF omitted from this release) |
| `02_SETUP_WINDOWS.ps1` | **1-Click Automatic Windows Installer** (Python packages + Antigravity skills + self-test) |
| `03_requirements.txt` | Exact Python libraries list |
| `04_antigravity_skills/` | Complete Antigravity 2.0 global skills (`tholu-puppet-reel-studio` + companion engines & fonts) |
| `05_example_episodes/` | Real working full-motion Python code (Kakbhushundi P2, Trishul ka Rahasya, Yugon ka Hisaab) |
| `06_sample_covers_and_previews/` | Verified high-CTR `9:16` Covers, `16:9` Thumbnails & 10-page guide sheet |

---

## Part 1: One-Time PC Setup (Sirf Pehli Baar — 5 Minutes!)

### Step 1 — Install Prerequisites (Agar Naye PC Par Hain)
1. **Python 3.11+** install karein: https://www.python.org/downloads/ *(install karte waqt **"Add python.exe to PATH"** zaroor tick karein!)*
2. **FFmpeg Full Build** (with `libass` + `libharfbuzz` for Hindi Devanagari subtitles!) install karein:
   - PowerShell mein run karein:
     ```powershell
     winget install Gyan.FFmpeg
     ```
   - Ya https://www.gyan.dev/ffmpeg/builds/ se `ffmpeg-release-full.7z` download karke `bin` folder ko System PATH mein add karein.
3. **Google Antigravity** install & signed in hona chahiye (Nano Banana `image-generator` built-in milta hai).

### Step 2 — Run the 1-Click Automatic Installer (`02_SETUP_WINDOWS.ps1`)
Is folder mein **PowerShell** open karein aur ye command run karein:

```powershell
powershell -ExecutionPolicy Bypass -File .\02_SETUP_WINDOWS.ps1
```

Ye script automatically:
1. Check karegi ki `python` aur `ffmpeg` (`libass` + `harfbuzz`) sahi installed hain.
2. `03_requirements.txt` se saari Python libraries (`skia-python`, `opencv-python`, `pillow`, `numpy`, `scipy`, `soundfile`, `faster-whisper`) install karegi.
3. `04_antigravity_skills/` ke teeno skills (`tholu-puppet-reel-studio`, `puppet-bhajan-reel`, `kathamotion-animator` + `NotoSansDevanagari-Bold.ttf` font) ko Antigravity ke global folder **`%USERPROFILE%\.gemini\config\skills\`** mein install kar degi.
4. `studio_cli.py --help` aur `puppet_engine_base.py` ka live smoke-test run karke confirm karegi ki setup **100% READY** hai!

> **Manual Setup Option (Mac / Linux ya bina script ke):**
> 1. `pip install -r 03_requirements.txt`
> 2. Copy all folders inside `04_antigravity_skills/` into `~/.gemini/config/skills/`
> 3. Run `python ~/.gemini/config/skills/tholu-puppet-reel-studio/scripts/studio_cli.py --help`

### Step 3 — Restart / Open a New Antigravity Chat
Nayi Antigravity chat open karein — `tholu-puppet-reel-studio` skill automatically Antigravity ke Available Skills list mein load ho jayega!

---

## Part 2: Roz Nayi Viral Reel Kaise Banayein (3 Simple Steps!)

### Step A — Viral Hindi Script Banwayein (Mode A)
Antigravity chat mein ye prompt bhejein:
```text
Use tholu-puppet-reel-studio skill.
Topic: Barbarik ke 3 Baan (Mahabharat)
Hook: 'Ek yodha ke paas sirf 3 baan the, aur wo akela poora Mahabharat khatam kar sakta tha?'
Comment sawal: 'Agar Barbarik ladte toh Mahabharat kitni der chalta?'
Give me the 75-second ElevenLabs Shuddh Devanagari script.
```
- Antigravity aapko **200–218 words (~75s)** ki script dega jisme saare bade numbers natural spoken Hindi mein honge taaki voiceover bilkul natural aaye.

### Step B — ElevenLabs Voiceover Generate Karein
1. https://elevenlabs.io par jaayein.
2. Voice select karein: **your chosen Hindi voice** (pick a voice and tune stability/similarity to taste).
3. Antigravity wali Devanagari script paste karein -> Generate -> `.mp3` Downloads mein save kar lein.

### Step C — 1 Prompt Mein Poori 30 FPS Puppet Reel + Covers Banwayein (Mode B)
Antigravity chat mein apni `.mp3` file ka path bhejein:
```text
Use tholu-puppet-reel-studio skill on:
"<path-to-your-voiceover.mp3>"
Render the 100% pure code-animated full-motion 30 FPS Tholu Bommalata puppet reel, high-CTR Nano Banana 9:16 Cover & 16:9 YouTube Thumbnail, and YouTube + Instagram publishing pack.
```

Antigravity automatically ye poori 7-stage pipeline chala dega:
1. **Transcribe & Pause Sync:** `studio_cli.py transcribe` (PyAV-safe Whisper + 0.03s RMS pause map).
2. **Procedural Raga BGM Mix:** `studio_cli.py mix-bgm` (`devotional` / `shaiva` / `cosmic`, sidechain-ducked).
3. **High-CTR Nano Banana Art + 3D Gold Titles:** Text-free `9:16` Cover + `16:9` YouTube Thumbnail -> `studio_cli.py compose-covers` (`Spacing=0, Bold=-1` HarfBuzz 3D metallic gold Hindi titles!).
4. **12 Bespoke Full-Motion Scenes (`skia-python`):** Zero static AI images, zero recycled sets, live control rods, reflections, floating diyas, macro close-up, `tree_wipe` & `diya_fade`.
5. **15-Frame Visual Preview Gate (`--preview`):** Har frame visually inspect & fix (zero floating feet, zero overlap, zero tofu fonts).
6. **Full `1080x1920 @ 30 FPS` Encode (`-14 LUFS`, Safe-Zone `margin_v=255`):** Live MP4 streams + 6 live Devanagari frames verified!
7. **Publishing Pack:** Ready-to-copy YouTube Shorts Title/Description + Instagram Caption (5 hashtags) + pinned comment sawal!

---

## Part 3: Standalone CLI Commands (Manual Control Ke Liye)

Aap `studio_cli.py` ke 4 subcommands seedhe PowerShell mein bhi chala sakte hain:

```powershell
$CLI = "$HOME\.gemini\config\skills\tholu-puppet-reel-studio\scripts\studio_cli.py"

# 1. Transcribe MP3 -> vo.wav + vo_words.json
python $CLI transcribe --mp3 "voice.mp3" --out-dir ".\my_reel"

# 2. Mix Procedural Raga BGM (devotional | shaiva | cosmic)
python $CLI mix-bgm --wav ".\my_reel\vo.wav" --out ".\my_reel\mixed.wav" --raga shaiva --bells "0.1,24.0,45.0,68.0"

# 3. Composite 3D Gold Hindi Titles onto text-free Nano Banana Cover & Thumbnail
python $CLI compose-covers --cover-raw "raw_9x16.jpg" --thumb-raw "raw_16x9.jpg" --slug "my_story" `
  --badge "कथा का रहस्य" --line1 "पहली लाइन" --line2 "दूसरी लाइन?" --bottom-tag "महादेव का सच!" --handle "@yourhandle"

# 4. Verify Final MP4 streams & extract 6 QA frames
python $CLI verify-mp4 --mp4 "final_reel.mp4" --out-dir ".\qa_frames" --prefix "qa" --times "1.2,18,32,52,66,76"
```

---

## Troubleshooting Quick-Fixes

- **Hindi covers par dotted circles (`◌`) aa rahe hain?** -> `studio_cli.py` mein hamesha `Spacing=0` aur `Bold=-1` use hota hai; custom ASS styles mein bhi `Spacing=0` rakhein.
- **Skia numeric plaques par `▯▯▯` boxes?** -> `NotoSansDevanagari-Bold.ttf` mein English `A–Z` nahi hota; `puppet_engine_base.py` automatically `C:\Windows\Fonts\segoeuib.ttf` use karta hai.
- **`ffmpeg: ass filter not found`?** -> Normal essentials build mein `libass` nahi hota; `winget install Gyan.FFmpeg` (full build) install karein.
- **Windows Smart App Control `skia` DLL warning?** -> Fresh PowerShell window mein `python -c "import skia; print('OK')"` run karke verify karein.

**Note: the illustrated master-guide PDF and reference-frame images are not included in this kit - see README.md.**
