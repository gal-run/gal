#!/usr/bin/env bash
# Render "Line lab": check its numbers against the study's table, play the music from them, and draw every frame.
#
# Usage:
#   papers/simulation/line-lab/render.sh [WORK_DIR]
#   default WORK_DIR=~/.cache/gal-sim-line-lab; writes line-lab-landscape.mp4 (3840 x 2160), line-lab-1080p.mp4 and line-lab-portrait.mp4 (1080 x 1350) there, 60 frames a second.
#
# Needs a Rust toolchain, ffmpeg, Python 3 with numpy and Pillow (PYTHON names another one), and JetBrains Mono (SIL OFL; Debian/Ubuntu: fonts-jetbrains-mono).
# Downloads 307 MB of recordings the first time. No graphics card is needed: 16 cores draw five or six 4K frames a second.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORK="${1:-${XDG_CACHE_HOME:-$HOME/.cache}/gal-sim-line-lab}"
PYTHON="${PYTHON:-python3}"
DATA="$HERE/lines-20261214.json"

for tool in cargo ffmpeg "$PYTHON"; do
  command -v "$tool" > /dev/null || { echo "render.sh needs $tool" >&2; exit 1; }
done

"$PYTHON" "$HERE/lines.py" check
mkdir -p "$WORK"
CARGO_TARGET_DIR="$WORK/build" cargo build --release --locked --quiet --manifest-path "$HERE/film/Cargo.toml"
"$PYTHON" "$HERE/samples.py" "$WORK/samples"
"$PYTHON" "$HERE/music.py" "$DATA" "$WORK/samples" "$WORK/music.wav"

cut() { # name width height quality
  "$PYTHON" "$HERE/words.py" "$DATA" "$2" "$3" "$WORK/words-$1.bin"
  "$WORK/build/release/film" "$WORK/words-$1.bin" "$2" "$3" 60 0 34 |
    ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s "$2x$3" -r 60 -i - -i "$WORK/music.wav" \
      -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
      -c:v libx264 -preset medium -crf "$4" -profile:v high -c:a aac -b:a 320k -movflags +faststart -t 34 "$WORK/line-lab-$1.mp4"
}
cut landscape 3840 2160 16
cut portrait 1080 1350 15
ffmpeg -v error -y -i "$WORK/line-lab-landscape.mp4" -vf "scale=1920:1080:flags=lanczos" -c:v libx264 -preset slow -crf 16 -profile:v high -c:a copy -movflags +faststart "$WORK/line-lab-1080p.mp4"
ls -l "$WORK"/line-lab-*.mp4
