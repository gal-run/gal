#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$root"
sci="${SCIENCE_PYTHON:-python3}"
fig="${FIGURE_PYTHON:-python3}"
cache="${COMMON_SURVEY_DIRECTORY:-${XDG_CACHE_HOME:-$HOME/.cache}/imagined-cosmos/kids-2dflens}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
inputs() {
    "$sci" verification/python/common_inputs.py . "$cache"
    "$sci" verification/python/common_operator.py . "$cache"
}
science() {
    for name in covariance assay design shells calibration; do
        "$sci" "verification/python/common_$name.py" .
    done
    "$sci" verification/python/common_halo.py . "$cache"
    "$sci" verification/python/common_joint.py .
}
figures() {
    "$fig" verification/python/common_figure.py .
    "$fig" verification/python/common_control_figure.py .
}
case "${1:-science}" in
    inputs) inputs ;;
    science) science ;;
    figure) figures ;;
    all) inputs; science; figures ;;
    *) echo "Expected inputs, science, figure or all." >&2; exit 2 ;;
esac
