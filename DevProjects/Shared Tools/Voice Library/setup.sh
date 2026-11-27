#!/bin/sh
set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
PATH="$HOME/.local/bin:$PATH"
export PATH
DATA_HOME=${XDG_DATA_HOME:-"$HOME/.local/share"}
VOICE_HOME="$DATA_HOME/application-projects/voice-library"
RUNTIME="$VOICE_HOME/runtime-cosyvoice"
COSYVOICE_SOURCE="$VOICE_HOME/cosyvoice-source"
COSYVOICE_REVISION=074ca6dc9e80a2f424f1f74b48bdd7d3fea531cc

if ! command -v uv >/dev/null 2>&1; then
  echo "uv is required. Install it from https://docs.astral.sh/uv/getting-started/installation/" >&2
  exit 1
fi

mkdir -p "$VOICE_HOME"
uv python install 3.10
if [ ! -x "$RUNTIME/bin/python" ]; then
  uv venv --python 3.10 "$RUNTIME"
fi
uv pip install --python "$RUNTIME/bin/python" \
  --extra-index-url https://download.pytorch.org/whl/cpu \
  -r "$SCRIPT_DIR/requirements.txt"

if [ ! -d "$COSYVOICE_SOURCE/.git" ]; then
  git clone --depth 1 https://github.com/FunAudioLLM/CosyVoice.git "$COSYVOICE_SOURCE"
  current_revision=$(git -C "$COSYVOICE_SOURCE" rev-parse HEAD)
  if [ "$current_revision" != "$COSYVOICE_REVISION" ]; then
    git -C "$COSYVOICE_SOURCE" fetch --depth 1 origin "$COSYVOICE_REVISION"
    git -C "$COSYVOICE_SOURCE" checkout --detach "$COSYVOICE_REVISION"
  fi
elif [ "$(git -C "$COSYVOICE_SOURCE" rev-parse HEAD)" != "$COSYVOICE_REVISION" ]; then
  echo "Existing CosyVoice source has a different revision; preserving it." >&2
  exit 1
fi

git -C "$COSYVOICE_SOURCE" submodule update --init --recursive
"$RUNTIME/bin/python" "$SCRIPT_DIR/voice_library.py" setup-models
