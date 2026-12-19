#!/usr/bin/env bash
# Run in the pinned Lean/Mathlib environment.
set -euo pipefail
ulimit -c 0
src=$(cd "$(dirname "$0")/../lean" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
cd "$tmp"
lean --version
for mod in CurvedOptics VacuumShift TidalDerivatives; do
    cp "$src/$mod.lean" .
    sha256sum "$mod.lean"
    lean -o "$mod.olean" "$mod.lean" > "$mod.audit" 2>&1
    if grep -Eq 'warning:|error:|sorryAx|ofReduceBool|Lean.trustCompiler' "$mod.audit"; then
        cat "$mod.audit"
        exit 1
    fi
    cat "$mod.audit"
done
export LEAN_PATH="$PWD:$LEAN_PATH"
for mod in CurvedOptics VacuumShift TidalDerivatives; do
    LEAN_NUM_THREADS=1 leanchecker --verbose "$mod"
done
cat > Replay.lean <<'LEAN'
import CurvedOptics
import VacuumShift
import TidalDerivatives
#print axioms TidalDerivatives.proper_clock_prediction
#print axioms TidalDerivatives.fourth_from_clock_derivatives
#print axioms CurvedOptics.optical_trace
#print axioms CurvedOptics.sine_ratio
#print axioms CurvedOptics.sinh_ratio
#print axioms VacuumShift.fixed_gravity_detects_shift
#print axioms VacuumShift.retuned_gravity_classification
#print axioms VacuumShift.de_sitter_realization
#print axioms VacuumShift.two_observer_control
LEAN
lean Replay.lean > good.txt
mv VacuumShift.olean complete
mv VacuumShift.lean original
printf '%s\n' 'namespace VacuumShift' 'theorem control : True := True.intro' 'end VacuumShift' > VacuumShift.lean
lean -o VacuumShift.olean VacuumShift.lean
if lean Replay.lean > negative.txt 2>&1; then
    echo "The consumer accepted a module with the vacuum-shift theorem removed."
    exit 1
fi
grep -q 'fixed_gravity_detects_shift' negative.txt
mv original VacuumShift.lean
mv complete VacuumShift.olean
lean Replay.lean | cmp - good.txt
echo "Fresh build, separate kernel replay of all three modules, and missing-theorem negative control passed."
