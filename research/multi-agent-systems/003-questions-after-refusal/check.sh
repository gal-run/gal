#!/bin/sh
set -eu
cd "$(dirname "$0")"
sha256sum --quiet -c plan.sha256
work=$(mktemp -d)
trap 'rm -f "$work"/lean.log "$work"/study.py "$work"/questions.py "$work"/bad.log "$work"/output.json; rmdir "$work"' EXIT
lean -DwarningAsError=true Questions.lean > "$work/lean.log"
grep "^'Questions\." "$work/lean.log"
if grep -q 'sorryAx' "$work/lean.log"; then exit 1; fi
python3 -IB study.py < "$work/lean.log" > "$work/output.json"
cmp results.json "$work/output.json"
cp study.py "$work/"
sed 's/any(p in out for p in parents)/any(p in refused for p in parents)/' questions.py > "$work/questions.py"
if python3 -IB "$work/study.py" < "$work/lean.log" > "$work/bad.log" 2>&1; then exit 1; fi
grep 'AssertionError: transitive follow-up survived a refusal' "$work/bad.log"
echo "Original matched the path model. Direct-only mutation rejected."
