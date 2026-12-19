#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
cd "$root"
out=${1:?Usage: render-observed-film.sh /absolute/work /absolute/planck-smica.fits}
fits=${2:?Pass the published Planck PR3 SMICA FITS path}
case "$out" in /*) ;; *) echo "Use an absolute render directory." >&2; exit 2;; esac
mkdir -p "$out/plates" "$out/cycles4k"
renderer=${RENDER_PY:-python3}
science=${SCIENCE_PY:-python3}
astro=${SKY_PY:-python3}
blender=${BLENDER:-blender}
oidn=$(command -v "${OIDN:-oidnDenoise}")
"$astro" verification/python/observed_film_sky.py "$fits" "$out/sky.npy"
"$renderer" verification/python/observed_film_archive.py "$out"
"$science" verification/python/paired_volume.py compute "$out/density.npz" "$out/paired-parameters.json"
"$renderer" verification/python/matter_optics.py "$out/density.npz" "$out/plates" --stills --width 3840
"$renderer" verification/python/observed_film_volume.py "$out/density.npz" "$out/travel"
"$renderer" verification/python/observatory_assets.py "$out/stage"
"$blender" -b -t "${FILM_THREADS:-4}" --factory-startup --python-exit-code 1 --python verification/python/cycles_instrument.py -- "$out/stage" "$out/cycles4k" --frames 336,696 --width 3840 --samples 14
"$renderer" - "$out" "$oidn" <<'PY'
from pathlib import Path
import sys
from PIL import Image
sys.path.insert(0,'verification/python')
from cycles_finish import denoise
out=Path(sys.argv[1])
for key in ('0336','0696'):
    with Image.open(out/'cycles4k'/(key+'.png')) as im:
        denoise(im.convert('RGB'),out/'plates'/('ring-'+key+'.png'),Path(sys.argv[2]))
PY
"$renderer" verification/python/observed_film_score.py public/observational-data.json "$out/score.wav"
"$renderer" verification/python/observed_film_render.py screen "$out"
"$renderer" verification/python/observed_film_render.py gallery "$out"
for index in {0..10}; do
    "$renderer" verification/python/observed_film_render.py scene "$out" --index "$index"
done
"$renderer" verification/python/observed_film_render.py join "$out"
"$renderer" verification/tests/verify_observed_film.py media "$out" public
cp "$out/verified-film.json" verification/results/observed-film.json
