#!/bin/bash
# Recheck the G001 record: proofs and mutations, reference tests and negative controls, the compiled replay.
# The Codex drift study and the lexical replay need a host and a guard script; run them as documented in README.
set -euo pipefail
cd "$(dirname "$0")"
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
python3 -IB formal/check.py > "$scratch/proofs"
diff -u data/proofs-20261219.txt "$scratch/proofs"
python3 -IB reference/tests.py > "$scratch/tests"
diff -u data/tests-20261219.txt "$scratch/tests"
python3 -IB study/replay.py > "$scratch/replay"
diff -u data/replay-compiled-20261219.json "$scratch/replay"
echo "Recorded proofs, tests and replay agree."
