<#
.SYNOPSIS
  GrabityMan One-Command Studio Setup (Windows).
  Installs official open-source runtime components locally in ~/.grabityman
  and registers the GrabityMan skill globally for Antigravity.

.PARAMETER Tier
  "lite" (~1.5 GB, CPU-friendly for any laptop) or "full" (~10 GB, NVIDIA GPU 6GB+ VRAM).
#>
param(
    [ValidateSet("lite", "full")]
    [string]$Tier = "lite",
    [string]$HomeDir = (Join-Path $HOME ".grabityman"),
    [switch]$SkipGlobalSkillInstall
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$SkillRoot = Split-Path -Parent $ScriptDir
$RepoRoot  = Split-Path -Parent (Split-Path -Parent $SkillRoot)

Write-Host ""
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "   GRABITYMAN ANIMATION STUDIO — LOCAL SETUP ($($Tier.ToUpper()))" -ForegroundColor Yellow
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "Runtime folder : $HomeDir"
Write-Host "Safety notice  : 100% official open-source software, runs offline."
Write-Host ""

# 1. Verify system prerequisites (Node, Python, FFmpeg)
foreach ($cmd in @("node", "npm", "python", "ffmpeg")) {
    if (-not (Get-Command $cmd -ErrorAction SilentlyContinue)) {
        Write-Warning "Missing prerequisite: '$cmd'."
        if ($cmd -eq "ffmpeg") { Write-Host "  Install with: winget install Gyan.FFmpeg" -ForegroundColor Yellow }
        if ($cmd -eq "node")   { Write-Host "  Install with: winget install OpenJS.NodeJS.LTS" -ForegroundColor Yellow }
        if ($cmd -eq "python") { Write-Host "  Install with: winget install Python.Python.3.11" -ForegroundColor Yellow }
        throw "Please install '$cmd' and re-run setup.ps1."
    }
}

New-Item -ItemType Directory -Force -Path $HomeDir | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $HomeDir "models") | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $HomeDir "tools") | Out-Null

# 2. Install Node animation & rendering runtime
Write-Host "[1/5] Installing Node animation & composition packages..." -ForegroundColor Green
$pkgSrc = Join-Path $SkillRoot "templates\package.json"
Copy-Item -Path $pkgSrc -Destination (Join-Path $HomeDir "package.json") -Force
Push-Location $HomeDir
try {
    npm install --no-audit --no-fund
} finally {
    Pop-Location
}

# 3. Install Rhubarb Lip Sync v1.13.0
$rhubarbDir = Join-Path $HomeDir "tools\rhubarb"
$rhubarbExe = Get-ChildItem -Path $rhubarbDir -Recurse -Filter "rhubarb.exe" -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $rhubarbExe) {
    Write-Host "[2/5] Installing lip-sync analyzer (v1.13.0)..." -ForegroundColor Green
    New-Item -ItemType Directory -Force -Path $rhubarbDir | Out-Null
    $zipPath = Join-Path $rhubarbDir "rhubarb.zip"
    $rhubarbUrl = "https://github.com/DanielSWolf/rhubarb-lip-sync/releases/download/v1.13.0/Rhubarb-Lip-Sync-1.13.0-Windows.zip"
    Invoke-WebRequest -Uri $rhubarbUrl -OutFile $zipPath
    Expand-Archive -Path $zipPath -DestinationPath $rhubarbDir -Force
    Remove-Item $zipPath -Force
} else {
    Write-Host "[2/5] Lip-sync analyzer already present." -ForegroundColor DarkGreen
}

# 4. Create Python virtual environment & install tier packages
$venvDir = Join-Path $HomeDir ".venv"
$venvPy  = Join-Path $venvDir "Scripts\python.exe"
if (-not (Test-Path $venvPy)) {
    Write-Host "[3/5] Creating isolated Python studio environment..." -ForegroundColor Green
    if (Get-Command uv -ErrorAction SilentlyContinue) {
        uv venv $venvDir --python 3.11
    } else {
        python -m venv $venvDir
    }
}

$useUv = [bool](Get-Command uv -ErrorAction SilentlyContinue)
function Install-PyPkgs([string[]]$Pkgs) {
    if ($useUv) {
        & uv pip install --python $venvPy @Pkgs
    } else {
        & $venvPy -m pip install --upgrade @Pkgs
    }
}

Write-Host "[4/5] Installing voice & audio studio packages ($Tier tier)..." -ForegroundColor Green
Install-PyPkgs @("soundfile", "scipy", "numpy", "kokoro-onnx")

# Download lightweight Kokoro ONNX weights (used in Lite mode AND as CPU fallback in Full mode)
$kokoroDir = Join-Path $HomeDir "models\kokoro"
New-Item -ItemType Directory -Force -Path $kokoroDir | Out-Null
$kokoroModel = Join-Path $kokoroDir "kokoro-v1.0.onnx"
$kokoroVoices = Join-Path $kokoroDir "voices-v1.0.bin"
if (-not (Test-Path $kokoroModel)) {
    Invoke-WebRequest -Uri "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx" -OutFile $kokoroModel
}
if (-not (Test-Path $kokoroVoices)) {
    Invoke-WebRequest -Uri "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin" -OutFile $kokoroVoices
}

if ($Tier -eq "full") {
    Write-Host "      Installing Full Studio GPU voice & alignment runtime..." -ForegroundColor Cyan
    if ($useUv) {
        & uv pip install --python $venvPy torch torchaudio --index-url https://download.pytorch.org/whl/cu124
    } else {
        & $venvPy -m pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu124
    }
    Install-PyPkgs @("qwen-tts", "whisperx", "huggingface-hub", "accelerate")

    $qwenDir = Join-Path $HomeDir "models\qwen3-tts-1.7b-customvoice"
    New-Item -ItemType Directory -Force -Path $qwenDir | Out-Null
    & $venvPy -c "from huggingface_hub import snapshot_download; snapshot_download(repo_id='Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice', local_dir=r'$qwenDir')"
}

# 5. Register GrabityMan skill globally for Antigravity
if (-not $SkipGlobalSkillInstall) {
    Write-Host "[5/5] Registering GrabityMan skill globally for Antigravity..." -ForegroundColor Green
    $targets = @(
        (Join-Path $HOME ".gemini\config\skills\grabityman"),
        (Join-Path $HOME ".agents\skills\grabityman")
    )
    foreach ($dst in $targets) {
        $srcResolved = (Resolve-Path -Path $SkillRoot).Path
        $dstResolved = if (Test-Path $dst) { (Resolve-Path -Path $dst).Path } else { "" }
        if ($srcResolved -ne $dstResolved) {
            New-Item -ItemType Directory -Force -Path (Split-Path -Parent $dst) | Out-Null
            if (Test-Path $dst) { Remove-Item -Recurse -Force $dst }
            Copy-Item -Path $SkillRoot -Destination $dst -Recurse -Force
        }
    }
}

# Save config & verify
$cfg = @{
    tier = $Tier
    home = $HomeDir
    installed_at = (Get-Date).ToString("o")
} | ConvertTo-Json -Depth 3
Set-Content -Path (Join-Path $HomeDir "config.json") -Value $cfg -Encoding UTF8

Write-Host ""
Write-Host "Running environment health verification..." -ForegroundColor Cyan
& $venvPy (Join-Path $SkillRoot "scripts\verify_env.py") --home $HomeDir
Write-Host ""
Write-Host "GrabityMan setup complete! You're ready to create 2D, 2.5D, 3D & Stickman videos." -ForegroundColor Green
