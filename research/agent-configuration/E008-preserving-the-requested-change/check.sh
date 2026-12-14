#!/bin/bash
# Recompute using the public logs. Pass a source-cache directory to repeat real Git pushes.
set -euo pipefail
cd "$(dirname "$0")"
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
python3 -I -B study/sites.py > "$scratch/sites"
diff -u data/sites-20261214.md "$scratch/sites"
python3 -I -B study/probes.py > "$scratch/probes"
diff -u data/probes-20261214.json "$scratch/probes"
python3 -I -B study/identify.py > "$scratch/identification"
diff -u data/identification-20261214.json "$scratch/identification"
python3 -I -B study/analyze.py > "$scratch/results"
diff -u data/results-20261214.json "$scratch/results"
python3 -I -B formal/check.py > "$scratch/proofs"
diff -u data/proofs-20261214.txt "$scratch/proofs"
if [ "$#" -ge 1 ]; then
  python3 -I -B study/tasks.py "$1" --download
  python3 -I -B study/tests.py "$1"
  python3 -I -B study/replay.py "$1" "$scratch/git" --compare --workers 4
else
  python3 -I -B study/tests.py
fi
echo 'M20 checks passed.'
