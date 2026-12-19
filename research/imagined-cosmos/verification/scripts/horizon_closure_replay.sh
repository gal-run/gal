#!/usr/bin/env bash
# Run in the pinned Lean/Mathlib environment (lake env, Lean 4.36.0).
set -euo pipefail
ulimit -c 0
src=$(cd "$(dirname "$0")/../lean" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
cd "$tmp"
lean --version
cp "$src/HorizonClosure.lean" .
sha256sum HorizonClosure.lean
lean -o HorizonClosure.olean HorizonClosure.lean > HorizonClosure.audit 2>&1 || { cat HorizonClosure.audit; exit 1; }
if grep -Eq 'warning:|error:|sorryAx|ofReduceBool|Lean.trustCompiler' HorizonClosure.audit; then
    cat HorizonClosure.audit
    exit 1
fi
cat HorizonClosure.audit
export LEAN_PATH="$PWD:$LEAN_PATH"
LEAN_NUM_THREADS=1 leanchecker --verbose HorizonClosure
cat > Replay.lean <<'LEAN'
import HorizonClosure
#print axioms HorizonClosure.scaled_solution
#print axioms HorizonClosure.first_integral
#print axioms HorizonClosure.de_sitter_iff
#print axioms HorizonClosure.de_sitter_derivatives
LEAN
lean Replay.lean > good.txt
mv HorizonClosure.olean complete
mv HorizonClosure.lean original
printf '%s\n' 'namespace HorizonClosure' 'theorem control : True := True.intro' 'end HorizonClosure' > HorizonClosure.lean
lean -o HorizonClosure.olean HorizonClosure.lean
if lean Replay.lean > negative.txt 2>&1; then
    echo "The consumer accepted a module with the scaling theorem removed."
    exit 1
fi
grep -q 'scaled_solution' negative.txt
mv original HorizonClosure.lean
mv complete HorizonClosure.olean
lean Replay.lean | cmp - good.txt
echo "Fresh build, separate kernel replay, and missing-theorem negative control passed."
