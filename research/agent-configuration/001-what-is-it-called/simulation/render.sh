#!/usr/bin/env bash
# Render simulation 001 from the data: build the particle file, build and render the Blender scene, then add the glow
# and the captions and encode the video. Every tool is pinned below and installed in user space: no root, nothing
# system-wide, nothing outside $OPT.
#
# Usage:
#   001-what-is-it-called/simulation/render.sh [WORK_DIR] [OUT.mp4]
#   defaults: WORK_DIR=~/.cache/gal-sim-001, OUT=WORK_DIR/one-phrase-four-meanings.mp4
#
# Needs: curl, sha256sum, tar, uv, the Inter typeface (Debian/Ubuntu: fonts-inter) and, on a headless Debian/Ubuntu
# server without X11/GL client libraries, apt-get (used only to download packages, which are unpacked under $OPT).
# Time: about 2 s per frame on 16 CPU cores, so about 30 minutes for the 780 frames, plus a few minutes to encode.
# An interrupted render resumes: frames already in WORK_DIR/frames are kept.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORK="${1:-${XDG_CACHE_HOME:-$HOME/.cache}/gal-sim-001}"
OUT="${2:-$WORK/one-phrase-four-meanings.mp4}"
OPT="${GAL_SIM_OPT:-$HOME/.local/opt}"
PARTICLES="$HERE/particles-20261210.json"

BLENDER_VERSION=5.3.0
BLENDER_SHA256=dacb8264197a3f7fda6001285a5a506fc97ee943881261c2c3bd63c882f22e05  # blender-5.3.0.sha256, linux-x64
BLENDER_URL="https://download.blender.org/release/Blender5.3/blender-$BLENDER_VERSION-linux-x64.tar.xz"
BLENDER="$OPT/blender-$BLENDER_VERSION-linux-x64/blender"
LIBS="$OPT/blender-libs/root/usr/lib/x86_64-linux-gnu"
VENV="$OPT/research-sim-venv"
PY_PINS=(numpy==2.5.5 pillow==13.0.0 imageio-ffmpeg==0.8.2)
export INTER_DIR="${INTER_DIR:-/usr/share/fonts/opentype/inter}"

setup() {
  mkdir -p "$OPT"
  if [ ! -x "$BLENDER" ]; then
    local tmp
    tmp="$(mktemp -d)"
    curl -fsSL -o "$tmp/blender.tar.xz" "$BLENDER_URL"
    echo "$BLENDER_SHA256  $tmp/blender.tar.xz" | sha256sum -c --quiet -
    tar -xJf "$tmp/blender.tar.xz" -C "$OPT"
    rm -rf "$tmp"
  fi
  if ! LD_LIBRARY_PATH="$LIBS" "$BLENDER" -b --version >/dev/null 2>&1; then
    local tmp
    tmp="$(mktemp -d)"
    (cd "$tmp" && apt-get download libsm6 libice6 libgl1 libglx0 libglvnd0 >/dev/null)
    for f in "$tmp"/*.deb; do dpkg-deb -x "$f" "$OPT/blender-libs/root"; done
    rm -rf "$tmp"
  fi
  if [ ! -x "$VENV/bin/python" ]; then
    uv venv -q "$VENV" --python 3.12
  fi
  VIRTUAL_ENV="$VENV" uv pip install -q "${PY_PINS[@]}"
  [ -f "$INTER_DIR/Inter-Medium.otf" ] || { echo "Inter not found in $INTER_DIR (set INTER_DIR)" >&2; exit 1; }
}

setup
mkdir -p "$WORK"
python3 "$HERE/prepare.py"
LD_LIBRARY_PATH="$LIBS" "$BLENDER" -b -P "$HERE/scene.py" -- "$PARTICLES" "$WORK" > "$WORK/blender.log" 2>&1
"$VENV/bin/python" "$HERE/finish.py" "$PARTICLES" "$WORK" "$OUT"
echo "$OUT"
