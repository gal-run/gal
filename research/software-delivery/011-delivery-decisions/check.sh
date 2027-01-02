#!/bin/sh
set -eu
cd "$(dirname "$0")"
out=$(mktemp)
trap 'rm -f "$out"' EXIT
lean -DwarningAsError=true Spec.lean >"$out"
test "$(grep -c "^'Delivery[.]" "$out")" = 9
if grep "^'Delivery[.]" "$out" | grep -Ev '(does not depend on any axioms|depends on axioms: \[propext(, Quot.sound)?\])$'; then exit 1; fi
test "$(grep -c '^[a-z]' "$out")" = 72
grep '^[a-z]' "$out"
