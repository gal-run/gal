#!/usr/bin/env bash
# Run in the pinned Lean/Mathlib environment (lake env, Lean 4.36.0).
set -euo pipefail
ulimit -c 0
src=$(cd "$(dirname "$0")/../lean" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
cd "$tmp"
lean --version
cp "$src/SequesterSlope.lean" .
sha256sum SequesterSlope.lean
lean -o SequesterSlope.olean SequesterSlope.lean > SequesterSlope.audit 2>&1 || { cat SequesterSlope.audit; exit 1; }
if grep -Eq 'warning:|error:|sorryAx|ofReduceBool|Lean.trustCompiler' SequesterSlope.audit; then
    cat SequesterSlope.audit
    exit 1
fi
cat SequesterSlope.audit
export LEAN_PATH="$PWD:$LEAN_PATH"
LEAN_NUM_THREADS=1 leanchecker --verbose SequesterSlope
cat > Replay.lean <<'LEAN'
import SequesterSlope
#print axioms SequesterSlope.momentum_derivative
#print axioms SequesterSlope.rate_identity
#print axioms SequesterSlope.volume_rate
#print axioms SequesterSlope.density_rate
#print axioms SequesterSlope.log_rate
#print axioms SequesterSlope.one_cutoff
#print axioms SequesterSlope.solving_cutoff
#print axioms SequesterSlope.constraint_without_potential
#print axioms SequesterSlope.flat_field_mean
#print axioms SequesterSlope.flat_field_no_solution
#print axioms SequesterSlope.turn_sign
#print axioms SequesterSlope.no_acceleration_constant_vacuum
#print axioms SequesterSlope.start_velocity
#print axioms SequesterSlope.start_acceleration
#print axioms SequesterSlope.start_dust
#print axioms SequesterSlope.start_radiation
LEAN
lean Replay.lean > good.txt
mv SequesterSlope.olean complete
mv SequesterSlope.lean original
printf '%s\n' 'namespace SequesterSlope' 'theorem control : True := True.intro' 'end SequesterSlope' > SequesterSlope.lean
lean -o SequesterSlope.olean SequesterSlope.lean
if lean Replay.lean > negative.txt 2>&1; then
    echo "The consumer accepted a module with the theorems removed."
    exit 1
fi
grep -q 'momentum_derivative' negative.txt
mv original SequesterSlope.lean
mv complete SequesterSlope.olean
lean Replay.lean | cmp - good.txt
cat good.txt
echo "Fresh build, separate kernel replay, and missing-theorem negative control passed."
