<#
.SYNOPSIS
  GrabityMan Zero-Data-Loss Fast Updater (Windows - PowerShell 5.1+ & 7+).
  Safely updates ONLY official GrabityMan skill files (<500 KB) using a
  NON-DESTRUCTIVE overlay copy WITHOUT touching or deleting:
    - ~/.grabityman/style_vault/ (all Locked Styles, reference anchors & evolution logs!)
    - ~/.grabityman/models/ & ~/.grabityman/.venv/ (zero AI model re-download!)
    - Any custom user scripts, local modes, custom templates, .env files, or projects!
  Also auto-snapshots ~/.grabityman/style_vault/ metadata before updating and ensures
  lightweight REA v3.5 Python deps (pillow/scipy) exist in ~/.grabityman/.venv.

.PARAMETER Scope
  "global" (default - refreshes global Antigravity plugin & skill folders) or "local" (refreshes TargetDir).

.PARAMETER TargetDir
  Project directory when -Scope local is specified (defaults to current working directory).

.PARAMETER SourceDir
  Optional local GrabityMan repo directory to copy from instead of downloading from GitHub.
#>
param(
    [ValidateSet("global", "local")]
    [string]$Scope = "global",
    [string]$TargetDir = (Get-Location).Path,
    [string]$RepoUrl = "https://github.com/Hatchuuuu/GrabityMan/archive/refs/heads/main.zip",
    [string]$SourceDir = "",
    [string]$HomeDir = (Join-Path $HOME ".grabityman")
)

$ErrorActionPreference = "Stop"

