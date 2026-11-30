#!/usr/bin/env bash
# GrabityMan Fast 3-Second Updater (macOS & Linux)
# Updates ONLY the lightweight GrabityMan skill, rules, mode playbooks, scripts,
# and starter templates (<500 KB) WITHOUT touching existing ~/.grabityman models or .venv!
set -euo pipefail

SCOPE="global"
TARGET_DIR="$(pwd)"
REPO_URL="https://github.com/Hatchuuuu/GrabityMan/archive/refs/heads/main.tar.gz"
SOURCE_DIR=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --scope) SCOPE="$2"; shift 2 ;;
    --target-dir) TARGET_DIR="$2"; shift 2 ;;
    --source) SOURCE_DIR="$2"; shift 2 ;;
    *) shift ;;
  esac
done

install_plugin() {
  local repo_root="$1"
  local dest="$2"
  mkdir -p "$dest/skills"
  [[ -f "$repo_root/plugin.json" ]] && cp "$repo_root/plugin.json" "$dest/plugin.json"
  if [[ -d "$repo_root/rules" ]]; then
    rm -rf "$dest/rules"
    cp -R "$repo_root/rules" "$dest/rules"
  fi
  rm -rf "$dest/skills/grabityman"
  cp -R "$repo_root/skills/grabityman" "$dest/skills/grabityman"
}

echo ""
echo "=========================================================="
echo "   GRABITYMAN FAST UPDATER (ZERO MODEL RE-DOWNLOAD)"
echo "=========================================================="

TMP_DIR=""
cleanup() { [[ -n "$TMP_DIR" && -d "$TMP_DIR" ]] && rm -rf "$TMP_DIR"; }
trap cleanup EXIT

if [[ -n "$SOURCE_DIR" && -f "$SOURCE_DIR/skills/grabityman/SKILL.md" ]]; then
  REPO_ROOT="$SOURCE_DIR"
  echo "[1/2] Updating from local repo: $REPO_ROOT"
else
  TMP_DIR="$(mktemp -d)"
  echo "[1/2] Downloading latest GrabityMan skill files (<500 KB)..."
  curl -fsSL "$REPO_URL" -o "$TMP_DIR/grabityman.tar.gz"
  tar -xzf "$TMP_DIR/grabityman.tar.gz" -C "$TMP_DIR"
  REPO_ROOT="$(find "$TMP_DIR" -maxdepth 2 -name "SKILL.md" -path "*/skills/grabityman/SKILL.md" -exec dirname {} \; | head -n 1 | xargs dirname | xargs dirname)"
  if [[ -z "$REPO_ROOT" || ! -f "$REPO_ROOT/skills/grabityman/SKILL.md" ]]; then
    echo "Error: Downloaded archive did not contain skills/grabityman/SKILL.md" >&2
    exit 1
  fi
fi

echo "[2/2] Refreshing installed GrabityMan skill & auto-routing rules (${SCOPE^^})..."
if [[ "$SCOPE" == "local" ]]; then
  install_plugin "$REPO_ROOT" "$TARGET_DIR/.agents/plugins/grabityman"
  mkdir -p "$TARGET_DIR/.agents/skills" "$TARGET_DIR/.agents/rules"
  rm -rf "$TARGET_DIR/.agents/skills/grabityman"
  cp -R "$REPO_ROOT/skills/grabityman" "$TARGET_DIR/.agents/skills/grabityman"
  [[ -f "$REPO_ROOT/rules/AGENTS.md" ]] && cp "$REPO_ROOT/rules/AGENTS.md" "$TARGET_DIR/.agents/rules/grabityman.md"
else
  install_plugin "$REPO_ROOT" "$HOME/.gemini/config/plugins/grabityman"
  mkdir -p "$HOME/.gemini/config/skills" "$HOME/.agents/skills"
  rm -rf "$HOME/.gemini/config/skills/grabityman" "$HOME/.agents/skills/grabityman"
  cp -R "$REPO_ROOT/skills/grabityman" "$HOME/.gemini/config/skills/grabityman"
  cp -R "$REPO_ROOT/skills/grabityman" "$HOME/.agents/skills/grabityman"
  if [[ -d "$TARGET_DIR/.agents/plugins/grabityman" ]]; then
    install_plugin "$REPO_ROOT" "$TARGET_DIR/.agents/plugins/grabityman"
    rm -rf "$TARGET_DIR/.agents/skills/grabityman"
    cp -R "$REPO_ROOT/skills/grabityman" "$TARGET_DIR/.agents/skills/grabityman"
  fi
fi

echo ""
echo "GrabityMan updated cleanly! Your existing ~/.grabityman models & runtimes were untouched."
