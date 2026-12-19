#!/bin/bash
# Recheck the H003 record: the proofs and their mutations, the reference tests and their negative controls.
# The measurements need a clone of the code monorepo and the memory transport; run study/measure.py as README describes.
set -euo pipefail
cd "$(dirname "$0")"
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
python3 -IB formal/check.py > "$scratch/proofs"
diff -u data/proofs-20261219.txt "$scratch/proofs"
python3 -IB reference/tests.py > "$scratch/tests"
diff -u data/tests-20261219.txt "$scratch/tests"
echo "Recorded proofs and tests agree."
