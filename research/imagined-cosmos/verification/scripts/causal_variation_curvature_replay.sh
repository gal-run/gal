#!/usr/bin/env bash
# Run in the pinned Lean/Mathlib environment (lake env, Lean 4.36.0).
set -euo pipefail
ulimit -c 0
src=$(cd "$(dirname "$0")/../lean" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
cd "$tmp"
lean --version
cp "$src/CausalVariationCurvature.lean" .
sha256sum CausalVariationCurvature.lean
lean -o CausalVariationCurvature.olean CausalVariationCurvature.lean > CausalVariationCurvature.audit 2>&1 || { cat CausalVariationCurvature.audit; exit 1; }
if grep -Eq 'warning:|error:|sorryAx|ofReduceBool|Lean.trustCompiler' CausalVariationCurvature.audit; then
    cat CausalVariationCurvature.audit
    exit 1
fi
cat CausalVariationCurvature.audit
export LEAN_PATH="$PWD:$LEAN_PATH"
LEAN_NUM_THREADS=1 leanchecker --verbose CausalVariationCurvature
cat > Replay.lean <<'LEAN'
import CausalVariationCurvature
#print axioms CausalVariationCurvature.weight
#print axioms CausalVariationCurvature.curvature_negative
#print axioms CausalVariationCurvature.curvature_linear
#print axioms CausalVariationCurvature.curvature_monotone
#print axioms CausalVariationCurvature.matter_only
LEAN
lean Replay.lean > good.txt
mv CausalVariationCurvature.olean complete
mv CausalVariationCurvature.lean original
printf '%s\n' 'namespace CausalVariationCurvature' 'theorem control : True := True.intro' 'end CausalVariationCurvature' > CausalVariationCurvature.lean
lean -o CausalVariationCurvature.olean CausalVariationCurvature.lean
if lean Replay.lean > negative.txt 2>&1; then
    echo "The consumer accepted a module with the theorems removed."
    exit 1
fi
grep -q 'curvature_negative' negative.txt
mv original CausalVariationCurvature.lean
mv complete CausalVariationCurvature.olean
lean Replay.lean | cmp - good.txt
cat good.txt
echo "Fresh build, separate kernel replay, and missing-theorem negative control passed."
