#!/usr/bin/env bash
# GrabityMan One-Command Studio Setup (macOS / Linux)
# Installs official open-source runtime components locally in ~/.grabityman
# and registers GrabityMan as an auto-activating Antigravity Plugin + Skill
# (globally across all projects OR locally inside a chosen folder).

set -euo pipefail

TIER="lite"
SCOPE="global"
TARGET_DIR="$(pwd)"
HOME_DIR="${GRABITYMAN_HOME:-$HOME/.grabityman}"
SKIP_GLOBAL=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --tier) TIER="$2"; shift 2 ;;
    --scope) SCOPE="$2"; shift 2 ;;
    --target-dir) TARGET_DIR="$2"; shift 2 ;;
    --home) HOME_DIR="$2"; shift 2 ;;
    --skip-global) SKIP_GLOBAL=1; shift ;;
    *) echo "Unknown flag: $1"; exit 1 ;;
  esac
done

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
REPO_ROOT="$(cd "$SKILL_ROOT/../.." && pwd)"

copy_overlay() {
  local SRC="$1"
  local DST="$2"
  mkdir -p "$DST"
  # Non-destructive overlay copy: updates official files WITHOUT deleting any user custom local files!
  cp -R "$SRC/." "$DST/"
}

install_plugin() {
  local DEST="$1"
  mkdir -p "$DEST/skills"
  if [[ -f "$REPO_ROOT/plugin.json" ]]; then
    cp "$REPO_ROOT/plugin.json" "$DEST/plugin.json"
  else
    printf '{"name":"grabityman"}\n' > "$DEST/plugin.json"
  fi
  if [[ -d "$REPO_ROOT/rules" ]]; then
    copy_overlay "$REPO_ROOT/rules" "$DEST/rules"
  fi
  copy_overlay "$SKILL_ROOT" "$DEST/skills/grabityman"
}

echo ""
echo "=========================================================="
echo "  GRABITYMAN ANIMATION STUDIO — LOCAL SETUP (${TIER^^})"
echo "=========================================================="
echo "Runtime folder : $HOME_DIR"
echo "Install scope  : ${SCOPE^^} (automatic zero-mention activation)"
echo "Safety notice  : 100% official open-source software, runs offline."
echo ""

for cmd in node npm python3 ffmpeg curl unzip; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "ERROR: Missing prerequisite '$cmd'. Please install it and re-run setup.sh."
    exit 1
  fi
done

mkdir -p "$HOME_DIR/models/kokoro" "$HOME_DIR/tools/rhubarb"

echo "[1/5] Installing Node animation & composition packages..."
cp "$SKILL_ROOT/templates/package.json" "$HOME_DIR/package.json"
(cd "$HOME_DIR" && npm install --no-audit --no-fund)

if ! find "$HOME_DIR/tools/rhubarb" -name "rhubarb" -type f | grep -q .; then
  echo "[2/5] Installing lip-sync analyzer (v1.13.0)..."
  OS_NAME="$(uname -s)"
  if [[ "$OS_NAME" == "Darwin" ]]; then
    URL="https://github.com/DanielSWolf/rhubarb-lip-sync/releases/download/v1.13.0/Rhubarb-Lip-Sync-1.13.0-macOS.zip"
  else
    URL="https://github.com/DanielSWolf/rhubarb-lip-sync/releases/download/v1.13.0/Rhubarb-Lip-Sync-1.13.0-Linux.zip"
  fi
  curl -fsSL "$URL" -o "$HOME_DIR/tools/rhubarb/rhubarb.zip"
  unzip -qo "$HOME_DIR/tools/rhubarb/rhubarb.zip" -d "$HOME_DIR/tools/rhubarb"
  rm -f "$HOME_DIR/tools/rhubarb/rhubarb.zip"
  find "$HOME_DIR/tools/rhubarb" -name "rhubarb" -type f -exec chmod +x {} \;
else
  echo "[2/5] Lip-sync analyzer already present."
fi

VENV_DIR="$HOME_DIR/.venv"
VENV_PY="$VENV_DIR/bin/python"
if [[ ! -x "$VENV_PY" ]]; then
  echo "[3/5] Creating isolated Python studio environment..."
  if command -v uv >/dev/null 2>&1; then
    uv venv "$VENV_DIR" --python 3.11
  else
    python3 -m venv "$VENV_DIR"
  fi
fi

py_install() {
  if command -v uv >/dev/null 2>&1; then
    uv pip install --python "$VENV_PY" "$@"
  else
    "$VENV_PY" -m pip install --upgrade "$@"
  fi
}

echo "[4/5] Installing voice, audio & REA v3.5 visual studio packages ($TIER tier)..."
py_install soundfile scipy numpy pillow kokoro-onnx

if [[ ! -f "$HOME_DIR/models/kokoro/kokoro-v1.0.onnx" ]]; then
  curl -fsSL "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx" \
    -o "$HOME_DIR/models/kokoro/kokoro-v1.0.onnx"
fi
if [[ ! -f "$HOME_DIR/models/kokoro/voices-v1.0.bin" ]]; then
  curl -fsSL "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin" \
    -o "$HOME_DIR/models/kokoro/voices-v1.0.bin"
fi

if [[ "$TIER" == "full" ]]; then
  echo "      Installing Full Studio GPU voice & alignment runtime..."
  py_install torch torchaudio qwen-tts whisperx huggingface-hub accelerate
  mkdir -p "$HOME_DIR/models/qwen3-tts-1.7b-customvoice"
  "$VENV_PY" -c "from huggingface_hub import snapshot_download; snapshot_download(repo_id='Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice', local_dir='$HOME_DIR/models/qwen3-tts-1.7b-customvoice')"
fi

if [[ "$SKIP_GLOBAL" -eq 0 ]]; then
  if [[ "$SCOPE" == "local" ]]; then
    echo "[5/5] Installing GrabityMan locally with auto-activation into $TARGET_DIR ..."
    install_plugin "$TARGET_DIR/.agents/plugins/grabityman"
    mkdir -p "$TARGET_DIR/.agents/skills" "$TARGET_DIR/.agents/rules"
    copy_overlay "$SKILL_ROOT" "$TARGET_DIR/.agents/skills/grabityman"
    [[ -f "$REPO_ROOT/rules/AGENTS.md" ]] && cp "$REPO_ROOT/rules/AGENTS.md" "$TARGET_DIR/.agents/rules/grabityman.md"
  else
    echo "[5/5] Installing GrabityMan globally with automatic zero-mention activation..."
    install_plugin "$HOME/.gemini/config/plugins/grabityman"
    for DST in "$HOME/.gemini/config/skills/grabityman" "$HOME/.agents/skills/grabityman"; do
      copy_overlay "$SKILL_ROOT" "$DST"
    done
  fi
fi

cat > "$HOME_DIR/config.json" <<EOF
{
  "tier": "$TIER",
  "scope": "$SCOPE",
  "home": "$HOME_DIR"
}
EOF

echo ""
echo "Running environment health verification..."
"$VENV_PY" "$SKILL_ROOT/scripts/verify_env.py" --home "$HOME_DIR"
echo ""
echo "GrabityMan setup complete! Just ask for any video story naturally — GrabityMan activates automatically."
