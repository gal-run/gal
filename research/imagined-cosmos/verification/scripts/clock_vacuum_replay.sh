#!/usr/bin/env bash
# Run in the pinned Lean/Mathlib environment (lake env, Lean 4.36.0).
set -euo pipefail
ulimit -c 0
src=$(cd "$(dirname "$0")/../lean" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
cd "$tmp"
lean --version
cp "$src/ClockVacuum.lean" .
sha256sum ClockVacuum.lean
lean -o ClockVacuum.olean ClockVacuum.lean > ClockVacuum.audit 2>&1 || { cat ClockVacuum.audit; exit 1; }
if grep -Eq 'warning:|error:|sorryAx|ofReduceBool|Lean.trustCompiler' ClockVacuum.audit; then
    cat ClockVacuum.audit
    exit 1
fi
cat ClockVacuum.audit
export LEAN_PATH="$PWD:$LEAN_PATH"
LEAN_NUM_THREADS=1 leanchecker --verbose ClockVacuum
cat > Replay.lean <<'LEAN'
import ClockVacuum
#print axioms ClockVacuum.at_most_two_vacua
#print axioms ClockVacuum.vacuum_is_root
#print axioms ClockVacuum.horizon_unique
#print axioms ClockVacuum.horizon_exists
LEAN
lean Replay.lean > good.txt
mv ClockVacuum.olean complete
mv ClockVacuum.lean original
printf '%s\n' 'namespace ClockVacuum' 'theorem control : True := True.intro' 'end ClockVacuum' > ClockVacuum.lean
lean -o ClockVacuum.olean ClockVacuum.lean
if lean Replay.lean > negative.txt 2>&1; then
    echo "The consumer accepted a module with the two-vacua theorem removed."
    exit 1
fi
grep -q 'at_most_two_vacua' negative.txt
mv original ClockVacuum.lean
mv complete ClockVacuum.olean
lean Replay.lean | cmp - good.txt
echo "Fresh build, separate kernel replay, and missing-theorem negative control passed."
