#!/usr/bin/env bash
# Render "27 agents, one layer" from the data: build the agents file, build and render the Blender scene, add the glow,
# labels and captions, then join the title card, the main sequence and the end card with MLT (Kdenlive's engine). The
# tools are pinned and installed by ../tools.sh.
#
# Usage:
#   001-what-is-it-called/simulation/one-layer/render.sh [WORK_DIR] [OUT.mp4]
#   defaults: WORK_DIR=~/.cache/gal-sim-001-one-layer, OUT=WORK_DIR/27-agents-one-layer.mp4
#
# Time: about 2 s per frame on 16 CPU cores for the 1,230 frames of the main sequence, plus a few minutes to caption and
# encode. An interrupted render resumes: frames already in WORK_DIR/frames are kept.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=../tools.sh
source "$HERE/../tools.sh"
WORK="${1:-${XDG_CACHE_HOME:-$HOME/.cache}/gal-sim-001-one-layer}"
OUT="${2:-$WORK/27-agents-one-layer.mp4}"
AGENTS="$HERE/agents-20261210.json"

setup
setup_melt
mkdir -p "$WORK"
python3 "$HERE/prepare.py"
run_blender -P "$HERE/scene.py" -- "$AGENTS" "$WORK" > "$WORK/blender.log" 2>&1
"$VENV/bin/python" "$HERE/finish.py" "$AGENTS" "$WORK"
# The edit: 3.5 s title card, a half-second dissolve into the main sequence, a 0.8 s dissolve into the 6 s end card. It
# is written as an MLT XML file first (WORK_DIR/edit.mlt, the format of Kdenlive's projects), then rendered from it.
(cd "$WORK" && run_melt -profile atsc_1080p_30 title.png out=104 main.mp4 -mix 15 -mixer luma \
  end.png out=179 -mix 24 -mixer luma -consumer xml:edit.mlt)
(cd "$WORK" && run_melt -quiet edit.mlt -consumer "avformat:$OUT" vcodec=libx264 crf=18 preset=slow pix_fmt=yuv420p \
  movflags=+faststart an=1)
echo "$OUT"
