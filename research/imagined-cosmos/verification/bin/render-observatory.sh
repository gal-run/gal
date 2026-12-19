#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
cd "$root"
out=${1:?Usage: render-observatory.sh /absolute/render-output}
case "$out" in /*) ;; *) echo 'Supply an absolute render output directory.' >&2; exit 2;; esac
mkdir -p "$out"
science_py=${SCIENCE_PY:-python3}
render_py=${RENDER_PY:-python3}
vtk_py=${VTK_PY:-python3}
pv_bin=${PVPYTHON:-pvpython}
blender_bin=${BLENDER:-blender}
oidn_bin=${OIDN:-oidnDenoise}
oidn_path=$(command -v "$oidn_bin")
threads=${FILM_THREADS:-4}
"$science_py" verification/python/paired_volume.py compute "$out/density.npz" verification/results/paired-volume.json
"$vtk_py" verification/python/paired_volume.py vtk "$out/density.npz" public/cosmic-web-growth.vti
for mode in build verify; do
    "$pv_bin" --no-mpi verification/python/paraview_growth_state.py "$mode" public/cosmic-web-growth.vti public/growth-fields.pvsm verification/results/paired-volume.json
done
"$render_py" verification/python/observatory_assets.py "$out/stage"
"$blender_bin" -b -t "$threads" --factory-startup --python-exit-code 1 --python verification/python/cycles_instrument.py -- "$out/stage" "$out/cycles" --frames 336,468,792,696 --width 2240 --samples 36 --blend "$out/observatory.blend"
"$blender_bin" -b -t "$threads" --factory-startup --python-exit-code 1 --python verification/python/cycles_instrument.py -- "$out/stage" "$out/motion" --frames 552:696,714:766 --width 1920 --samples 6
cp "$out/observatory.blend" public/growth-comparator.blend
"$render_py" verification/python/cycles_finish.py "$out" --oidn "$oidn_path" --compare public
"$render_py" verification/python/matter_optics.py "$out/density.npz" public --stills --width 1920
"$render_py" verification/python/matter_optics.py "$out/density.npz" "$out/webframes" --sequence --width 1920
"$render_py" verification/python/observatory_screen.py public/observatory.html
"$render_py" verification/python/observatory_cut.py "$out" "$out/observatory.final.mp4"
cp "$out/observatory.final.mp4" public/observatory-cut.mp4
"$render_py" verification/tests/verify_observatory.py "$out" public/observatory-cut.mp4
