#!/usr/bin/env bash
# Render "Rule lab": run the model of the documented rules, make the music from its data, and draw every frame of scene.js with HyperFrames (Apache-2.0).
#
# Usage:
#   003-how-do-the-parts-compose/simulation/rule-lab/render.sh [WORK_DIR]
#   default WORK_DIR=~/.cache/gal-sim-003-rule-lab; writes rule-lab-landscape.mp4 (3840 x 2160) and rule-lab-portrait.mp4 (1080 x 1350) there.
#
# Needs Node 24, ffmpeg and ffprobe, Python 3 with numpy, and JetBrains Mono (SIL OFL; Debian/Ubuntu: fonts-jetbrains-mono). HyperFrames comes from npm,
# pinned with every package it needs by the hashes in package-lock.json, and fetches its own headless Chrome the first time. Its usage reports are off.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORK="${1:-${XDG_CACHE_HOME:-$HOME/.cache}/gal-sim-003-rule-lab}"
MONO_DIR="${MONO_DIR:-/usr/share/fonts/truetype/jetbrains-mono}"
export DO_NOT_TRACK=1 HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_NO_UPDATE_CHECK=1

for tool in node npm ffmpeg ffprobe python3; do
  command -v "$tool" > /dev/null || { echo "render.sh needs $tool" >&2; exit 1; }
done
for weight in Regular Medium; do
  [ -f "$MONO_DIR/JetBrainsMono-$weight.ttf" ] || { echo "JetBrains Mono $weight is not in $MONO_DIR; set MONO_DIR" >&2; exit 1; }
done
python3 -c 'import numpy' || { echo "render.sh needs numpy" >&2; exit 1; }

python3 "$HERE/simulate.py" check
mkdir -p "$WORK"
cp "$HERE/package.json" "$HERE/package-lock.json" "$WORK/"
npm ci --prefix "$WORK" --no-fund --no-audit --ignore-scripts
python3 "$HERE/music.py" "$HERE/runs-20261214.json" "$WORK/music.wav"

page() { # width height
  local width="$1" height="$2"
  cat << HTML
<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <title>Rule lab, question 003</title>
    <style>
      @font-face { font-family: "JetBrains Mono"; font-weight: 400; src: url("assets/JetBrainsMono-Regular.ttf"); }
      @font-face { font-family: "JetBrains Mono"; font-weight: 500; src: url("assets/JetBrainsMono-Medium.ttf"); }
      html, body { margin: 0; width: ${width}px; height: ${height}px; background: #000; overflow: hidden; }
      #stage, canvas { position: absolute; inset: 0; width: ${width}px; height: ${height}px; display: block; }
    </style>
  </head>
  <body>
    <div id="stage" data-composition-id="rule-lab" data-width="${width}" data-height="${height}" data-start="0" data-duration="34" data-fps="30">
      <canvas id="picture"></canvas>
      <audio id="music" data-start="0" data-duration="34" data-track-index="1" src="assets/music.wav"></audio>
    </div>
    <script src="data.js"></script>
    <script src="scene.js"></script>
  </body>
</html>
HTML
}
cut() { # name width height, then options of the renderer
  local name="$1" width="$2" height="$3" dir="$WORK/$1"
  shift 3
  mkdir -p "$dir/assets"
  page "$width" "$height" > "$dir/index.html"
  { printf 'window.RUNS = '; cat "$HERE/runs-20261214.json"; } > "$dir/data.js"
  cp "$HERE/scene.js" "$dir/"
  cp "$WORK/music.wav" "$MONO_DIR/JetBrainsMono-Regular.ttf" "$MONO_DIR/JetBrainsMono-Medium.ttf" "$dir/assets/"
  node "$WORK/node_modules/hyperframes/bin/hyperframes.mjs" render "$dir" -o "$WORK/rule-lab-$name.mp4" --quality delivery "$@"
}
cut landscape 1920 1080 --resolution landscape-4k
cut portrait 1080 1350
ls -l "$WORK"/rule-lab-*.mp4
