#!/usr/bin/env bash
# Render "Bit lab": play the music, draw every frame, and write bit-lab-landscape.mp4 (3840 x 2160), bit-lab-1080p.mp4 and bit-lab-portrait.mp4 (1080 x 1350), 60 frames a second.
#
# Usage: simulation/render.sh [WORK_DIR] [landscape|portrait|draft ...]     default WORK_DIR=~/.cache/gal-sim-bit-lab
#
# Needs what papers/simulation/line-lab/render.sh needs: Rust, ffmpeg, Python 3 with numpy and Pillow (PYTHON names another one), JetBrains Mono, and 307 MB of recordings, downloaded once.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; LINE="$HERE/../../papers/simulation/line-lab"
WORK="${1:-${XDG_CACHE_HOME:-$HOME/.cache}/gal-sim-bit-lab}"; PYTHON="${PYTHON:-python3}"; shift || true
SAMPLES="${SAMPLES:-$WORK/samples}"; mkdir -p "$WORK"
CARGO_TARGET_DIR="$WORK/build" cargo build --release --quiet --manifest-path "$HERE/film/Cargo.toml"
"$PYTHON" "$LINE/samples.py" "$SAMPLES"
"$PYTHON" -B "$HERE/music.py" "$SAMPLES" "$WORK/music.wav"
cut() { # name width height quality
  "$PYTHON" -B "$HERE/words.py" "$2" "$3" "$WORK/words-$1.bin"
  "$WORK/build/release/film" "$WORK/words-$1.bin" "$2" "$3" 60 0 60 |
    ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s "$2x$3" -r 60 -i - -i "$WORK/music.wav" \
      -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
      -c:v libx264 -preset medium -crf "$4" -profile:v high -c:a aac -b:a 320k -movflags +faststart -t 60 "$WORK/bit-lab-$1.mp4"
}
[ $# -gt 0 ] || set -- landscape portrait
for one; do
  case $one in
    landscape) cut landscape 3840 2160 16
      ffmpeg -v error -y -i "$WORK/bit-lab-landscape.mp4" -vf "scale=1920:1080:flags=lanczos" -c:v libx264 -preset slow -crf 16 -profile:v high -c:a copy -movflags +faststart "$WORK/bit-lab-1080p.mp4" ;;
    portrait) cut portrait 1080 1350 15 ;;
    draft) cut draft 1280 720 18 ;;
  esac
done
ls -l "$WORK"/bit-lab-*.mp4
