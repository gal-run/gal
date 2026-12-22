#!/bin/bash
# Recheck the 004 record: the proofs and their mutations, the reference tests and their mutations, the study scripts' tests.
# The measurements need a bare clone of torvalds/linux and a seat that can read GAL VC; run the scripts in study/ as README describes.
set -euo pipefail
cd "$(dirname "$0")"
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
python3 -IB formal/check.py > "$scratch/proofs"
diff -u data/proofs-20261220.txt "$scratch/proofs"
python3 -IB reference/tests.py > "$scratch/tests"
diff -u data/tests-20261220.txt "$scratch/tests"
for t in study/test_*.py paper/test_make_numbers.py; do
  python3 -IB "$t" > /dev/null 2>&1 || { echo "FAILED: $t" >&2; exit 1; }
done
python3 -IB paper/make_numbers.py data "$scratch" > /dev/null
cmp -s "$scratch/tables.tex" paper/tables.tex && cmp -s "$scratch/numbers.tex" paper/numbers.tex || { echo "FAILED: the paper's tables and numbers are not current" >&2; exit 1; }
echo "Recorded proofs and tests agree; every script's tests pass; the paper's tables and numbers are current."
