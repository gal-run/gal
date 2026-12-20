#!/bin/bash
# Study 005: run every test, then, when the measurements are present, recompute the verdicts from them and compare with the recorded ones.
#   bash check.sh            (Python 3 only; no network; the clones are not needed, the per-project data are in data/)
#   bash check.sh mutants    also break each measurement script on purpose and require a test to fail (about three minutes)
set -euo pipefail
cd "$(dirname "$0")"
for t in study/test_*.py; do
  echo "== $t"
  python3 -I "$t"
done
if [ -f data/projects-20261220.json ] && [ -f data/results-20261220.json ]; then
  echo "== verdicts from the recorded measurements"
  tmp="$(mktemp)"
  python3 -I study/analyse.py data/projects-20261220.json "$tmp"
  if cmp -s "$tmp" data/results-20261220.json; then echo "the recomputed verdicts equal data/results-20261220.json"; else echo "DIFFERENT from data/results-20261220.json"; rm -f "$tmp"; exit 1; fi
  rm -f "$tmp"
fi
if [ -f paper/tables.tex ]; then
  echo "== the paper's tables and numbers equal what the data give"
  python3 -I paper/test_make_tables.py
  tmp="$(mktemp -d)"
  python3 -I paper/make_tables.py data "$tmp" > /dev/null
  cmp -s "$tmp/tables.tex" paper/tables.tex && cmp -s "$tmp/numbers.tex" paper/numbers.tex && echo "paper/tables.tex and paper/numbers.tex are current" || { echo "paper tables are out of date"; rm -rf "$tmp"; exit 1; }
  rm -rf "$tmp"
fi
if [ "${1:-}" = "mutants" ]; then
  for m in study/mutants/mutate_*.py; do
    echo "== $m"
    python3 -I "$m" | tail -1
  done
fi
echo "ok"
