#!/usr/bin/env bash
# Checks the proofs, and that the check itself can fail.
set -euo pipefail
cd "$(dirname "$0")/formal"
out=$(lean Possible.lean)
! grep -E "sorry|warning|error" <<<"$out"
grep -oE "propext|Classical.choice|Quot.sound|[A-Za-z.]+Ax\b" <<<"$out" | sort -u | grep -vxE "propext|Classical.choice|Quot.sound" && exit 1
[ "$(grep -c '^#print axioms' Possible.lean)" = "$(grep -cE "^'.*' (depends on|does not depend on)" <<<"$out")" ]
# a tool that forgets what was there before is said to be enough: Lean must refuse
wrong=$(mktemp -d)/Wrong.lean
sed 's/^theorem all_three_are_enough.*/theorem all_three_are_enough {T : Type _} : TellsApart (fun m : Moment T => (m.meant, m.arrived)) answers := by/' Possible.lean > "$wrong"
! cmp -s Possible.lean "$wrong"
if lean "$wrong" > /dev/null 2>&1; then echo "the wrong statement passed"; exit 1; fi
echo "proofs checked: $(grep -c '^theorem' Possible.lean) theorems, no placeholders, no added axioms; the wrong statement was refused"
