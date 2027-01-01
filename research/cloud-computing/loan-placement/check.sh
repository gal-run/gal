#!/bin/sh
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
study=002-when-can-a-cloud-lend
cp ../formal/Capacity.lean "../$study/Lending.lean" Place.lean "$tmp/"
(
    cd "$tmp"
    export LEAN_PATH="$tmp"
    lean -DwarningAsError=true -o Capacity.olean Capacity.lean > one.log
    lean -DwarningAsError=true -o Lending.olean Lending.lean > two.log
    lean -DwarningAsError=true Place.lean > place.log
    grep 'axioms' place.log
    test "$(grep -Ec "^'Place\.(boxFit|localLimit|capacity)' depends on axioms: \[propext, Quot.sound\]$" place.log)" = 3
    grep -Fxq "'Place.exampleLimit' does not depend on any axioms" place.log
)
python3 -IB example.py --table "$tmp/place.log" > "$tmp/results"
cmp data/placements-20270101.csv "$tmp/results"
python3 -IB example.py
mkdir -p "$tmp/loan-placement" "$tmp/$study"
cp ../study.py "$tmp/"
cp "../$study/experiment.py" "$tmp/$study/"
sed 's/(8, 6, 4, 1, i)/(8, 6, 4, 1, 1)/' example.py > "$tmp/loan-placement/example.py"
if python3 -IB "$tmp/loan-placement/example.py" Tests.test_colocation > "$tmp/bad.log" 2>&1
then exit 1
fi
grep -q '^AssertionError: Tuples differ:' "$tmp/bad.log"
grep ' : unsafe memory loan$' "$tmp/bad.log"
echo 'All 12 capacities agreed. The incorrect return time failed its test.'
