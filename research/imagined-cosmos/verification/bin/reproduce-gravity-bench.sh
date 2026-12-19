#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$root"
science="${SCIENCE_PYTHON:-python3}"
astro="${ASTRO_PYTHON:-python3}"
render="${RENDER_PYTHON:-python3}"
plots="${FIGURE_PYTHON:-python3}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
py=verification/python
results=verification/results
case "${1:-science}" in
    science)
        "$science" "$py/gravity_bench.py" .
        "$science" "$py/gravity_controls.py" .
        "$science" "$py/gravity_lensing.py" .
        ;;
    catalogues)
        : "${BOSS_CATALOGUE_DIRECTORY:?Directory for the four public DR12 galaxy catalogues}"
        "$astro" "$py/gravity_catalog.py" "$BOSS_CATALOGUE_DIRECTORY" "$results/gravity-catalog.json" --download
        ;;
    figure)
        "$plots" "$py/gravity_figure.py" .
        ;;
    film)
        : "${GRAVITY_FILM_DIRECTORY:?Working directory for the afterword}"
        : "${OBSERVED_FILM_ARCHIVE:?Directory containing archive/weic2209a.tif and the archived Planck sky.npy}"
        : "${BOSS_CATALOGUE_DIRECTORY:?Directory containing the released LOWZ northern catalogue}"
        : "${SAME_NOTE_DIRECTORY:?Directory with the original exact narration takes and timings}"
        : "${FILM_SERIF:?Path to STIXGeneral.ttf}"
        mkdir -p "$GRAVITY_FILM_DIRECTORY"/{plates,segments,proof}
        "$astro" "$py/gravity_sky.py" "$BOSS_CATALOGUE_DIRECTORY/galaxy_DR12v5_LOWZ_North.fits.gz" "$GRAVITY_FILM_DIRECTORY/boss-wedge.npy"
        "$science" "$py/gravity_sound.py" mix . "$GRAVITY_FILM_DIRECTORY"
        "$render" "$py/gravity_afterword.py" . "$OBSERVED_FILM_ARCHIVE" "$GRAVITY_FILM_DIRECTORY"
        "$render" "$py/same_note_player.py" build . "$SAME_NOTE_DIRECTORY"
        "$render" "$py/same_note_player.py" package . "$GRAVITY_FILM_DIRECTORY"
        ;;
    *) printf '%s\n' 'Expected science, catalogues, figure or film.' >&2; exit 2 ;;
esac
