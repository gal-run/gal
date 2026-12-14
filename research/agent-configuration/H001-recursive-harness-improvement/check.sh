#!/bin/bash
# Standard-library replay, plus the Lean toolchain. M20 must be in the adjacent directory.
set -euo pipefail
cd "$(dirname "$0")"
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
python3 -I -B study/reading.py > "$scratch/reading"
diff -u data/reading-20261214.md "$scratch/reading"
python3 -I -B study/tests.py
python3 -I -B study/audit.py
python3 -I -B study/routes.py > "$scratch/routes"
diff -u data/routes-20261214.json "$scratch/routes"
python3 -I -B study/vocabulary.py > "$scratch/vocabulary"
diff -u data/vocabulary-20261214.json "$scratch/vocabulary"
python3 -I -B study/interruption.py > "$scratch/interruption"
diff -u data/interruption-20261214.json "$scratch/interruption"
python3 -I -B study/search.py --verify
python3 -I -B study/evaluate.py > "$scratch/results"
diff -u data/results-20261214.json "$scratch/results"
python3 -I -B study/controls.py score > "$scratch/controls"
diff -u data/sensitivity-20261214.json "$scratch/controls"
python3 -I -B study/history.py score > "$scratch/history"
diff -u data/history-20261214.json "$scratch/history"
python3 -I -B study/check_law.py
python3 -I -B study/expectation.py > "$scratch/expectation"
diff -u data/expectation-20261214.json "$scratch/expectation"
python3 -I -B formal/check.py > "$scratch/proofs"
diff -u data/proofs-20261214.txt "$scratch/proofs"
echo 'M21, M22, M23 and M26 checks passed.'
