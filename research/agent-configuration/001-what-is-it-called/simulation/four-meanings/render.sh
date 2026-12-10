#!/usr/bin/env bash
# Render "one phrase, four meanings" from the data: build the particle file, build and render the Blender scene, then
# add the glow and the captions and encode the video. The tools are pinned and installed by ../tools.sh.
#
# Usage:
#   001-what-is-it-called/simulation/four-meanings/render.sh [WORK_DIR] [OUT.mp4]
#   defaults: WORK_DIR=~/.cache/gal-sim-001-four-meanings, OUT=WORK_DIR/one-phrase-four-meanings.mp4
#
# Time: about 2 s per frame on 16 CPU cores, so about 30 minutes for the 780 frames, plus a few minutes to encode.
# An interrupted render resumes: frames already in WORK_DIR/frames are kept.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=../tools.sh
source "$HERE/../tools.sh"
WORK="${1:-${XDG_CACHE_HOME:-$HOME/.cache}/gal-sim-001-four-meanings}"
OUT="${2:-$WORK/one-phrase-four-meanings.mp4}"
PARTICLES="$HERE/particles-20261210.json"

setup
mkdir -p "$WORK"
python3 "$HERE/prepare.py"
run_blender -P "$HERE/scene.py" -- "$PARTICLES" "$WORK" > "$WORK/blender.log" 2>&1
"$VENV/bin/python" "$HERE/finish.py" "$PARTICLES" "$WORK" "$OUT"
echo "$OUT"
