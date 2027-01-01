#!/bin/sh
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
printf '%s  PROTOCOL.md\n' '6d42e168c1d7d5bfc30efe1c997ee929f17058d0714b0f91f9c0237de042eb99' | sha256sum -c -
lean -j 1 -DwarningAsError=true Rights.lean > "$tmp/proofs"
grep 'axioms' "$tmp/proofs"
python3 -IBS experiment004.py "$tmp/proofs"
python3 -IBS test_quotas.py
cp test_quotas.py "$tmp/"
sed 's/for f in responses) <= capacity/for f in responses[:1]) <= capacity/' quotas.py > "$tmp/quotas.py"
if python3 -IBS "$tmp/test_quotas.py" Rights.test_last_place > "$tmp/peer" 2>&1
then exit 1
fi
grep 'AssertionError: .*forgot the simultaneous peer' "$tmp/peer"
sed 's/sum(quotas) > capacity/sum(quotas) > capacity+1/' quotas.py > "$tmp/quotas.py"
if python3 -IBS "$tmp/test_quotas.py" Rights.test_refuse_duplicates > "$tmp/duplicate" 2>&1
then exit 1
fi
grep 'AssertionError: ValueError not raised' "$tmp/duplicate"
