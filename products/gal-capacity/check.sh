#!/bin/sh
set -eu
cd "$(dirname "$0")"
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
export GOTOOLCHAIN=local GOPROXY=off CGO_ENABLED=0 GOWORK=off GOENV=off
if [ "$#" -eq 1 ]; then
    test -s "$1"
    export CAPACITY_ORACLE="$1"
fi
test -z "$(gofmt -l .)"
go vet ./...
export CAPACITY_TEST_EXE="$scratch/gal-capacity"
go build -buildvcs=false -trimpath -o "$CAPACITY_TEST_EXE" ./cmd/gal-capacity
go test -count=1 -v ./...
"$CAPACITY_TEST_EXE" --version
"$CAPACITY_TEST_EXE" --epoch demo --revision 7 --at 10 < examples/shared.json
mkdir "$scratch/changed"
cp ./*.go go.mod "$scratch/changed/"
cp -r examples "$scratch/changed/"
mutate(){
    file=$1 testname=$2 pattern=$3 message=$4
    sed "$pattern" "$file" > "$scratch/changed/$file"
    if cmp -s "$file" "$scratch/changed/$file"; then exit 1; fi
    if (cd "$scratch/changed" && go test -count=1 -run "^$testname\$" .) > "$scratch/failure" 2>&1; then exit 1; fi
    grep -F -- "--- FAIL: $testname" "$scratch/failure"
    grep -F "$message" "$scratch/failure"
    cp "$file" "$scratch/changed/$file"
}
mutate capacity.go TestOppositeSites 's/min(least\[i\], room\[i\])/max(least[i], room[i])/' 'expected counts 0/1/1'
mutate capacity.go TestRetainLarger 's/exists \&\& layer\[slot\].count >= prev.count+1/exists/' 'expected counts 2/2/2'
mutate input.go TestPending 's/free\[i\] -= charge\[i\]/free[i] -= 0/' 'expected counts 1/1/1'
mutate input.go TestDuplicate 's/out\[k\]; exists {/out[k]; exists \&\& false {/' 'wanted refusal invalid_input'
mutate input.go TestInterval 's/ || rev != ref.Revision/ || (rev != ref.Revision \&\& false)/' 'wanted refusal stale_version'
mutate authority_test.go TestReceipt 's/if a.revision != v {/if false {/' 'stale revision reused'
mutate authority_test.go TestReceipt 's/!confirmed || a.active != token/a.active != token/' 'early credit'
echo "All seven mutations failed at the intended assertions."
