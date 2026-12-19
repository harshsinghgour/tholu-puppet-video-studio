# Tholu Puppet Video Studio Kit

Antigravity skills and example Python code for making **Tholu Bommalata
(leather shadow-puppet) Hindi mythology reels** - vertical **1080x1920
(9:16)** videos with code-animated puppet scenes, Devanagari subtitles,
procedural background music mixing, and reel-cover / YouTube-thumbnail
composition.

This is a cleaned public copy of a working personal kit. Personal paths,
handles, and voice settings have been replaced with placeholders
(`@yourhandle`, `YOUR_BRAIN_SESSION_ID`, `your_voiceover.mp3`) - set your
own values before running the example scripts.

## Contents

| Path | What it is |
| :--- | :--- |
| `00_START_HERE_SETUP_GUIDE.md` | Step-by-step setup and daily production guide (Roman Hinglish) |
| `02_SETUP_WINDOWS.ps1` | Windows setup script: checks Python/FFmpeg, installs dependencies, installs the skills, runs a smoke test |
| `03_requirements.txt` | Python dependencies |
| `04_antigravity_skills/tholu-puppet-reel-studio/` | Main skill: script blueprint, style/QA checklist, studio CLI, puppet engine base |
| `04_antigravity_skills/puppet-bhajan-reel/` | Companion skill: style bible, prompt library, EDL schema, renderer, Devanagari font |
| `04_antigravity_skills/kathamotion-animator/` | Companion skill: skeletal/camera animation engine |
| `05_example_episodes/` | Three worked example episodes (render, rigs, BGM mix, covers, transcription scripts) |
| `06_sample_covers_and_previews/` | Sample 9:16 reel covers, 16:9 thumbnails, and a guide preview sheet |
| `LICENSE` | MIT license for this kit's code and docs |
| `FONT-LICENSE-NOTICE.md` | License note for the bundled Noto Sans Devanagari font |

## Not included

- **The illustrated master-guide PDF** (`01_Antigravity_Master_Guide.pdf`)
  is **not included** in this release.
- **The reference-frame images** (numbered frames, character sheets, and
  the Shabari example image formerly under
  `04_antigravity_skills/puppet-bhajan-reel/resources/reference_frames/`)
  are **not included**. Create that folder yourself and add your own
  style/character reference images if you want to use them as image-model
  style references.
- No voiceover audio, generated raw cover art, or rendered videos are
  included - the example scripts expect you to supply your own inputs and
  update the placeholder paths at the top of each script.

## Setup

Prerequisites: Python 3.11+, a full FFmpeg build with `libass` and
`libharfbuzz` (needed for correct Devanagari subtitles), and Google
Antigravity if you want to use the skills as Antigravity skills.

> **WARNING - the setup script overwrites existing skill folders.**
> `02_SETUP_WINDOWS.ps1` deletes any existing
> `tholu-puppet-reel-studio`, `puppet-bhajan-reel`, and
> `kathamotion-animator` folders under `~/.gemini/config/skills/`
> (`Remove-Item -Recurse -Force`) before copying the kit's versions in.
> Back up your own edits to those skills before running it.

Windows (from this folder, in PowerShell):

```powershell
powershell -ExecutionPolicy Bypass -File .\02_SETUP_WINDOWS.ps1
```

Use `-VerifyOnly` to check Python/FFmpeg and skill presence without
installing packages or copying skills.

Manual setup (any OS):

1. `pip install -r 03_requirements.txt`
2. Copy all folders inside `04_antigravity_skills/` into
   `~/.gemini/config/skills/` (back up any existing folders with the
   same names first - see the warning above).
3. Verify: `python ~/.gemini/config/skills/tholu-puppet-reel-studio/scripts/studio_cli.py --help`
4. Open a new Antigravity chat and invoke the `tholu-puppet-reel-studio`
   skill, then follow `00_START_HERE_SETUP_GUIDE.md`.

Before running an example episode script, edit its placeholder paths
(project/scratch folder, artifact folder, downloads/output folder,
voiceover file) and replace `@yourhandle` with your own handle.

## License

Code and documentation in this kit are released under the MIT License -
see `LICENSE` (Copyright 2026 Harsh Singh).

The bundled font
`04_antigravity_skills/puppet-bhajan-reel/resources/fonts/NotoSansDevanagari-Bold.ttf`
is **not** covered by the MIT license. Noto Sans Devanagari is licensed
under the SIL Open Font License 1.1 - see `FONT-LICENSE-NOTICE.md`.
Sample cover/thumbnail images in `06_sample_covers_and_previews/` are
provided as visual examples of the kit's output.
