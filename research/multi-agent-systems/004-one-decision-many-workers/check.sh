#!/bin/sh
set -eu
cd "$(dirname "$0")"
sha256sum --quiet -c plan.sha256
temp=$(mktemp -d)
trap 'rm -f "$temp"/proof "$temp"/out "$temp"/division.py "$temp"/study.py "$temp"/reject; rmdir "$temp"' EXIT
lean -DwarningAsError=true Division.lean > "$temp/proof"
grep "^'Division\." "$temp/proof"
test "$(grep -c "^'Division\." "$temp/proof")" -eq 12
if grep -Eq "sorryAx|^axiom |^unsafe |admit$" "$temp/proof" Division.lean; then exit 1; fi
python3 -IB study.py <"$temp/proof" >"$temp/out"
cmp "$temp/out" results.json
cp study.py "$temp/"
# Break the identity rule in an isolated copy.
sed 's/entries.setdefault(request,/entries.setdefault(request.question,/' division.py > "$temp/division.py"
if python3 -IB "$temp/study.py" < "$temp/proof" > "$temp/reject" 2>&1; then exit 1; fi
grep 'AssertionError: different facts merged or same decision repeated' "$temp/reject"
# Ignore the last unit of budget. The admission oracle must reject the change.
sed 's/balance > 0/balance >= 0/' division.py > "$temp/division.py"
if python3 -IB "$temp/study.py" < "$temp/proof" > "$temp/reject" 2>&1; then exit 1; fi
grep 'AssertionError: admission differs from the independent rule' "$temp/reject"
# Deliberately omit a debit. The book must expose the dropped charge.
sed 's/self.units -= 1/self.units -= 0/' division.py > "$temp/division.py"
if python3 -IB "$temp/study.py" < "$temp/proof" > "$temp/reject" 2>&1; then exit 1; fi
grep -q 'AssertionError' "$temp/reject"
grep -q 'len(result) == budget - book.units' "$temp/reject"
echo "One counter, five rounds and both isolated races passed. Three separate mutations rejected."
sha256sum --quiet -c trace.sha256
python3 -IB replay.py
