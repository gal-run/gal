#!/usr/bin/env bash
# Checks the proofs, the tests of the tests and the tables. Needs Lean 4.36.0 with Mathlib, Python 3.11 or later and Node 24. No model is asked.
set -euo pipefail
cd "$(dirname "$0")"
got=$(lean formal/Tries.lean); if grep -qE 'sorryAx|error|ofReduce' <<< "$got"; then echo "$got"; exit 1; fi; test "$(grep -c 'depends' <<< "$got")" = 7; echo "7 theorems checked"
# A wrong statement has to be refused: that asking anew at the same moment never costs more than the best.
tmp=$(mktemp -d); trap 'rm -rf "${tmp:?}"' EXIT
sed 's/≤ 2 \* min (∑ i ∈ range T, extra i) c + m := by/≤ min (∑ i ∈ range T, extra i) c + m := by/' formal/Tries.lean > "$tmp/Wrong.lean"; ! cmp -s formal/Tries.lean "$tmp/Wrong.lean"; if lean "$tmp/Wrong.lean" > /dev/null 2>&1; then echo "Lean took a wrong statement"; exit 1; fi; echo "a wrong statement is refused"
got=$(lean formal/Surprise.lean); if grep -qE 'sorryAx|error|ofReduce' <<< "$got"; then echo "$got"; exit 1; fi; test "$(grep -c 'depends' <<< "$got")" = 3; echo "3 theorems about surprise checked"
# And this wrong one: that there is always a question less than the agent of today asks.
sed 's/surprises next world guess n past ≤ (stepwise next world n past).2/surprises next world guess n past < (stepwise next world n past).2/' formal/Surprise.lean > "$tmp/Less.lean"; ! cmp -s formal/Surprise.lean "$tmp/Less.lean"; if lean "$tmp/Less.lean" > /dev/null 2>&1; then echo "Lean took a wrong statement"; exit 1; fi; echo "a wrong statement about surprise is refused"
python3 -B study/tests.py
python3 -B study/table.py --check
