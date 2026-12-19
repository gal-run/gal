#!/usr/bin/env bash
# Run in the pinned Lean/Mathlib environment (lake env, Lean 4.36.0).
set -euo pipefail
ulimit -c 0
src=$(cd "$(dirname "$0")/../lean" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
cd "$tmp"
lean --version
cp "$src/ZeroActionBoundary.lean" .
sha256sum ZeroActionBoundary.lean
lean -o ZeroActionBoundary.olean ZeroActionBoundary.lean > ZeroActionBoundary.audit 2>&1 || { cat ZeroActionBoundary.audit; exit 1; }
if grep -Eq 'warning:|error:|sorryAx|ofReduceBool|Lean.trustCompiler' ZeroActionBoundary.audit; then
    cat ZeroActionBoundary.audit
    exit 1
fi
cat ZeroActionBoundary.audit
export LEAN_PATH="$PWD:$LEAN_PATH"
LEAN_NUM_THREADS=1 leanchecker --verbose ZeroActionBoundary
cat > Replay.lean <<'LEAN'
import ZeroActionBoundary
#print axioms ZeroActionBoundary.expansion_flux_split
#print axioms ZeroActionBoundary.ricci_integral_split
#print axioms ZeroActionBoundary.matter_era_terms
#print axioms ZeroActionBoundary.wall_flux
#print axioms ZeroActionBoundary.flat_solution_derivative
#print axioms ZeroActionBoundary.flat_solution_friedmann
#print axioms ZeroActionBoundary.flat_acceleration
#print axioms ZeroActionBoundary.flat_ricci_integrand
#print axioms ZeroActionBoundary.ball_integrand
#print axioms ZeroActionBoundary.ballPrimitive_derivative
#print axioms ZeroActionBoundary.ball_condition_integral
#print axioms ZeroActionBoundary.ball_condition_iff
#print axioms ZeroActionBoundary.root_unique_aux
#print axioms ZeroActionBoundary.root_unique
#print axioms ZeroActionBoundary.root_exists
#print axioms ZeroActionBoundary.entry_fraction
#print axioms ZeroActionBoundary.entry_time
#print axioms ZeroActionBoundary.action_density_minus_rho
#print axioms ZeroActionBoundary.action_density_pressure
#print axioms ZeroActionBoundary.zero_action_minus_rho
#print axioms ZeroActionBoundary.zero_action_pressure
#print axioms ZeroActionBoundary.vacuum_cancels
LEAN
lean Replay.lean > good.txt
mv ZeroActionBoundary.olean complete
mv ZeroActionBoundary.lean original
printf '%s\n' 'namespace ZeroActionBoundary' 'theorem control : True := True.intro' 'end ZeroActionBoundary' > ZeroActionBoundary.lean
lean -o ZeroActionBoundary.olean ZeroActionBoundary.lean
if lean Replay.lean > negative.txt 2>&1; then
    echo "The consumer accepted a module with the theorems removed."
    exit 1
fi
grep -q 'ricci_integral_split' negative.txt
mv original ZeroActionBoundary.lean
mv complete ZeroActionBoundary.olean
lean Replay.lean | cmp - good.txt
cat good.txt
echo "Fresh build, separate kernel replay, and missing-theorem negative control passed."
