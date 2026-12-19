#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
cd "$root"
out=${1:?Use an absolute path for the film workspace}
fits=${2:?Provide the original Planck PR3 SMICA temperature and confidence-mask FITS}
case "$out" in /*) ;; *) echo "Use an absolute workspace path." >&2;exit 2;; esac
archive=${3:-"$out/archive-inputs"}
renderer=${RENDER_PY:-python3}
science=${SCIENCE_PY:-python3}
astro=${SKY_PY:-python3}
blender=${BLENDER:-blender}
threads=${FILM_THREADS:-3}
oidn=$(command -v "${OIDN:-oidnDenoise}")
mkdir -p "$out/hero-raw" "$out/hero" "$out/striker" "$out/relief-raw" "$archive"
"$science" -c 'import camb; assert camb.__version__ == "1.6.5", camb.__version__'
"$astro" verification/python/observed_film_sky.py "$fits" "$archive/sky.npy"
"$astro" verification/tests/verify_observed_film.py sky "$fits" "$archive/sky.npy"
"$renderer" verification/python/observed_film_archive.py "$archive"
"$science" verification/python/bell_intervals.py . verification/results/unstruck-intervals.json
"$science" verification/python/bell_fields.py "$out" ${REFERENCE_GRID:+"$REFERENCE_GRID"}
for epoch in early middle late;do
    "$renderer" verification/python/bell_fields.py "$out" --expose "$epoch"
done
cp "$out/unstruck-a.webp" "$out/unstruck-b.webp" public/
"$blender" -b -t "$threads" --factory-startup --python-exit-code 1 --python verification/python/bell_stage.py -- "$out/hero-raw" --width 3840 --samples 14
"$blender" -b -t "$threads" --factory-startup --python-exit-code 1 --python verification/python/bell_striker.py -- "$out/striker"
"$blender" -b -t "$threads" --factory-startup --python-exit-code 1 --python verification/python/bell_pressure.py -- "$out/relief-raw"
"$renderer" - "$out" "$oidn" <<'PY'
from pathlib import Path
import sys
from PIL import Image
sys.path.insert(0,"verification/python")
from cycles_finish import denoise
out=Path(sys.argv[1])
for directory in ("hero-raw","relief-raw"):
    for frame in sorted((out/directory).glob("*.png")):
        with Image.open(frame) as image:
            denoise(image.convert("RGB"),out/"hero"/frame.name,Path(sys.argv[2]))
PY
"$science" verification/python/bell_score.py . "$out/score.wav"
"$renderer" verification/python/bell_player.py
"$renderer" verification/python/bell_render.py board . "$archive" "$out"
for i in {0..14};do "$renderer" verification/python/bell_render.py scene . "$archive" "$out" --index "$i";done
"$renderer" verification/python/bell_render.py assemble . "$archive" "$out"
"$renderer" verification/tests/verify_unstruck.py . "$archive" "$out"
cp "$out/verified-unstruck.json" verification/results/unstruck-film.json
