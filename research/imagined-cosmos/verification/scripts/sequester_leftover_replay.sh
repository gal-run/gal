#!/usr/bin/env bash
# Run in the pinned Lean/Mathlib environment (lake env, Lean 4.36.0).
set -euo pipefail
ulimit -c 0
src=$(cd "$(dirname "$0")/../lean" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
cd "$tmp"
lean --version
cp "$src/SequesterLeftover.lean" .
sha256sum SequesterLeftover.lean
lean -o SequesterLeftover.olean SequesterLeftover.lean > SequesterLeftover.audit 2>&1 || { cat SequesterLeftover.audit; exit 1; }
if grep -Eq 'warning:|error:|sorryAx|ofReduceBool|Lean.trustCompiler' SequesterLeftover.audit; then
    cat SequesterLeftover.audit
    exit 1
fi
cat SequesterLeftover.audit
export LEAN_PATH="$PWD:$LEAN_PATH"
LEAN_NUM_THREADS=1 leanchecker --verbose SequesterLeftover
cat > Replay.lean <<'LEAN'
import SequesterLeftover
#print axioms SequesterLeftover.flat_no_leftover
#print axioms SequesterLeftover.half_period_average
#print axioms SequesterLeftover.fraction_relation
#print axioms SequesterLeftover.causal_no_power_law
#print axioms SequesterLeftover.flat_derivative
#print axioms SequesterLeftover.flat_friedmann
#print axioms SequesterLeftover.turning_factor
#print axioms SequesterLeftover.turning_factor_radiation
#print axioms SequesterLeftover.never_accelerates
#print axioms SequesterLeftover.sin_sq_antiderivative
LEAN
lean Replay.lean > good.txt
mv SequesterLeftover.olean complete
mv SequesterLeftover.lean original
printf '%s\n' 'namespace SequesterLeftover' 'theorem control : True := True.intro' 'end SequesterLeftover' > SequesterLeftover.lean
lean -o SequesterLeftover.olean SequesterLeftover.lean
if lean Replay.lean > negative.txt 2>&1; then
    echo "The consumer accepted a module with the flat theorem removed."
    exit 1
fi
grep -q 'flat_no_leftover' negative.txt
mv original SequesterLeftover.lean
mv complete SequesterLeftover.olean
lean Replay.lean | cmp - good.txt
cat good.txt
echo "Fresh build, separate kernel replay, and missing-theorem negative control passed."
