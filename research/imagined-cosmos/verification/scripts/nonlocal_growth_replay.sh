#!/usr/bin/env bash
# Run in the pinned Lean/Mathlib environment (lake env, Lean 4.36.0).
set -euo pipefail
ulimit -c 0
src=$(cd "$(dirname "$0")/../lean" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
cd "$tmp"
lean --version
cp "$src/NonlocalGrowth.lean" .
sha256sum NonlocalGrowth.lean
lean -o NonlocalGrowth.olean NonlocalGrowth.lean > NonlocalGrowth.audit 2>&1 || { cat NonlocalGrowth.audit; exit 1; }
if grep -Eq 'warning:|error:|sorryAx|ofReduceBool|Lean.trustCompiler' NonlocalGrowth.audit; then
    cat NonlocalGrowth.audit
    exit 1
fi
cat NonlocalGrowth.audit
export LEAN_PATH="$PWD:$LEAN_PATH"
LEAN_NUM_THREADS=1 leanchecker --verbose NonlocalGrowth
cat > Replay.lean <<'LEAN'
import NonlocalGrowth
#print axioms NonlocalGrowth.newtonian_potential
#print axioms NonlocalGrowth.spatial_potential
#print axioms NonlocalGrowth.slip
#print axioms NonlocalGrowth.opposite_sign
#print axioms NonlocalGrowth.no_solution_at_pole
#print axioms NonlocalGrowth.early_slope
#print axioms NonlocalGrowth.early_exponents
LEAN
lean Replay.lean > good.txt
if grep -Eq 'sorryAx|ofReduceBool|trustCompiler' good.txt; then cat good.txt; exit 1; fi
mv NonlocalGrowth.olean complete
mv NonlocalGrowth.lean original
printf '%s\n' 'namespace NonlocalGrowth' 'theorem control : True := True.intro' 'end NonlocalGrowth' > NonlocalGrowth.lean
lean -o NonlocalGrowth.olean NonlocalGrowth.lean
if lean Replay.lean > negative.txt 2>&1; then
    echo "The consumer accepted a module with the theorems removed."
    exit 1
fi
grep -q 'newtonian_potential' negative.txt
mv original NonlocalGrowth.lean
mv complete NonlocalGrowth.olean
lean Replay.lean | cmp - good.txt
cat good.txt
echo "Fresh build, separate kernel replay, and missing-theorem negative control passed."
