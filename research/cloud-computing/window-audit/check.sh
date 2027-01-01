#!/bin/sh
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
lean -j 1 -DwarningAsError=true Interpret.lean > "$tmp/events"
grep 'axioms' "$tmp/events"
python3 -IBS example.py --verify "$tmp/events"
python3 -IBS example.py
mkdir "$tmp/window-audit"
cp example.py "$tmp/window-audit/"
for source in 002-when-can-a-cloud-lend 003-when-can-work-start
do
    mkdir "$tmp/$source"
done
cp ../study.py "$tmp/"
cp ../002-when-can-a-cloud-lend/experiment.py "$tmp/002-when-can-a-cloud-lend/"
cp ../003-when-can-work-start/bounds.py "$tmp/003-when-can-work-start/"
sed 's/if returned is not True:/if returned is True:/' audit.py > "$tmp/window-audit/audit.py"
if python3 -IBS "$tmp/window-audit/example.py" Contract.test_claim > "$tmp/return" 2>&1
then exit 1
fi
grep 'AssertionError: .*unconfirmed return counted' "$tmp/return"
sed 's/ or r.period != period//' audit.py > "$tmp/window-audit/audit.py"
if python3 -IBS "$tmp/window-audit/example.py" Contract.test_clocks_and_units > "$tmp/clock" 2>&1
then exit 1
fi
grep 'AssertionError: .*nonconcurrent reading joined' "$tmp/clock"
