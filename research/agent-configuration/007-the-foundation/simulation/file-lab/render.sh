#!/usr/bin/env bash
# Render "File lab": check the runs against the study's data, make the music from them, and draw every frame of scene.js with HyperFrames (Apache-2.0).
#
# Usage:
#   007-the-foundation/simulation/file-lab/render.sh [WORK_DIR]
#   default WORK_DIR=~/.cache/gal-sim-007-file-lab; writes file-lab-landscape.mp4 (3840 x 2160) and file-lab-portrait.mp4 (1080 x 1350) there.
#
# Needs Node 24, ffmpeg and ffprobe, Python 3 with numpy, and Inter (SIL OFL; Debian/Ubuntu: fonts-inter). HyperFrames comes from npm, pinned with
# every package it needs by the hashes in package-lock.json, and fetches its own headless Chrome the first time. Its usage reports are off.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORK="${1:-${XDG_CACHE_HOME:-$HOME/.cache}/gal-sim-007-file-lab}"
INTER_DIR="${INTER_DIR:-/usr/share/fonts/opentype/inter}"
export DO_NOT_TRACK=1 HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_NO_UPDATE_CHECK=1

for tool in node npm ffmpeg ffprobe python3; do
  command -v "$tool" > /dev/null || { echo "render.sh needs $tool" >&2; exit 1; }
done
for face in Inter-Regular InterDisplay-SemiBold; do
  [ -f "$INTER_DIR/$face.otf" ] || { echo "$face is not in $INTER_DIR; set INTER_DIR" >&2; exit 1; }
done

python3 "$HERE/runs.py" check
mkdir -p "$WORK"
cp "$HERE/package.json" "$HERE/package-lock.json" "$WORK/"
npm ci --prefix "$WORK" --no-fund --no-audit --ignore-scripts &
python3 "$HERE/music.py" "$HERE/runs-20261214.json" "$WORK/music.wav"
wait $!

cut() { # name width height, then options of the renderer
  local name="$1" width="$2" height="$3" dir="$WORK/$1"
  shift 3
  mkdir -p "$dir/assets"
  sed "s/__W__/$width/g; s/__H__/$height/g" "$HERE/index.html" > "$dir/index.html"
  { printf 'window.RUNS = '; cat "$HERE/runs-20261214.json"; } > "$dir/data.js"
  cp "$HERE/scene.js" "$dir/"
  cp "$WORK/music.wav" "$INTER_DIR/Inter-Regular.otf" "$INTER_DIR/InterDisplay-SemiBold.otf" "$dir/assets/"
  node "$WORK/node_modules/hyperframes/bin/hyperframes.mjs" render "$dir" -o "$WORK/file-lab-$name.mp4" --quality delivery "$@"
}
cut landscape 1920 1080 --resolution landscape-4k
cut portrait 1080 1350
ls -l "$WORK"/file-lab-*.mp4
