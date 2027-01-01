#!/bin/sh
set -eu
cd "$(dirname "$0")"
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
export GOTOOLCHAIN=local CGO_ENABLED=0 GOPROXY=off GO111MODULE=off
printf '%s  PROTOCOL.md\n' '41e9726f9f0c9d5cdcea9d9145dc27e645b382e47ede9ecfb254a4477a2399f9' | sha256sum -c -
python3 -IBS audit.py
go build -trimpath -buildvcs=false -o "$out/go-kernel" kernel.go
g++ -O3 -std=c++17 -Wall -Wextra -Werror kernel.cc -o "$out/cpp-kernel"
python3 -IBS measure.py check "$out/go-kernel"
python3 -IBS measure.py check "$out/cpp-kernel"
python3 -IBS measure.py check python3 -IBS kernel.py
python3 -IBS measure.py report data/trials-20270101.csv > "$out/report"
cmp "$out/report" data/timings-20270101.json
sed 's/ || s > limit.s//' kernel.go > "$out/omit.go"
go build -trimpath -buildvcs=false -o "$out/omit" "$out/omit.go"
if python3 -IBS measure.py check "$out/omit" > "$out/failure" 2>&1
then exit 1
fi
grep -Fx 'ValueError: count differs from checked study' "$out/failure"
echo "Omitting the shared constraint failed the intended comparison."
