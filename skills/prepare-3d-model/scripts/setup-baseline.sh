#!/usr/bin/env bash
# Idempotent baseline provisioning for prepare-3d-model on macOS (Apple Silicon).
# Heavy/optional tools (pymeshlab, blender, Tweaker-3) are lazy — installed on first use,
# not here. Safe to re-run; every step guards on "already present".
set -euo pipefail

if ! command -v brew >/dev/null 2>&1; then
  echo "error: Homebrew not found. Install from https://brew.sh first." >&2
  exit 1
fi

echo "== prepare-3d-model baseline =="

# --- Homebrew formulae: fast STL diagnostics, format conversion, headless thumbnails ---
for f in admesh assimp f3d; do
  if brew list --formula "$f" >/dev/null 2>&1; then
    echo "ok    $f (formula)"
  else
    echo "install $f ..."
    brew install "$f"
  fi
done

# --- PrusaSlicer (cask): headless slice + --info/--repair diagnostics ---
if brew list --cask prusaslicer >/dev/null 2>&1 || [ -d "/Applications/PrusaSlicer.app" ]; then
  echo "ok    prusaslicer (cask)"
else
  echo "install prusaslicer ..."
  brew install --cask prusaslicer
fi

# PrusaSlicer ships no PATH binary — expose the in-bundle CLI as `prusa-slicer`.
PS_BIN="/Applications/PrusaSlicer.app/Contents/MacOS/PrusaSlicer"
PS_LINK="$HOME/.local/bin/prusa-slicer"
if [ -x "$PS_BIN" ]; then
  mkdir -p "$HOME/.local/bin"
  if [ "$(readlink "$PS_LINK" 2>/dev/null || true)" != "$PS_BIN" ]; then
    ln -sf "$PS_BIN" "$PS_LINK"
    echo "link  prusa-slicer -> $PS_BIN"
  else
    echo "ok    prusa-slicer symlink"
  fi
fi

# --- Python deps (trimesh, cascadio) are PEP-723 uv-script deps, NOT global installs. ---
# The bundled scripts and reference one-liners pull them per-run via `uv run --with ...`.
echo
echo "baseline ready. Verify:"
echo "  admesh --version ; assimp version ; f3d --version ; prusa-slicer --help | head -1"
echo
echo "Lazy (install on first escalation, not here):"
echo "  pymeshlab   uv run --with 'pymeshlab>=2023.12' ...   (non-manifold edge repair)"
echo "  blender     brew install --cask blender               (Make Manifold / 3D-Print Toolbox)"
echo "  Tweaker-3   git clone https://github.com/ChristophSchranz/Tweaker-3  (auto-orient)"
