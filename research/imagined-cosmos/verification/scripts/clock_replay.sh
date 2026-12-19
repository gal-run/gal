#!/usr/bin/env bash
# Run in the pinned Lean/Mathlib environment (lake env, Lean 4.36.0).
set -euo pipefail
ulimit -c 0
src=$(cd "$(dirname "$0")/../lean" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
cd "$tmp"
lean --version
cp "$src/ClockBound.lean" .
sha256sum ClockBound.lean
lean -o ClockBound.olean ClockBound.lean > ClockBound.audit 2>&1 || { cat ClockBound.audit; exit 1; }
if grep -Eq 'warning:|error:|sorryAx|ofReduceBool|Lean.trustCompiler' ClockBound.audit; then
    cat ClockBound.audit
    exit 1
fi
cat ClockBound.audit
export LEAN_PATH="$PWD:$LEAN_PATH"
LEAN_NUM_THREADS=1 leanchecker --verbose ClockBound
cat > Replay.lean <<'LEAN'
import ClockBound
#print axioms ClockBound.clock_bound
#print axioms ClockBound.attained
#print axioms ClockBound.every_lower_value
#print axioms ClockBound.radial_from_clock
LEAN
lean Replay.lean > good.txt
mv ClockBound.olean complete
mv ClockBound.lean original
printf '%s\n' 'namespace ClockBound' 'theorem control : True := True.intro' 'end ClockBound' > ClockBound.lean
lean -o ClockBound.olean ClockBound.lean
if lean Replay.lean > negative.txt 2>&1; then
    echo "The consumer accepted a module with the clock-bound theorem removed."
    exit 1
fi
grep -q 'clock_bound' negative.txt
mv original ClockBound.lean
mv complete ClockBound.olean
lean Replay.lean | cmp - good.txt
echo "Fresh build, separate kernel replay, and missing-theorem negative control passed."
