#!/bin/sh
set -eu
cd "$(dirname "$0")"
sha256sum --quiet -c plan.sha256
work=$(mktemp -d)
trap 'rm -f "$work"/proof "$work"/decision.py "$work"/verify.py "$work"/failure; rmdir "$work"' EXIT
lean -DwarningAsError=true Agreement.lean >"$work/proof"
grep "^'Agreement\." "$work/proof"
test "$(grep -c "^'Agreement\." "$work/proof")" -eq 11
if grep -Eq '(sorry|admit|^unsafe |^axiom )' Agreement.lean "$work/proof"; then exit 1; fi
python3 -IB verify.py <"$work/proof"
cp verify.py "$work"
reject_change() {
    sed "$1" decision.py >"$work/decision.py"
    if python3 -IB "$work/verify.py" <"$work/proof" >"$work/failure" 2>&1; then exit 1; fi
    grep -F "AssertionError: $2" "$work/failure"
}
reject_change 's/revision != self._revision/revision > self._revision/' 'wrong revision retained'
reject_change 's/self._reports.get(observer, True) and agrees/agrees/' 'objection lost'
reject_change 's/len(self._reports) == 2/len(self._reports) >= 1/' 'permission diverged from Lean'
