#!/usr/bin/env bash
# Run in the pinned Lean/Mathlib environment (lake env, Lean 4.36.0).
set -euo pipefail
ulimit -c 0
src=$(cd "$(dirname "$0")/../lean" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
cd "$tmp"
lean --version
cp "$src/PlanckMassVariation.lean" .
sha256sum PlanckMassVariation.lean
lean -o PlanckMassVariation.olean PlanckMassVariation.lean > PlanckMassVariation.audit 2>&1 || { cat PlanckMassVariation.audit; exit 1; }
if grep -Eq 'warning:|error:|sorryAx|ofReduceBool|Lean.trustCompiler' PlanckMassVariation.audit; then
    cat PlanckMassVariation.audit
    exit 1
fi
cat PlanckMassVariation.audit
export LEAN_PATH="$PWD:$LEAN_PATH"
LEAN_NUM_THREADS=1 leanchecker --verbose PlanckMassVariation
cat > Replay.lean <<'LEAN'
import PlanckMassVariation
#print axioms PlanckMassVariation.ricci_minus_two_lambda_fluid
#print axioms PlanckMassVariation.ricci_minus_two_lambda
#print axioms PlanckMassVariation.trace_form
#print axioms PlanckMassVariation.constraint_integral
#print axioms PlanckMassVariation.constraint_forces_negative
#print axioms PlanckMassVariation.no_nonnegative_lambda
#print axioms PlanckMassVariation.volume_momentum_derivative
#print axioms PlanckMassVariation.constraint_boundary
#print axioms PlanckMassVariation.constraint_split
#print axioms PlanckMassVariation.constraint_iff
#print axioms PlanckMassVariation.dust_constraint_iff_flat
#print axioms PlanckMassVariation.flat_solution_derivative
#print axioms PlanckMassVariation.flat_solution_friedmann
#print axioms PlanckMassVariation.sinSqPrimitive_derivative
#print axioms PlanckMassVariation.sin_sq_integral
#print axioms PlanckMassVariation.cycle_mean
#print axioms PlanckMassVariation.mean_density_twice_turn
#print axioms PlanckMassVariation.flat_constraint_holds
#print axioms PlanckMassVariation.critical_cell
#print axioms PlanckMassVariation.critical_cell_leftover
#print axioms PlanckMassVariation.turn_below_static
#print axioms PlanckMassVariation.collapsing_cell_mean
#print axioms PlanckMassVariation.collapsing_cell_ratio
#print axioms PlanckMassVariation.sinhSqPrimitive_derivative
#print axioms PlanckMassVariation.sinh_sq_integral
#print axioms PlanckMassVariation.sinh_sq_integral_two_mul
#print axioms PlanckMassVariation.letter_collapse_condition
#print axioms PlanckMassVariation.precursor_collapse_condition
#print axioms PlanckMassVariation.general_scaling
LEAN
lean Replay.lean > good.txt
mv PlanckMassVariation.olean complete
mv PlanckMassVariation.lean original
printf '%s\n' 'namespace PlanckMassVariation' 'theorem control : True := True.intro' 'end PlanckMassVariation' > PlanckMassVariation.lean
lean -o PlanckMassVariation.olean PlanckMassVariation.lean
if lean Replay.lean > negative.txt 2>&1; then
    echo "The consumer accepted a module with the theorems removed."
    exit 1
fi
grep -q 'constraint_forces_negative' negative.txt
mv original PlanckMassVariation.lean
mv complete PlanckMassVariation.olean
lean Replay.lean | cmp - good.txt
cat good.txt
echo "Fresh build, separate kernel replay, and missing-theorem negative control passed."
