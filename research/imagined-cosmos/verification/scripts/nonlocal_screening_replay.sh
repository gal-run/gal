#!/usr/bin/env bash
# Run in the pinned Lean/Mathlib environment (lake env, Lean 4.36.0).
set -euo pipefail
ulimit -c 0
src=$(cd "$(dirname "$0")/../lean" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
cd "$tmp"
lean --version
cp "$src/NonlocalScreening.lean" .
sha256sum NonlocalScreening.lean
lean -o NonlocalScreening.olean NonlocalScreening.lean > NonlocalScreening.audit 2>&1 || { cat NonlocalScreening.audit; exit 1; }
if grep -Eq 'warning:|error:|sorryAx|ofReduceBool|Lean.trustCompiler' NonlocalScreening.audit; then
    cat NonlocalScreening.audit
    exit 1
fi
cat NonlocalScreening.audit
export LEAN_PATH="$PWD:$LEAN_PATH"
LEAN_NUM_THREADS=1 leanchecker --verbose NonlocalScreening
cat > Replay.lean <<'LEAN'
import NonlocalScreening
#print axioms NonlocalScreening.sign_stays
#print axioms NonlocalScreening.gamma_lt_one
#print axioms NonlocalScreening.matter_kernel
LEAN
lean Replay.lean > good.txt
if grep -Eq 'sorryAx|ofReduceBool|trustCompiler' good.txt; then cat good.txt; exit 1; fi
mv NonlocalScreening.olean complete
mv NonlocalScreening.lean original
printf '%s\n' 'namespace NonlocalScreening' 'theorem control : True := True.intro' 'end NonlocalScreening' > NonlocalScreening.lean
lean -o NonlocalScreening.olean NonlocalScreening.lean
if lean Replay.lean > negative.txt 2>&1; then
    echo "The consumer accepted a module with the theorems removed."
    exit 1
fi
grep -q 'sign_stays' negative.txt
mv original NonlocalScreening.lean
mv complete NonlocalScreening.olean
lean Replay.lean | cmp - good.txt
cat good.txt
echo "Fresh build, separate kernel replay, and missing-theorem negative control passed."
