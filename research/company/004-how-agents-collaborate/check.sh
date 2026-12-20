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
for t in study/test_measure_kernel.py study/test_measure_galvc.py study/test_inventory_channels.py; do
  python3 -IB "$t" > /dev/null 2>&1 || { echo "FAILED: $t" >&2; exit 1; }
done
echo "Recorded proofs and tests agree; the study scripts' tests pass."
