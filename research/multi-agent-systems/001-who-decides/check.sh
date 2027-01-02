#!/bin/sh
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -f "$tmp/proof" "$tmp/table" && rmdir "$tmp"' EXIT
lean --version
lean -DwarningAsError=true Capacity.lean > "$tmp/proof"
cat "$tmp/proof"
python3 -IB study.py > "$tmp/table"
cmp "$tmp/table" data/2027-01-01.csv
python3 -IB verify.py "$tmp/proof"
