#!/bin/sh
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export GOTOOLCHAIN=local CGO_ENABLED=0 GOPROXY=off GO111MODULE=off
echo 'a9dc6a04baf86020276c88d6e7a824006c2a414f1e5ff24c93ab7666a92d8d14  PROTOCOL.md' | sha256sum -c -
lean -j 1 -DwarningAsError=true Residual.lean > "$tmp/proofs"
cat "$tmp/proofs"
awk -F'[][]' 'NF!=3 || $2 !~ /^(propext|Classical.choice|Quot.sound)(, (propext|Classical.choice|Quot.sound))*$/ {exit 1}
END {if (NR!=11) exit 1}' "$tmp/proofs"
lean -j 1 -DwarningAsError=true --run Oracle.lean > "$tmp/oracle"
test -z "$(gofmt -l measure.go)"
go build -buildvcs=false -trimpath -o "$tmp/grid" measure.go
"$tmp/grid" "$tmp/data" < "$tmp/oracle"
for name in scale small; do
    cmp "data/$name-20270101.csv" "$tmp/data/$name-20270101.csv"
done
sed 's/min(key\[k\], future\[i+1\]\[k\])/min(key[k], max(0, future[i+1][k]-1))/' measure.go > "$tmp/fault.go"
go build -buildvcs=false -trimpath -o "$tmp/fault" "$tmp/fault.go"
if "$tmp/fault" "$tmp/bad" < "$tmp/oracle" > "$tmp/error" 2>&1
then exit 1
fi
grep -Fx 'panic: clipped count differs from Lean on 19,21' "$tmp/error"
echo "Underestimating demand failed at the intended comparison."
echo '6493f3a68fb2f5ca2eaf2c708311450461e267151184cd0c96eaa62659a072fc  ORDER.md' | sha256sum -c -
lean -j 1 -DwarningAsError=true Order.lean > "$tmp/order"
cat "$tmp/order"
awk -F'[][]' '/does not depend on any axioms$/ {next}
NF!=3 || $2 !~ /^(propext|Classical.choice|Quot.sound)(, (propext|Classical.choice|Quot.sound))*$/ {exit 1}
END {if (NR!=8) exit 1}' "$tmp/order"
test -z "$(gofmt -l order_test.go)"
export ORDER_CSV="$tmp/data/order-20270101.csv"
go test -count=1 -v measure.go order_test.go
diff -r data "$tmp/data"
cp measure.go "$tmp/"
sed 's/1 + min(before\[i\], after\[i\])/max(1, min(before[i], after[i]))/' order_test.go > "$tmp/order_test.go"
export ORDER_CSV="$tmp/changed.csv"
if go test -count=1 "$tmp/measure.go" "$tmp/order_test.go" > "$tmp/error" 2>&1
then exit 1
fi
grep -F 'false bound' "$tmp/error"
echo "An understated width bound failed at its intended assertion."
