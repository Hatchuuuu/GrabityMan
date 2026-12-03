<#
.SYNOPSIS
  GrabityMan One-Command Studio Setup (Windows — PowerShell 5.1+ & 7+).
  Installs official open-source runtime components locally in ~/.grabityman
  and registers GrabityMan as an auto-activating Antigravity Plugin + Skill
  (globally across all projects OR locally inside a chosen folder).

.PARAMETER Tier
  "lite" (~1.5 GB, CPU-friendly for any laptop) or "full" (~10 GB, NVIDIA GPU 6GB+ VRAM).

.PARAMETER Scope
  "global" (default — auto-activates everywhere in Antigravity) or "local" (auto-activates inside TargetDir).

.PARAMETER TargetDir
  Workspace directory when -Scope local is chosen (defaults to current directory).
#>
param(
    [ValidateSet("lite", "full")]
    [string]$Tier = "lite",
    [ValidateSet("global", "local")]
    [string]$Scope = "global",
    [string]$TargetDir = (Get-Location).Path,
    [string]$HomeDir = (Join-Path $HOME ".grabityman"),
    [switch]$SkipGlobalSkillInstall
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$SkillRoot = Split-Path -Parent $ScriptDir
$RepoRoot  = Split-Path -Parent (Split-Path -Parent $SkillRoot)

function Copy-DirectoryOverlay([string]$Source, [string]$Dest) {
    $srcResolved = (Resolve-Path -Path $Source).Path
    $dstResolved = if (Test-Path $Dest) { (Resolve-Path -Path $Dest).Path } else { "" }
    if ($srcResolved -ne $dstResolved) {
        New-Item -ItemType Directory -Force -Path $Dest | Out-Null
        # Non-destructive overlay copy: updates official files WITHOUT deleting any user custom local files!
        Get-ChildItem -Path $srcResolved -Recurse -Force | ForEach-Object {
            $rel = $_.FullName.Substring($srcResolved.Length).TrimStart('\', '/')
            $target = Join-Path $Dest $rel
            if ($_.PSIsContainer) {
                New-Item -ItemType Directory -Force -Path $target | Out-Null
            } else {
                New-Item -ItemType Directory -Force -Path (Split-Path -Parent $target) | Out-Null
                Copy-Item -Path $_.FullName -Destination $target -Force
            }
        }
    }
}

function Install-GrabityPlugin([string]$PluginDest) {
    New-Item -ItemType Directory -Force -Path $PluginDest | Out-Null
    $manifestSrc = Join-Path $RepoRoot "plugin.json"
    $rulesSrc    = Join-Path $RepoRoot "rules"
    if (Test-Path $manifestSrc) {
        Copy-Item -Path $manifestSrc -Destination (Join-Path $PluginDest "plugin.json") -Force
    } else {
        '{"name":"grabityman"}' | Set-Content -Path (Join-Path $PluginDest "plugin.json") -Encoding UTF8
    }
    if (Test-Path $rulesSrc) {
        Copy-DirectoryOverlay -Source $rulesSrc -Dest (Join-Path $PluginDest "rules")
    }
    Copy-DirectoryOverlay -Source $SkillRoot -Dest (Join-Path $PluginDest "skills\grabityman")
}

Write-Host ""
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "   GRABITYMAN ANIMATION STUDIO — LOCAL SETUP ($($Tier.ToUpper()))" -ForegroundColor Yellow
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "Runtime folder : $HomeDir"
Write-Host "Install scope  : $($Scope.ToUpper()) (automatic zero-mention activation)"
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

Write-Host "[4/5] Installing voice, audio & REA v3.5 visual studio packages ($Tier tier)..." -ForegroundColor Green
Install-PyPkgs @("soundfile", "scipy", "numpy", "pillow", "kokoro-onnx")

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

# 5. Register GrabityMan as an Auto-Activating Plugin + Skill (Global OR Local Directory)
if (-not $SkipGlobalSkillInstall) {
    if ($Scope -eq "local") {
        Write-Host "[5/5] Installing GrabityMan locally with auto-activation into $TargetDir ..." -ForegroundColor Green
        Install-GrabityPlugin -PluginDest (Join-Path $TargetDir ".agents\plugins\grabityman")
        Copy-DirectoryOverlay -Source $SkillRoot -Dest (Join-Path $TargetDir ".agents\skills\grabityman")
        $agentsRuleSrc = Join-Path $RepoRoot "rules\AGENTS.md"
        if (Test-Path $agentsRuleSrc) {
            $localRulesDir = Join-Path $TargetDir ".agents\rules"
            New-Item -ItemType Directory -Force -Path $localRulesDir | Out-Null
            Copy-Item -Path $agentsRuleSrc -Destination (Join-Path $localRulesDir "grabityman.md") -Force
        }
    } else {
        Write-Host "[5/5] Installing GrabityMan globally with automatic zero-mention activation..." -ForegroundColor Green
        Install-GrabityPlugin -PluginDest (Join-Path $HOME ".gemini\config\plugins\grabityman")
        Copy-DirectoryOverlay -Source $SkillRoot -Dest (Join-Path $HOME ".gemini\config\skills\grabityman")
        Copy-DirectoryOverlay -Source $SkillRoot -Dest (Join-Path $HOME ".agents\skills\grabityman")
    }
}

# Save config & verify
$cfg = @{
    tier = $Tier
    scope = $Scope
    home = $HomeDir
    installed_at = (Get-Date).ToString("o")
} | ConvertTo-Json -Depth 3
Set-Content -Path (Join-Path $HomeDir "config.json") -Value $cfg -Encoding UTF8

Write-Host ""
Write-Host "Running environment health verification..." -ForegroundColor Cyan
& $venvPy (Join-Path $SkillRoot "scripts\verify_env.py") --home $HomeDir
Write-Host ""
Write-Host "GrabityMan setup complete! Just ask for any video story naturally — GrabityMan activates automatically." -ForegroundColor Green
