#!/bin/sh
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
printf '%s  PROTOCOL.md\n' '9ad76c224c016cffe29fc40d2621d0b5bf4fa46b2a759a0a6959625aa5b94acc' | sha256sum -c -
lean -j 1 -DwarningAsError=true -o "$tmp/Decision.olean" Decision.lean > "$tmp/proofs"
cat "$tmp/proofs"
LEAN_PATH="$tmp" lean -j 1 -DwarningAsError=true --run Oracle.lean > "$tmp/oracle.csv"
python3 -IBS enumerate_cases.py "$tmp/proofs" "$tmp/oracle.csv"
sed 's/tuple(map(min, left, right))/tuple(map(max, left, right))/' enumerate_cases.py > "$tmp/bad.py"
if python3 -IBS "$tmp/bad.py" "$tmp/proofs" "$tmp/oracle.csv" "$tmp/invalid" > "$tmp/test" 2>&1
then exit 1
fi
grep -Fx 'ValueError: reduction failed' "$tmp/test"
echo 'The optimistic substitution failed at its intended assertion.'
