#!/usr/bin/env bash
# Makes the dark energy film from nothing: two universes, their tests, the measurements, the score and every frame.
#
# Usage:
#   simulation/render.sh [WORK_DIR]       default ~/.cache/gal-sim-dark-energy
#   SCENES="4 5" CUTS=landscape simulation/render.sh WORK_DIR     draws only these scenes again (0 to 9) and joins the film
#
# Writes dark-energy-landscape.mp4 (3840 x 2160), dark-energy-1080p.mp4 and dark-energy-portrait.mp4 (1080 x 1350), 60 frames a second.
# Needs a Rust toolchain, ffmpeg, JetBrains Mono and Python 3.12 with requirements.txt (PYTHON names it). 16 GB of memory and 13 GB of disk. No graphics card: 16 cores need ten minutes for the universes and about two hours for the film.
# The universes have to pass every test of gravity.py. If one fails, nothing is drawn.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LAB="$HERE/../../agent-configuration/papers/simulation/line-lab"
WORK="${1:-${XDG_CACHE_HOME:-$HOME/.cache}/gal-sim-dark-energy}"
PYTHON="${PYTHON:-python3}"
FFMPEG="${FFMPEG:-ffmpeg}"
SAMPLES="${SAMPLES:-$WORK/samples}"
AT=(0 16 40 54 70 112 130 158 176 194 212)
mkdir -p "$WORK/full"

fetch() { # file URL SHA-256
  [ -f "$WORK/$1" ] || curl -fsSL --retry 3 -o "$WORK/$1" "$2"
  echo "$3  $WORK/$1" | sha256sum --check --quiet
}
fetch pantheonplus.dat "https://raw.githubusercontent.com/PantheonPlusSH0ES/DataRelease/c447f0fea703fcd0fff57de5000947b5ca81286b/Pantheon%2B_Data/4_DISTANCES_AND_COVAR/Pantheon%2BSH0ES.dat" 1cb0fc379ef066afdc2ffd1857681cc478024570d8a3eba284fb645775198cf8
fetch wmap_ilc.fits https://lambda.gsfc.nasa.gov/data/map/dr5/dfp/ilc/wmap_ilc_9yr_v5.fits 4501090f824f9140e916339f9e8e490333f6ffe4257a6ee6a02526c8640099a9

for universe in constant octic; do
  [ -f "$WORK/full/$universe/run.json" ] || "$PYTHON" "$HERE/gravity.py" run "$universe" "$WORK/full" --n 256 --mesh 512 --steps 80
done
"$PYTHON" "$HERE/gravity.py" test "$WORK/full"
"$PYTHON" "$HERE/facts.py" "$WORK" > "$WORK/facts.txt"
if [ ! -f "$WORK/music.wav" ] || [ "$HERE/music.py" -nt "$WORK/music.wav" ]; then
  "$PYTHON" "$LAB/samples.py" "$SAMPLES"
  "$PYTHON" "$HERE/music.py" "$WORK" "$SAMPLES" "$WORK/music.wav"
fi
CARGO_TARGET_DIR="$WORK/build" cargo build --release --locked --quiet --manifest-path "$HERE/film/Cargo.toml"

cut() { # name width height quality
  "$PYTHON" "$HERE/words.py" "$WORK" "$2" "$3" "$WORK/scene-$1.bin"
  mkdir -p "$WORK/$1"
  for i in ${SCENES:-0 1 2 3 4 5 6 7 8 9}; do
    "$WORK/build/release/film" "$WORK/scene-$1.bin" "$WORK/full" "$2" "$3" 60 "${AT[i]}" "${AT[i+1]}" |
      "$FFMPEG" -v error -y -f rawvideo -pix_fmt rgb24 -s "$2x$3" -r 60 -i - \
        -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
        -c:v libx264 -preset "${PRESET:-medium}" -crf "$4" -profile:v high -g 120 "$WORK/$1/part-$i.mp4"
    mv "$WORK/$1/part-$i.mp4" "$WORK/$1/$i.mp4"
    echo "$1: scene $i is drawn"
  done
  for i in 0 1 2 3 4 5 6 7 8 9; do echo "file '$WORK/$1/$i.mp4'"; done > "$WORK/$1/list.txt"
  "$FFMPEG" -v error -y -f concat -safe 0 -i "$WORK/$1/list.txt" -i "$WORK/music.wav" -c:v copy -c:a aac -b:a 320k -movflags +faststart -shortest "$WORK/dark-energy-$1.mp4"
}
for name in ${CUTS:-landscape portrait}; do
  case "$name" in
    landscape)
      cut landscape 3840 2160 18
      "$FFMPEG" -v error -y -i "$WORK/dark-energy-landscape.mp4" -vf "scale=1920:1080:flags=lanczos" -c:v libx264 -preset medium -crf 18 -profile:v high -c:a copy -movflags +faststart "$WORK/dark-energy-1080p.mp4" ;;
    portrait) cut portrait 1080 1350 17 ;;
  esac
done
ls -l "$WORK"/dark-energy-*.mp4
