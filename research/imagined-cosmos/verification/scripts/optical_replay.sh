#!/usr/bin/env bash
# Run inside the pinned Lean lake environment, from any directory.
set -euo pipefail
ulimit -c 0
src=$(cd "$(dirname "$0")/../lean" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
cd "$tmp"
lean --version
for mod in OpticalHorizon OpticalAperture OpticalCoupling; do
    cp "$src/$mod.lean" .
    sha256sum "$mod.lean"
    lean -o "$mod.olean" "$mod.lean" > "$mod.audit"
    if grep -Eq 'warning:|error:|sorryAx|ofReduceBool|Lean.trustCompiler' "$mod.audit"; then
        cat "$mod.audit"
        exit 1
    fi
    cat "$mod.audit"
done
export LEAN_PATH="$PWD:$LEAN_PATH"
for mod in OpticalHorizon OpticalAperture OpticalCoupling; do
    LEAN_NUM_THREADS=1 leanchecker --verbose "$mod"
done
cat > Replay.lean <<'LEAN'
import OpticalHorizon
import OpticalAperture
import OpticalCoupling
#print axioms OpticalHorizon.exact_agreement_requires_empty_matter
#print axioms OpticalHorizon.differentiated_radius
#print axioms OpticalHorizon.clamped_weak_integral
#print axioms OpticalAperture.weighted_curvature
#print axioms OpticalCoupling.free_scale_shape
LEAN
lean Replay.lean > valid.txt
mv OpticalAperture.olean intact
mv OpticalAperture.lean source
printf '%s\n' 'namespace OpticalAperture' 'theorem control : True := True.intro' 'end OpticalAperture' > OpticalAperture.lean
lean -o OpticalAperture.olean OpticalAperture.lean
if lean Replay.lean > damaged.txt 2>&1; then
    echo "An import with the curvature theorem removed unexpectedly passed."
    exit 1
fi
grep -q 'weighted_curvature' damaged.txt
mv intact OpticalAperture.olean
mv source OpticalAperture.lean
lean Replay.lean | cmp - valid.txt
echo "Fresh build, separate kernel replay of all three modules, and missing-theorem negative control passed."
