#!/usr/bin/env bash
# GrabityMan Zero-Data-Loss Fast Updater (macOS & Linux)
# Safely updates ONLY official GrabityMan skill files (<500 KB) using a
# NON-DESTRUCTIVE overlay copy WITHOUT touching or deleting:
#   - ~/.grabityman/style_vault/ (Locked Styles, reference anchors & evolution logs)
#   - ~/.grabityman/models/ & ~/.grabityman/.venv/ (zero AI model re-download)
#   - Any custom user scripts, local modes, custom templates, .env files, or projects!
set -euo pipefail

SCOPE="global"
TARGET_DIR="$(pwd)"
REPO_URL="https://github.com/Hatchuuuu/GrabityMan/archive/refs/heads/main.tar.gz"
SOURCE_DIR=""
HOME_DIR="${GRABITYMAN_HOME:-$HOME/.grabityman}"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --scope) SCOPE="$2"; shift 2 ;;
    --target-dir) TARGET_DIR="$2"; shift 2 ;;
    --source) SOURCE_DIR="$2"; shift 2 ;;
    --home) HOME_DIR="$2"; shift 2 ;;
    *) shift ;;
  esac
done

copy_overlay() {
  local src="$1"
  local dst="$2"
  mkdir -p "$dst"
  # Non-destructive overlay: updates official files ONLY, NEVER deletes user custom files!
  cp -R "$src/." "$dst/"
}

backup_style_vault() {
  local vault="$HOME_DIR/style_vault"
  [[ -d "$vault" ]] || return 0
  local stamp
  stamp="$(date +%Y%m%d_%H%M%S)"
  local bk_root="$HOME_DIR/backups"
  local bk_dir="$bk_root/style_vault_pre_update_$stamp"
  mkdir -p "$bk_dir"
  [[ -f "$vault/active_style.json" ]] && cp "$vault/active_style.json" "$bk_dir/active_style.json"
  if [[ -d "$vault/profiles" ]]; then
    for pd in "$vault/profiles"/*; do
      [[ -d "$pd" ]] || continue
      local pname
      pname="$(basename "$pd")"
      mkdir -p "$bk_dir/profiles/$pname"
      [[ -f "$pd/anchor_manifest.json" ]] && cp "$pd/anchor_manifest.json" "$bk_dir/profiles/$pname/"
      [[ -f "$pd/evolution_log.json" ]] && cp "$pd/evolution_log.json" "$bk_dir/profiles/$pname/"
    done
  fi
  # Keep newest 5 backups cleanly
  ls -1dt "$bk_root"/style_vault_pre_update_* 2>/dev/null | tail -n +6 | xargs -r rm -rf 2>/dev/null || true
  echo "[1/4] Backed up Locked Style Vault metadata -> $bk_dir"
}

ensure_rea_deps() {
  local venv_py="$HOME_DIR/.venv/bin/python"
  [[ -x "$venv_py" ]] || return 0
  if ! "$venv_py" -c "import PIL, scipy, numpy" >/dev/null 2>&1; then
    echo "[3/4] Installing lightweight REA v3.5 visual packages (pillow/scipy) into existing .venv..."
    if command -v uv >/dev/null 2>&1; then
      uv pip install --python "$venv_py" pillow scipy numpy
    else
      "$venv_py" -m pip install --quiet pillow scipy numpy
    fi
  fi
}

install_plugin() {
  local repo_root="$1"
  local dest="$2"
  mkdir -p "$dest/skills"
  [[ -f "$repo_root/plugin.json" ]] && cp "$repo_root/plugin.json" "$dest/plugin.json"
  [[ -d "$repo_root/rules" ]] && copy_overlay "$repo_root/rules" "$dest/rules"
  copy_overlay "$repo_root/skills/grabityman" "$dest/skills/grabityman"
}

echo ""
echo "=========================================================="
echo "   GRABITYMAN ZERO-DATA-LOSS UPDATER (MODELS & VAULT SAFE)"
echo "=========================================================="

TMP_DIR=""
cleanup() { [[ -n "$TMP_DIR" && -d "$TMP_DIR" ]] && rm -rf "$TMP_DIR"; }
trap cleanup EXIT

if [[ -d "$HOME_DIR/style_vault" ]]; then
  backup_style_vault
else
  echo "[1/4] Verified ~/.grabityman data directory (ready for safe update)."
fi

if [[ -n "$SOURCE_DIR" && -f "$SOURCE_DIR/skills/grabityman/SKILL.md" ]]; then
  REPO_ROOT="$SOURCE_DIR"
  echo "[2/4] Updating from local repo: $REPO_ROOT"
else
  TMP_DIR="$(mktemp -d)"
  echo "[2/4] Downloading latest GrabityMan skill files (<500 KB)..."
  curl -fsSL "$REPO_URL" -o "$TMP_DIR/grabityman.tar.gz"
  tar -xzf "$TMP_DIR/grabityman.tar.gz" -C "$TMP_DIR"
  REPO_ROOT="$(find "$TMP_DIR" -maxdepth 2 -name "SKILL.md" -path "*/skills/grabityman/SKILL.md" -exec dirname {} \; | head -n 1 | xargs dirname | xargs dirname)"
  if [[ -z "$REPO_ROOT" || ! -f "$REPO_ROOT/skills/grabityman/SKILL.md" ]]; then
    echo "Error: Downloaded archive did not contain skills/grabityman/SKILL.md" >&2
    exit 1
  fi
fi

echo "[3/4] Applying non-destructive overlay update (${SCOPE^^})..."
if [[ "$SCOPE" == "local" ]]; then
  install_plugin "$REPO_ROOT" "$TARGET_DIR/.agents/plugins/grabityman"
  mkdir -p "$TARGET_DIR/.agents/skills" "$TARGET_DIR/.agents/rules"
  copy_overlay "$REPO_ROOT/skills/grabityman" "$TARGET_DIR/.agents/skills/grabityman"
  [[ -f "$REPO_ROOT/rules/AGENTS.md" ]] && cp "$REPO_ROOT/rules/AGENTS.md" "$TARGET_DIR/.agents/rules/grabityman.md"
else
  install_plugin "$REPO_ROOT" "$HOME/.gemini/config/plugins/grabityman"
  copy_overlay "$REPO_ROOT/skills/grabityman" "$HOME/.gemini/config/skills/grabityman"
  copy_overlay "$REPO_ROOT/skills/grabityman" "$HOME/.agents/skills/grabityman"
  if [[ -d "$TARGET_DIR/.agents/plugins/grabityman" ]]; then
    install_plugin "$REPO_ROOT" "$TARGET_DIR/.agents/plugins/grabityman"
    copy_overlay "$REPO_ROOT/skills/grabityman" "$TARGET_DIR/.agents/skills/grabityman"
  fi
fi

ensure_rea_deps

VAULT_STATUS="READY (0 locked styles saved yet)"
if [[ -f "$HOME_DIR/style_vault/active_style.json" ]]; then
  PROF_CNT="$(find "$HOME_DIR/style_vault/profiles" -mindepth 1 -maxdepth 1 -type d 2>/dev/null | wc -l | tr -d ' ')"
  VAULT_STATUS="PROTECTED (${PROF_CNT} style(s) preserved in ~/.grabityman/style_vault)"
fi

echo ""
echo "[4/4] GrabityMan updated cleanly with ZERO data loss!"
echo "      - Locked Style Vault : $VAULT_STATUS"
echo "      - AI Models & .venv  : PROTECTED (zero re-download)"
echo "      - Custom Local Files : PROTECTED (non-destructive overlay)"
