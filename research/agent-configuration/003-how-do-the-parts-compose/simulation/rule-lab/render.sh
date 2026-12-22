#!/usr/bin/env bash
# Render "Rule lab": run the model of the documented rules, and draw every frame of scene.js with HyperFrames (Apache-2.0).
#
# Usage:
#   003-how-do-the-parts-compose/simulation/rule-lab/render.sh [WORK_DIR]
#   default WORK_DIR=~/.cache/gal-sim-003-rule-lab; writes rule-lab-landscape.mp4 (3840 x 2160) and rule-lab-portrait.mp4 (1080 x 1350) there.
#   MUSIC=resonance.mp3 puts the track under both, from the point where the released video starts it (README.md); without it they are silent.
#
# Needs Node 24, ffmpeg and ffprobe, Python 3, and JetBrains Mono (SIL OFL; Debian/Ubuntu: fonts-jetbrains-mono). HyperFrames comes from npm,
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
[ -z "${MUSIC:-}" ] || [ -f "$MUSIC" ] || { echo "MUSIC is not a file: $MUSIC" >&2; exit 1; }

python3 "$HERE/simulate.py" check
mkdir -p "$WORK"
cp "$HERE/package.json" "$HERE/package-lock.json" "$WORK/"
npm ci --prefix "$WORK" --no-fund --no-audit --ignore-scripts

cut() { # name width height, then options of the renderer
  local name="$1" width="$2" height="$3" dir="$WORK/$1"
  shift 3
  mkdir -p "$dir/assets"
  sed "s/__W__/$width/g; s/__H__/$height/g" "$HERE/index.html" > "$dir/index.html"
  { printf 'window.RUNS = '; cat "$HERE/runs-20261214.json"; } > "$dir/data.js"
  cp "$HERE/scene.js" "$dir/"
  cp "$MONO_DIR/JetBrainsMono-Regular.ttf" "$MONO_DIR/JetBrainsMono-Medium.ttf" "$dir/assets/"
  node "$WORK/node_modules/hyperframes/bin/hyperframes.mjs" render "$dir" -o "$WORK/rule-lab-$name.mp4" --quality delivery "$@"
  [ -n "${MUSIC:-}" ] || return 0
  ffmpeg -y -v error -i "$WORK/rule-lab-$name.mp4" -ss 157.6 -t 34 -i "$MUSIC" -map 0:v -map 1:a -c:v copy \
    -af 'afade=t=in:d=0.02,afade=t=out:st=31.5:d=2.5,loudnorm=I=-16:TP=-1' -ar 48000 -c:a aac -b:a 256k -movflags +faststart "$dir/with-music.mp4"
  mv "$dir/with-music.mp4" "$WORK/rule-lab-$name.mp4"
}
cut landscape 1920 1080 --resolution landscape-4k
cut portrait 1080 1350
ls -l "$WORK"/rule-lab-*.mp4
