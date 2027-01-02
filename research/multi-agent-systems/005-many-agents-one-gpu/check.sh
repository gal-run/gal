#!/bin/sh
set -eu
cd "$(dirname "$0")"
temp=$(mktemp -d)
trap 'rm -rf "$temp"' EXIT
lean -DwarningAsError=true Silence.lean > "$temp/proof"
grep "^'Silence\." "$temp/proof"
test "$(grep -c "^'Silence\." "$temp/proof")" -eq 9
if grep -Eq "sorryAx|^axiom |^unsafe |admit$" "$temp/proof" Silence.lean; then exit 1; fi
python3 -IB simulate.py --table > "$temp/table" &
table=$!
python3 -IB test_study.py < "$temp/proof"

# broken FILE CHANGE MESSAGE: in a copy, break one guarantee. The tests have to fail, and for this reason.
broken() {
    cp measure.py simulate.py test_study.py "$temp/"
    sed "$2" "$1" > "$temp/$1"
    if cmp -s "$1" "$temp/$1"; then echo "This change found nothing to change: $2"; exit 1; fi
    if python3 -IB "$temp/test_study.py" < "$temp/proof" > "$temp/out" 2>&1; then echo "Nobody noticed: $2"; exit 1; fi
    if ! grep -q "$3" "$temp/out"; then echo "Failed for another reason: $2"; tail -5 "$temp/out"; exit 1; fi
}
broken measure.py 's/if c\["here"\] and/if/' "work of another service counted as this GPU's"
broken measure.py 's/and c\["end"\] <= window\[1\]//' 'a question that was under way at the end counted'
broken simulate.py 's/min(waiting, newcomers - firsts)/min(waiting, newcomers)/' 'the door differs from the proof'
broken simulate.py 's/return min(waiting, floor - running)/return 0/' 'the door differs from the proof'
broken simulate.py 's/share = min(1, processors \/ len(working))/share = 1/' 'are silent for another time than proven'
broken simulate.py 's/patience=1.0/patience=9.0/' 'a door that looks every 5 s'
wait "$table"
cmp "$temp/table" results.csv
python3 -IB figures.py "$temp"
for name in three-runs expected beginnings waves; do cmp "$temp/$name.tex" "../figures/$name.tex"; done
echo "Nine proofs, ten tests, the made-up runs and the supplement's tables passed. Six broken copies were noticed, each for its own reason."
