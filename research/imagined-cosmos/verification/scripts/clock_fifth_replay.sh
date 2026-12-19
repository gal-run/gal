#!/usr/bin/env bash
# Run in the pinned Lean/Mathlib environment (lake env, Lean 4.36.0).
set -euo pipefail
ulimit -c 0
src=$(cd "$(dirname "$0")/../lean" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
cd "$tmp"
lean --version
cp "$src/ClockFifth.lean" .
sha256sum ClockFifth.lean
lean -o ClockFifth.olean ClockFifth.lean > ClockFifth.audit 2>&1 || { cat ClockFifth.audit; exit 1; }
if grep -Eq 'warning:|error:|sorryAx|ofReduceBool|Lean.trustCompiler' ClockFifth.audit; then
    cat ClockFifth.audit
    exit 1
fi
cat ClockFifth.audit
export LEAN_PATH="$PWD:$LEAN_PATH"
LEAN_NUM_THREADS=1 leanchecker --verbose ClockFifth
cat > Replay.lean <<'LEAN'
import ClockFifth
#print axioms ClockFifth.exceptional_relations
#print axioms ClockFifth.fifth_match_iff
#print axioms ClockFifth.exceptional_pair
#print axioms ClockFifth.fifth_is_derivative
LEAN
lean Replay.lean > good.txt
mv ClockFifth.olean complete
mv ClockFifth.lean original
printf '%s\n' 'namespace ClockFifth' 'theorem control : True := True.intro' 'end ClockFifth' > ClockFifth.lean
lean -o ClockFifth.olean ClockFifth.lean
if lean Replay.lean > negative.txt 2>&1; then
    echo "The consumer accepted a module with the fifth-derivative theorem removed."
    exit 1
fi
grep -q 'exceptional_relations' negative.txt
mv original ClockFifth.lean
mv complete ClockFifth.olean
lean Replay.lean | cmp - good.txt
echo "Fresh build, separate kernel replay, and missing-theorem negative control passed."
