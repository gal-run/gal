#!/usr/bin/env bash
# Run in the pinned Lean/Mathlib environment (lake env, Lean 4.36.0).
set -euo pipefail
ulimit -c 0
src=$(cd "$(dirname "$0")/../lean" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
cd "$tmp"
lean --version
cp "$src/DiffusionEstimate.lean" .
sha256sum DiffusionEstimate.lean
lean -o DiffusionEstimate.olean DiffusionEstimate.lean > DiffusionEstimate.audit 2>&1 || { cat DiffusionEstimate.audit; exit 1; }
if grep -Eq 'warning:|error:|sorryAx|ofReduceBool|Lean.trustCompiler' DiffusionEstimate.audit; then
    cat DiffusionEstimate.audit
    exit 1
fi
cat DiffusionEstimate.audit
export LEAN_PATH="$PWD:$LEAN_PATH"
LEAN_NUM_THREADS=1 leanchecker --verbose DiffusionEstimate
cat > Replay.lean <<'LEAN'
import DiffusionEstimate
#print axioms DiffusionEstimate.negHalfSq_derivative
#print axioms DiffusionEstimate.halfSq_derivative
#print axioms DiffusionEstimate.spin_average
#print axioms DiffusionEstimate.cutPrimitive_derivative
#print axioms DiffusionEstimate.cut_integral
#print axioms DiffusionEstimate.uncut_value
#print axioms DiffusionEstimate.cut_location
#print axioms DiffusionEstimate.prefactor
#print axioms DiffusionEstimate.mean_field_minimum
#print axioms DiffusionEstimate.mean_field_gas_trace
#print axioms DiffusionEstimate.mean_field_total_trace
LEAN
lean Replay.lean > good.txt
mv DiffusionEstimate.olean complete
mv DiffusionEstimate.lean original
printf '%s\n' 'namespace DiffusionEstimate' 'theorem control : True := True.intro' 'end DiffusionEstimate' > DiffusionEstimate.lean
lean -o DiffusionEstimate.olean DiffusionEstimate.lean
if lean Replay.lean > negative.txt 2>&1; then
    echo "The consumer accepted a module with the theorems removed."
    exit 1
fi
grep -q 'spin_average' negative.txt
mv original DiffusionEstimate.lean
mv complete DiffusionEstimate.olean
lean Replay.lean | cmp - good.txt
cat good.txt
echo "Fresh build, separate kernel replay, and missing-theorem negative control passed."
