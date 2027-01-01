#!/bin/sh
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
printf '%s  PROTOCOL.md\n' 'a74497b37b747245346c76be31b8d22d2a10f2165e9d4ec85c13244b90324988' | sha256sum -c -
lean -j 1 -DwarningAsError=true -o "$tmp/Windows.olean" Windows.lean > "$tmp/proofs"
cat "$tmp/proofs"
python3 -IBS - "$tmp/proofs" <<'PY'
import re, sys
names = {"threshold","necessary","construct","maximum","complement","dualMass","pooled"}
for line in open(sys.argv[1]):
    match = re.fullmatch(r"'Windows\.(\w+)' depends on axioms: \[([^]]+)\]\n", line)
    if not match or set(match[2].split(", ")) - {"propext","Classical.choice","Quot.sound"}:
        raise SystemExit("unexpected proof output")
    names.remove(match[1])
if names:
    raise SystemExit("missing axiom report")
PY
LEAN_PATH="$tmp" lean -j 1 -DwarningAsError=true --run Oracle.lean > "$tmp/reference.csv"
python3 -IBS experiment.py "$tmp/reference.csv"
python3 -IBS test_bounds.py
cp test_bounds.py "$tmp/"
sed 's/min(r.high, r.cap\*k)/r.high/' bounds.py > "$tmp/bounds.py"
if python3 -IBS "$tmp/test_bounds.py" Audit.test_parallel_cap > "$tmp/cap" 2>&1
then exit 1
fi
grep 'one source cannot serve two simultaneous units' "$tmp/cap" | grep ' : '
sed 's/capacity-threshold+1/capacity-threshold/' bounds.py > "$tmp/bounds.py"
if python3 -IBS "$tmp/test_bounds.py" Audit.test_equality > "$tmp/equality" 2>&1
then exit 1
fi
grep 'exact threshold belongs to hits' "$tmp/equality" | grep ' : '
echo "Both mutations failed at their intended assertions."
