#!/usr/bin/env bash
# Run in the pinned Lean/Mathlib environment (lake env, Lean 4.36.0).
set -euo pipefail
ulimit -c 0
src=$(cd "$(dirname "$0")/../lean" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
cd "$tmp"
lean --version
cp "$src/CausalEntropic.lean" .
sha256sum CausalEntropic.lean
lean -o CausalEntropic.olean CausalEntropic.lean > CausalEntropic.audit 2>&1 || { cat CausalEntropic.audit; exit 1; }
if grep -Eq 'warning:|error:|sorryAx|ofReduceBool|Lean.trustCompiler' CausalEntropic.audit; then
    cat CausalEntropic.audit
    exit 1
fi
cat CausalEntropic.audit
export LEAN_PATH="$PWD:$LEAN_PATH"
LEAN_NUM_THREADS=1 leanchecker --verbose CausalEntropic
cat > Replay.lean <<'LEAN'
import CausalEntropic
#print axioms CausalEntropic.radius_le_half
#print axioms CausalEntropic.flat_weight
#print axioms CausalEntropic.mmax_antitone
#print axioms CausalEntropic.cap_continuous
LEAN
lean Replay.lean > good.txt
if grep -Eq 'sorryAx|ofReduceBool|trustCompiler' good.txt; then cat good.txt; exit 1; fi
mv CausalEntropic.olean complete
mv CausalEntropic.lean original
printf '%s\n' 'namespace CausalEntropic' 'theorem control : True := True.intro' 'end CausalEntropic' > CausalEntropic.lean
lean -o CausalEntropic.olean CausalEntropic.lean
if lean Replay.lean > negative.txt 2>&1; then
    echo "The consumer accepted a module with the theorems removed."
    exit 1
fi
grep -q 'radius_le_half' negative.txt
mv original CausalEntropic.lean
mv complete CausalEntropic.olean
lean Replay.lean | cmp - good.txt
cat good.txt
echo "Fresh build, separate kernel replay, and missing-theorem negative control passed."
