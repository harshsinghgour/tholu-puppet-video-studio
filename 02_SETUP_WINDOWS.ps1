param(
    [switch]$VerifyOnly
)

$ErrorActionPreference = "Stop"
$KitRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$SkillsSrc = Join-Path $KitRoot "04_antigravity_skills"
$SkillsDst = Join-Path $HOME ".gemini\config\skills"
$ReqFile = Join-Path $KitRoot "03_requirements.txt"

Write-Host ""
Write-Host "=================================================================" -ForegroundColor Cyan
Write-Host "  THOLU PUPPET VIDEO STUDIO KIT - ANTIGRAVITY SETUP INSTALLER" -ForegroundColor Yellow
Write-Host "=================================================================" -ForegroundColor Cyan

# 1. Check Python
Write-Host "`n[1/5] Checking Python 3..." -ForegroundColor Green
$pyVer = & python --version 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Python not found in PATH. Install Python 3.11+ from https://www.python.org/downloads/" -ForegroundColor Red
    exit 1
}
Write-Host "  Found: $pyVer"

# 2. Check FFmpeg + libass + libharfbuzz
Write-Host "`n[2/5] Checking FFmpeg (libass & libharfbuzz support)..." -ForegroundColor Green
$ffConf = & ffmpeg -hide_banner -buildconf 2>&1 | Out-String
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: ffmpeg not found. Run: winget install Gyan.FFmpeg" -ForegroundColor Red
    exit 1
}
$hasAss = $ffConf -match "enable-libass"
$hasHb  = $ffConf -match "enable-libharfbuzz"
Write-Host "  FFmpeg OK | libass=$hasAss | libharfbuzz=$hasHb"
if (-not ($hasAss -and $hasHb)) {
    Write-Host "WARNING: Full FFmpeg build with libass + harfbuzz is required for Devanagari subtitles! Run: winget install Gyan.FFmpeg" -ForegroundColor Yellow
}

# 3. Install Python dependencies (skipped when -VerifyOnly is passed)
if (-not $VerifyOnly) {
    Write-Host "`n[3/5] Installing Python dependencies from 03_requirements.txt..." -ForegroundColor Green
    & python -m pip install --upgrade -r $ReqFile
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: pip install failed." -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host "`n[3/5] VerifyOnly mode: skipping pip install..." -ForegroundColor DarkGray
}

# 4. Install Antigravity Global Skills into %USERPROFILE%\.gemini\config\skills\
Write-Host "`n[4/5] Installing Antigravity skills -> $SkillsDst ..." -ForegroundColor Green
if (-not $VerifyOnly) {
    New-Item -ItemType Directory -Force -Path $SkillsDst | Out-Null
    foreach ($skill in @("tholu-puppet-reel-studio", "puppet-bhajan-reel", "kathamotion-animator")) {
        $src = Join-Path $SkillsSrc $skill
        $dst = Join-Path $SkillsDst $skill
        if (Test-Path $src) {
            if (Test-Path $dst) {
                Remove-Item -Recurse -Force $dst
            }
            Copy-Item -Recurse -Force $src $dst
            Write-Host "  Installed skill: $skill"
        }
    }
} else {
    foreach ($skill in @("tholu-puppet-reel-studio", "puppet-bhajan-reel", "kathamotion-animator")) {
        $dst = Join-Path $SkillsDst $skill
        $ok = Test-Path (Join-Path $dst "SKILL.md")
        Write-Host "  Skill present [$ok]: $skill"
    }
}

# 5. Live Smoke-Test of Python stack + Studio CLI + Puppet Engine Base
Write-Host "`n[5/5] Running Live Studio Verification Checks..." -ForegroundColor Green
$testCode = @"
import sys
from pathlib import Path
for m in ['skia', 'cv2', 'PIL', 'numpy', 'scipy', 'soundfile', 'faster_whisper']:
    __import__(m)
sys.path.insert(0, str(Path.home() / '.gemini' / 'config' / 'skills' / 'tholu-puppet-reel-studio' / 'scripts'))
import puppet_engine_base as b
assert hasattr(b, 'BasePuppetDirector')
assert (Path.home() / '.gemini' / 'config' / 'skills' / 'puppet-bhajan-reel' / 'resources' / 'fonts' / 'NotoSansDevanagari-Bold.ttf').exists()
print('  ALL PYTHON MODULES + ENGINE + DEVANAGARI FONT: OK!')
"@
& python -c $testCode
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Verification check failed." -ForegroundColor Red
    exit 1
}

$cliPath = Join-Path $SkillsDst "tholu-puppet-reel-studio\scripts\studio_cli.py"
& python $cliPath --help | Select-Object -First 4

Write-Host "`n=================================================================" -ForegroundColor Cyan
Write-Host "  SETUP COMPLETE! Open a new Antigravity chat and invoke:" -ForegroundColor Green
Write-Host "  'Use tholu-puppet-reel-studio skill...'" -ForegroundColor Yellow
Write-Host "=================================================================" -ForegroundColor Cyan
