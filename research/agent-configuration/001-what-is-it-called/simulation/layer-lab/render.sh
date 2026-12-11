#!/usr/bin/env bash
# Render "Layer lab" from the data: build the agents file, build and render the Blender stage, make the music from the
# same data and timing, then draw the counters, labels and panels and encode H.264 with the music. The tools are pinned
# and installed by ../tools.sh; the typeface is JetBrains Mono (SIL OFL; Debian/Ubuntu: fonts-jetbrains-mono).
#
# Usage:
#   001-what-is-it-called/simulation/layer-lab/render.sh [WORK_DIR] [OUT.mp4] [portrait|landscape]
#   defaults: WORK_DIR=~/.cache/gal-sim-001-layer-lab (-landscape for the landscape cut), OUT=WORK_DIR/layer-lab.mp4,
#   portrait (4:5, 1080 x 1350). landscape is the 16:9 cut, 1920 x 1080: its stage is rendered 10% larger.
#
# Time: about 1.5 s per frame on 16 CPU cores for the 540 frames of the stage, plus a few minutes to draw and encode.
# An interrupted render resumes: frames already in WORK_DIR/stage are kept.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=../tools.sh
source "$HERE/../tools.sh"
LAYOUT="${3:-portrait}"
case "$LAYOUT" in
  portrait) PERCENT=100; SUFFIX="" ;;
  landscape) PERCENT=110; SUFFIX="-landscape" ;;
  *) echo "layout: portrait or landscape, not $LAYOUT" >&2; exit 2 ;;
esac
WORK="${1:-${XDG_CACHE_HOME:-$HOME/.cache}/gal-sim-001-layer-lab$SUFFIX}"
OUT="${2:-$WORK/layer-lab.mp4}"
Q="$HERE/../.."
AGENTS="$HERE/../one-layer/agents-20261210.json"
export MONO_DIR="${MONO_DIR:-/usr/share/fonts/truetype/jetbrains-mono}"
for weight in Regular Medium SemiBold; do   # every weight finish.py draws with, checked before the long render
  if [ ! -f "$MONO_DIR/JetBrainsMono-$weight.ttf" ]; then
    echo "JetBrains Mono $weight is not in $MONO_DIR (Debian/Ubuntu: fonts-jetbrains-mono); set MONO_DIR" >&2
    exit 1
  fi
done

setup
mkdir -p "$WORK" "$(dirname "$OUT")"
python3 "$HERE/../one-layer/prepare.py"
# frames already rendered are kept (an interrupted render resumes), but only for the same scene, agents file and size
stamp="$( { cat "$HERE/scene.py" "$AGENTS"; echo "$PERCENT"; } | sha256sum | cut -c1-16)"
if [ -d "$WORK/stage" ] && [ "$(cat "$WORK/stage.inputs" 2>/dev/null)" != "$stamp" ]; then
  rm -rf "$WORK/stage" "$WORK/large"
fi
echo "$stamp" > "$WORK/stage.inputs"
run_blender --python-exit-code 1 -P "$HERE/scene.py" -- "$AGENTS" "$WORK" --supersample 2 --percent "$PERCENT" \
  > "$WORK/blender.log" 2>&1 ||
  { echo "Blender failed; see $WORK/blender.log" >&2; exit 1; }
"$VENV/bin/python" "$HERE/music.py" "$AGENTS" "$WORK/overlay.json" "$WORK/music.wav"
"$VENV/bin/python" "$HERE/finish.py" "$AGENTS" "$Q/simulation/four-meanings/particles-20261210.json" \
  "$Q/formal/AgentConfiguration.lean" "$WORK" --layout "$LAYOUT" --audio "$WORK/music.wav" --out "$OUT"
echo "$OUT"
