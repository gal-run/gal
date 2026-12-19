#!/usr/bin/env bash
# Run in the pinned Lean/Mathlib environment (lake env, Lean 4.36.0).
set -euo pipefail
ulimit -c 0
src=$(cd "$(dirname "$0")/../lean" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
cd "$tmp"
lean --version
cp "$src/ObserverBoundary.lean" .
sha256sum ObserverBoundary.lean
lean -o ObserverBoundary.olean ObserverBoundary.lean > ObserverBoundary.audit 2>&1 || { cat ObserverBoundary.audit; exit 1; }
if grep -Eq 'warning:|error:|sorryAx|ofReduceBool|Lean.trustCompiler' ObserverBoundary.audit; then
    cat ObserverBoundary.audit
    exit 1
fi
cat ObserverBoundary.audit
export LEAN_PATH="$PWD:$LEAN_PATH"
LEAN_NUM_THREADS=1 leanchecker --verbose ObserverBoundary
cat > Replay.lean <<'LEAN'
import ObserverBoundary
#print axioms ObserverBoundary.gradient_norm
#print axioms ObserverBoundary.redshift_gradient
#print axioms ObserverBoundary.constant_two_thirds
#print axioms ObserverBoundary.constant_general
#print axioms ObserverBoundary.intrinsic_age
#print axioms ObserverBoundary.intrinsic_age_exceeds
#print axioms ObserverBoundary.curvature_profile
LEAN
lean Replay.lean > good.txt
mv ObserverBoundary.olean complete
mv ObserverBoundary.lean original
printf '%s\n' 'namespace ObserverBoundary' 'theorem control : True := True.intro' 'end ObserverBoundary' > ObserverBoundary.lean
lean -o ObserverBoundary.olean ObserverBoundary.lean
if lean Replay.lean > negative.txt 2>&1; then
    echo "The consumer accepted a module with the theorems removed."
    exit 1
fi
grep -q 'gradient_norm' negative.txt
mv original ObserverBoundary.lean
mv complete ObserverBoundary.olean
lean Replay.lean | cmp - good.txt
cat good.txt
echo "Fresh build, separate kernel replay, and missing-theorem negative control passed."
