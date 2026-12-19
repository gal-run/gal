#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$root"
sci="${SCIENCE_PYTHON:-python3}"
figure="${FIGURE_PYTHON:-python3}"
py=verification/python
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
inputs(){
    : "${VELOCITY_SURVEY_DIRECTORY:?Directory for the original public survey and ACT files}"
    "$sci" "$py/velocity_inputs.py" "$VELOCITY_SURVEY_DIRECTORY" verification/results/velocity-inputs.json
    "$sci" "$py/velocity_release.py" . "$VELOCITY_SURVEY_DIRECTORY"
    "$sci" "$py/velocity_act_inputs.py" . "$VELOCITY_SURVEY_DIRECTORY/act"
    "$sci" "$py/velocity_release_controls.py" . "$VELOCITY_SURVEY_DIRECTORY"
}
science(){
    for name in theory neutrinos assay weyl act volume; do "$sci" "$py/velocity_$name.py" .; done
}
mocks(){
    : "${VELOCITY_SURVEY_DIRECTORY:?Directory for the original public survey mocks}"
    mkdir -p "$VELOCITY_SURVEY_DIRECTORY"
    "$sci" "$py/velocity_mocks.py" . "$VELOCITY_SURVEY_DIRECTORY"
}
case "${1:-science}" in
  inputs) inputs ;;
  science) science ;;
  mocks) mocks ;;
  figure) "$figure" "$py/velocity_figure.py" . ;;
  all) inputs; science; mocks; "$figure" "$py/velocity_figure.py" . ;;
  *) printf '%s\n' 'Expected inputs, science, mocks, figure or all.' >&2; exit 2 ;;
esac
