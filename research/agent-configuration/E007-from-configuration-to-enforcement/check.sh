#!/bin/bash
# Recount the evidence. A supplied cache enables full Git re-execution, with hash-pinned GETs on cache miss.
set -euo pipefail
cd "$(dirname "$0")"
tree="$PWD/.."
if [ "$#" -ge 1 ]; then tree=$(realpath "$1"); fi
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
python3 -IB study/verify.py "$tree" > "$scratch/results"
diff -u data/results-20261214.txt "$scratch/results"
python3 -IB study/sensitivity.py "$tree" > "$scratch/sensitivity"
diff -u data/sensitivity-20261214.txt "$scratch/sensitivity"
python3 -IB formal/check.py > "$scratch/proofs"
diff -u data/proofs-20261214.txt "$scratch/proofs"
if [ "$#" -ge 2 ]; then
  python3 -IB study/replay.py "$scratch/git" "$2"
  python3 -IB study/verify.py --compare "$scratch/git"
  python3 -IB study/tests.py "$2"
  python3 -IB study/field.py "$scratch/field.csv" "$2" > "$scratch/field.txt"
  diff -u data/field-20261214.csv "$scratch/field.csv"
else
  python3 -IB study/tests.py
fi
echo "Recorded outcomes and proof checks agree."
