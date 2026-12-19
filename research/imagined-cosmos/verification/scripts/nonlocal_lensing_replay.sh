#!/usr/bin/env bash
# Run in the pinned Lean/Mathlib environment (lake env, Lean 4.36.0).
set -euo pipefail
ulimit -c 0
src=$(cd "$(dirname "$0")/../lean" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
cd "$tmp"
lean --version
cp "$src/NonlocalLensing.lean" .
sha256sum NonlocalLensing.lean
lean -o NonlocalLensing.olean NonlocalLensing.lean > NonlocalLensing.audit 2>&1 || { cat NonlocalLensing.audit; exit 1; }
if grep -Eq 'warning:|error:|sorryAx|ofReduceBool|Lean.trustCompiler' NonlocalLensing.audit; then
    cat NonlocalLensing.audit
    exit 1
fi
cat NonlocalLensing.audit
export LEAN_PATH="$PWD:$LEAN_PATH"
LEAN_NUM_THREADS=1 leanchecker --verbose NonlocalLensing
cat > Replay.lean <<'LEAN'
import NonlocalLensing
#print axioms NonlocalLensing.lensing_sum
#print axioms NonlocalLensing.sigma_eq
#print axioms NonlocalLensing.sigma_gt_one
LEAN
lean Replay.lean > good.txt
if grep -Eq 'sorryAx|ofReduceBool|trustCompiler' good.txt; then cat good.txt; exit 1; fi
mv NonlocalLensing.olean complete
mv NonlocalLensing.lean original
printf '%s\n' 'namespace NonlocalLensing' 'theorem control : True := True.intro' 'end NonlocalLensing' > NonlocalLensing.lean
lean -o NonlocalLensing.olean NonlocalLensing.lean
if lean Replay.lean > negative.txt 2>&1; then
    echo "The consumer accepted a module with the theorems removed."
    exit 1
fi
grep -q 'lensing_sum' negative.txt
mv original NonlocalLensing.lean
mv complete NonlocalLensing.olean
lean Replay.lean | cmp - good.txt
cat good.txt
echo "Fresh build, separate kernel replay, and missing-theorem negative control passed."
