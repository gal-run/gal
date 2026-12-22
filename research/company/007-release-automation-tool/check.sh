#!/bin/bash
# Recheck study 007: the verdicts from the captured requests, the tests that must fail on changed evidence, and the paper's numbers.
set -euo pipefail
cd "$(dirname "$0")"
scratch=$(mktemp -d); trap 'rm -rf -- "$scratch"' EXIT
python3 -IB verdicts.py data --tex "$scratch/numbers.tex" > "$scratch/verdicts.json"
diff -u data/verdicts-20261222.json "$scratch/verdicts.json"
cmp -s "$scratch/numbers.tex" paper/numbers.tex || { echo "FAILED: the paper's numbers are not current" >&2; exit 1; }
python3 -IB test_verdicts.py 2> "$scratch/tests" || { cat "$scratch/tests" >&2; exit 1; }
echo "Verdicts, tests and the paper's numbers agree."