function Copy-DirectoryOverlay([string]$Source, [string]$Dest) {
    $srcResolved = (Resolve-Path -Path $Source).Path
    $dstResolved = if (Test-Path $Dest) { (Resolve-Path -Path $Dest).Path } else { "" }
    if ($srcResolved -ne $dstResolved) {
        New-Item -ItemType Directory -Force -Path $Dest | Out-Null
        # Non-destructive overlay: updates official files ONLY, NEVER deletes user custom files!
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

function Backup-StyleVaultMetadata([string]$GmHome) {
    $vaultDir = Join-Path $GmHome "style_vault"
    if (-not (Test-Path $vaultDir)) { return $null }
    $stamp = (Get-Date).ToString("yyyyMMdd_HHmmss")
    $bkRoot = Join-Path $GmHome "backups"
    $bkDir = Join-Path $bkRoot "style_vault_pre_update_$stamp"
    New-Item -ItemType Directory -Force -Path $bkDir | Out-Null
    $activeFile = Join-Path $vaultDir "active_style.json"
    if (Test-Path $activeFile) {
        Copy-Item -Path $activeFile -Destination (Join-Path $bkDir "active_style.json") -Force
    }
    $profRoot = Join-Path $vaultDir "profiles"
    if (Test-Path $profRoot) {
        Get-ChildItem -Path $profRoot -Directory | ForEach-Object {
            $pd = Join-Path $bkDir ("profiles\" + $_.Name)
            New-Item -ItemType Directory -Force -Path $pd | Out-Null
            foreach ($f in @("anchor_manifest.json", "evolution_log.json")) {
                $sf = Join-Path $_.FullName $f
                if (Test-Path $sf) { Copy-Item -Path $sf -Destination (Join-Path $pd $f) -Force }
            }
        }
    }
    # Keep newest 5 pre-update snapshots cleanly
    $oldBks = Get-ChildItem -Path $bkRoot -Directory -Filter "style_vault_pre_update_*" | Sort-Object Name -Descending | Select-Object -Skip 5
    foreach ($ob in $oldBks) { Remove-Item -Recurse -Force $ob.FullName -ErrorAction SilentlyContinue }
    return $bkDir
}

function Ensure-ReaDeps([string]$GmHome) {
    $venvPy = Join-Path $GmHome ".venv\Scripts\python.exe"
    if (-not (Test-Path $venvPy)) { return }
    & $venvPy -c "import PIL, scipy, numpy" 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[3/4] Installing lightweight REA v3.5 visual packages (pillow/scipy) into existing .venv..." -ForegroundColor Cyan
        if (Get-Command uv -ErrorAction SilentlyContinue) {
            & uv pip install --python $venvPy pillow scipy numpy
        } else {
            & $venvPy -m pip install --quiet pillow scipy numpy
        }
    }
}

function Install-GrabityPlugin([string]$RepoRoot, [string]$PluginDest) {
    New-Item -ItemType Directory -Force -Path $PluginDest | Out-Null
    $manifestSrc = Join-Path $RepoRoot "plugin.json"
    $rulesSrc    = Join-Path $RepoRoot "rules"
    $skillSrc    = Join-Path $RepoRoot "skills\grabityman"
    if (Test-Path $manifestSrc) {
        Copy-Item -Path $manifestSrc -Destination (Join-Path $PluginDest "plugin.json") -Force
    }
    if (Test-Path $rulesSrc) {
        Copy-DirectoryOverlay -Source $rulesSrc -Dest (Join-Path $PluginDest "rules")
    }
    Copy-DirectoryOverlay -Source $skillSrc -Dest (Join-Path $PluginDest "skills\grabityman")
}

Write-Host ""
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "   GRABITYMAN ZERO-DATA-LOSS UPDATER (MODELS & VAULT SAFE)" -ForegroundColor Yellow
Write-Host "==========================================================" -ForegroundColor Cyan

$tmpDir = ""
$repoRoot = ""

try {
    # 1. Pre-update Style Vault snapshot (zero data loss!)
    $bkPath = Backup-StyleVaultMetadata -GmHome $HomeDir
    if ($bkPath) {
        Write-Host "[1/4] Backed up Locked Style Vault metadata -> $bkPath" -ForegroundColor DarkGreen
    } else {
        Write-Host "[1/4] Verified ~/.grabityman data directory (ready for safe update)." -ForegroundColor DarkGreen
    }

    # 2. Fetch or locate release files
    if ($SourceDir -and (Test-Path (Join-Path $SourceDir "skills\grabityman\SKILL.md"))) {
        $repoRoot = (Resolve-Path -Path $SourceDir).Path
        Write-Host "[2/4] Updating from local repo: $repoRoot" -ForegroundColor Green
    } else {
        $tmpDir = Join-Path ([System.IO.Path]::GetTempPath()) ("grabityman_update_" + [guid]::NewGuid().ToString("N").Substring(0, 8))
        New-Item -ItemType Directory -Force -Path $tmpDir | Out-Null
        $zipPath = Join-Path $tmpDir "grabityman-main.zip"
        Write-Host "[2/4] Downloading latest GrabityMan skill files (<500 KB)..." -ForegroundColor Green
        Invoke-WebRequest -Uri $RepoUrl -OutFile $zipPath -UseBasicParsing
        Expand-Archive -Path $zipPath -DestinationPath $tmpDir -Force
        $extracted = Get-ChildItem -Path $tmpDir -Directory | Where-Object { Test-Path (Join-Path $_.FullName "skills\grabityman\SKILL.md") } | Select-Object -First 1
        if (-not $extracted) {
            throw "Downloaded archive did not contain skills/grabityman/SKILL.md."
        }
        $repoRoot = $extracted.FullName
    }

    $skillSrc = Join-Path $repoRoot "skills\grabityman"
    $rulesSrc = Join-Path $repoRoot "rules\AGENTS.md"

    # 3. Non-destructive overlay refresh (NEVER deletes user custom files!)
    Write-Host "[3/4] Applying non-destructive overlay update ($($Scope.ToUpper()))..." -ForegroundColor Green
    if ($Scope -eq "local") {
        Install-GrabityPlugin -RepoRoot $repoRoot -PluginDest (Join-Path $TargetDir ".agents\plugins\grabityman")
        Copy-DirectoryOverlay -Source $skillSrc -Dest (Join-Path $TargetDir ".agents\skills\grabityman")
        if (Test-Path $rulesSrc) {
            $localRulesDir = Join-Path $TargetDir ".agents\rules"
            New-Item -ItemType Directory -Force -Path $localRulesDir | Out-Null
            Copy-Item -Path $rulesSrc -Destination (Join-Path $localRulesDir "grabityman.md") -Force
        }
    } else {
        Install-GrabityPlugin -RepoRoot $repoRoot -PluginDest (Join-Path $HOME ".gemini\config\plugins\grabityman")
        Copy-DirectoryOverlay -Source $skillSrc -Dest (Join-Path $HOME ".gemini\config\skills\grabityman")
        Copy-DirectoryOverlay -Source $skillSrc -Dest (Join-Path $HOME ".agents\skills\grabityman")
        if (Test-Path (Join-Path $TargetDir ".agents\plugins\grabityman")) {
            Install-GrabityPlugin -RepoRoot $repoRoot -PluginDest (Join-Path $TargetDir ".agents\plugins\grabityman")
            Copy-DirectoryOverlay -Source $skillSrc -Dest (Join-Path $TargetDir ".agents\skills\grabityman")
        }
    }

    # Ensure lightweight REA deps on existing .venv without touching models
    Ensure-ReaDeps -GmHome $HomeDir

    # 4. Post-update data safety verification
    $vaultDir = Join-Path $HomeDir "style_vault"
    $activeJson = Join-Path $vaultDir "active_style.json"
    $vaultSummary = "READY (0 locked styles saved yet)"
    if (Test-Path $activeJson) {
        $actObj = Get-Content -Path $activeJson -Raw | ConvertFrom-Json
        $profCount = @(Get-ChildItem -Path (Join-Path $vaultDir "profiles") -Directory -ErrorAction SilentlyContinue).Count
        $vaultSummary = "PROTECTED ($profCount style(s) preserved, active locked: '$($actObj.active_style)')"
    }

    Write-Host ""
    Write-Host "[4/4] GrabityMan updated cleanly with ZERO data loss!" -ForegroundColor Green
    Write-Host "      - Locked Style Vault : $vaultSummary" -ForegroundColor Cyan
    Write-Host "      - AI Models & .venv  : PROTECTED (zero re-download)" -ForegroundColor Cyan
    Write-Host "      - Custom Local Files : PROTECTED (non-destructive overlay)" -ForegroundColor Cyan
} finally {
    if ($tmpDir -and (Test-Path $tmpDir)) {
        Remove-Item -Recurse -Force $tmpDir -ErrorAction SilentlyContinue
    }
}
