<#
.SYNOPSIS
  GrabityMan Fast 3-Second Updater (Windows — PowerShell 5.1+ & 7+).
  Updates ONLY the lightweight GrabityMan skill, rules, mode playbooks, scripts,
  and starter templates (<500 KB) from GitHub WITHOUT touching or re-downloading
  existing ~/.grabityman models, Python .venv, or rendering runtimes!

.PARAMETER Scope
  "global" (default — refreshes global Antigravity plugin & skill folders) or "local" (refreshes TargetDir).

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
    [string]$SourceDir = ""
)

$ErrorActionPreference = "Stop"

function Copy-DirectorySafe([string]$Source, [string]$Dest) {
    $srcResolved = (Resolve-Path -Path $Source).Path
    $dstResolved = if (Test-Path $Dest) { (Resolve-Path -Path $Dest).Path } else { "" }
    if ($srcResolved -ne $dstResolved) {
        New-Item -ItemType Directory -Force -Path (Split-Path -Parent $Dest) | Out-Null
        if (Test-Path $Dest) { Remove-Item -Recurse -Force $Dest }
        Copy-Item -Path $Source -Destination $Dest -Recurse -Force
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
        Copy-DirectorySafe -Source $rulesSrc -Dest (Join-Path $PluginDest "rules")
    }
    Copy-DirectorySafe -Source $skillSrc -Dest (Join-Path $PluginDest "skills\grabityman")
}

Write-Host ""
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "   GRABITYMAN FAST UPDATER (ZERO MODEL RE-DOWNLOAD)" -ForegroundColor Yellow
Write-Host "==========================================================" -ForegroundColor Cyan

$tmpDir = ""
$repoRoot = ""

try {
    if ($SourceDir -and (Test-Path (Join-Path $SourceDir "skills\grabityman\SKILL.md"))) {
        $repoRoot = (Resolve-Path -Path $SourceDir).Path
        Write-Host "[1/2] Updating from local repo: $repoRoot" -ForegroundColor Green
    } else {
        $tmpDir = Join-Path ([System.IO.Path]::GetTempPath()) ("grabityman_update_" + [guid]::NewGuid().ToString("N").Substring(0, 8))
        New-Item -ItemType Directory -Force -Path $tmpDir | Out-Null
        $zipPath = Join-Path $tmpDir "grabityman-main.zip"
        Write-Host "[1/2] Downloading latest GrabityMan skill files (<500 KB)..." -ForegroundColor Green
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

    Write-Host "[2/2] Refreshing installed GrabityMan skill & auto-routing rules ($($Scope.ToUpper()))..." -ForegroundColor Green
    if ($Scope -eq "local") {
        Install-GrabityPlugin -RepoRoot $repoRoot -PluginDest (Join-Path $TargetDir ".agents\plugins\grabityman")
        Copy-DirectorySafe -Source $skillSrc -Dest (Join-Path $TargetDir ".agents\skills\grabityman")
        if (Test-Path $rulesSrc) {
            $localRulesDir = Join-Path $TargetDir ".agents\rules"
            New-Item -ItemType Directory -Force -Path $localRulesDir | Out-Null
            Copy-Item -Path $rulesSrc -Destination (Join-Path $localRulesDir "grabityman.md") -Force
        }
    } else {
        Install-GrabityPlugin -RepoRoot $repoRoot -PluginDest (Join-Path $HOME ".gemini\config\plugins\grabityman")
        Copy-DirectorySafe -Source $skillSrc -Dest (Join-Path $HOME ".gemini\config\skills\grabityman")
        Copy-DirectorySafe -Source $skillSrc -Dest (Join-Path $HOME ".agents\skills\grabityman")
        # Also refresh local project install if present in current working directory
        if (Test-Path (Join-Path $TargetDir ".agents\plugins\grabityman")) {
            Install-GrabityPlugin -RepoRoot $repoRoot -PluginDest (Join-Path $TargetDir ".agents\plugins\grabityman")
            Copy-DirectorySafe -Source $skillSrc -Dest (Join-Path $TargetDir ".agents\skills\grabityman")
        }
    }

    Write-Host ""
    Write-Host "GrabityMan updated cleanly! Your existing ~/.grabityman models & runtimes were untouched." -ForegroundColor Green
} finally {
    if ($tmpDir -and (Test-Path $tmpDir)) {
        Remove-Item -Recurse -Force $tmpDir -ErrorAction SilentlyContinue
    }
}
