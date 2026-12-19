#!/usr/bin/env bash
# Reproduce the registered experiment from the public SDSS catalogues.
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
cd "$root"
mode=${1:?choose science or film}; out=${2:?absolute path for working data}
case "$out" in /*) ;; *) echo "An absolute working directory is required." >&2; exit 2;; esac
mkdir -p "$out"/{sdss,segments,plates,proof,voice}
sci=${SCIENCE_PY:-python3}; astro=${SKY_PY:-python3}; render=${RENDER_PY:-python3}; voice=${PIPER_PY:-python3}
export OPENBLAS_NUM_THREADS=${OPENBLAS_NUM_THREADS:-1} OMP_NUM_THREADS=${OMP_NUM_THREADS:-1}
py=verification/python
case "$mode" in
science)
    base=https://data.sdss.org/sas/dr16/eboss/lss/catalogs/DR16
    for file in eboss_lss_catalogs_DR16.sha1sum eBOSS_{LRGpCMASS,QSO}_clustering_data-{NGC,SGC}-vDR16.fits; do
        if ! test -s "$out/sdss/$file"; then
            curl --fail --location --retry 3 "$base/$file" --output "$out/sdss/$file.partial"
            mv "$out/sdss/$file.partial" "$out/sdss/$file"
        fi
    done
    "$astro" "$py/same_note_catalogues.py" "$out/sdss"
    "$sci" "$py/same_note_windows.py" "$out/sdss" verification/results/same-note-windows.json
    "$sci" "$py/same_note_growth.py" . verification/results/same-note-windows.json verification/results/same-note-growth.json
    "$sci" "$py/same_note_controls.py" .
    "$sci" "$py/same_note_joint.py" .
    ;;
film)
    archive=${3:?Hubble and Planck inputs from render-unstruck-bell.sh}; stage=${4:?paired fields and Blender hero plates from render-unstruck-bell.sh}
    if [[ "${SYNTHESIZE_NARRATION:-0}" == 1 ]]; then
    origin=https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/ljspeech/high
    for f in en_US-ljspeech-high.onnx en_US-ljspeech-high.onnx.json; do
        if ! test -s "$out/voice/$f"; then curl --fail --location --retry 3 "$origin/$f" --output "$out/voice/$f.partial";mv "$out/voice/$f.partial" "$out/voice/$f";fi
    done
    (cd "$out/voice" && sha256sum -c - <<'SUMS'
5d4f08ba6a2a48c44592eed3ce56bf85e9de3dd4e20df90541ae68a8310c029a  en_US-ljspeech-high.onnx
7e1f4634af596d83cca997fb7a931ba80b70f8a316a2655ee69c55365e0ace14  en_US-ljspeech-high.onnx.json
SUMS
    )
    "$voice" "$py/same_note_voice.py" "$out/voice"
    else
        "$render" - "$out/voice" <<'PY'
from pathlib import Path
from zipfile import ZipFile
import re,sys
target=Path(sys.argv[1])
with ZipFile('verification/assets/same-note-narration.zip') as z:
    assert len(z.namelist())==23 and all(re.fullmatch(r'[0-9]{2}-[01]\.wav',n) for n in z.namelist())
    for name in z.namelist():(target/name).write_bytes(z.read(name))
PY
    fi
    "$sci" "$py/same_note_plates.py" science . "$archive" "$out"
    "$render" "$py/same_note_plates.py" sky . "$archive" "$out"
    ff=$("$render" -c 'import imageio_ffmpeg as ff;print(ff.get_ffmpeg_exe())')
    "$sci" "$py/same_note_score.py" . "$out" "$ff"
    "$render" "$py/same_note_render.py" board . "$archive" "$stage" "$out"
    "$render" "$py/same_note_render.py" scene . "$archive" "$stage" "$out" {0..11}
    "$render" "$py/same_note_render.py" assemble . "$archive" "$stage" "$out"
    "$render" "$py/same_note_player.py" build . "$out"
    "$render" "$py/same_note_player.py" package . "$out"
    "$render" verification/tests/verify_same_note.py . "$archive" "$stage" "$out"
    ;;
*) echo "Expected science or film." >&2; exit 2;;
esac
