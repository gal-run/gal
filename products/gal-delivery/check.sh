#!/bin/sh
# Test the release in place and apply isolated faults in new temporary copies.
set -eu
cd "$(dirname "$0")"
export GOTOOLCHAIN=local GOENV=off GOWORK=off GOPROXY=off GOFLAGS= GOSUMDB=off
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
test "$(go env GOVERSION)" = go1.26.12
test -z "$(gofmt -l .)"
go vet ./...
go test -race -count=1 -timeout=60s ./...
case "${1:-}" in
    '') ;;
    *) sh "$1/check.sh" > "$tmp/oracle"
       cmp testdata/decisions.txt "$tmp/oracle" ;;
esac
mutate(){
    file=$1
    pattern=$2
    testname=$3
    reason=$4
    out="$tmp/$testname"
    mkdir "$out"
    cp -R go.mod ./*.go examples testdata "$out"
    chmod -R u+rwX "$out"
    sed "$pattern" "$file" >"$out/$file"
    if cmp -s "$out/$file" "$file"; then echo "no mutation in $testname" >&2; exit 1; fi
    if (cd "$out" && go test -count=1 -timeout=30s -run "^$testname$" .) >"$tmp/log" 2>&1; then
        echo "$testname survived its fault" >&2
        exit 1
    fi
    grep -Fq -- "--- FAIL: $testname " "$tmp/log" && grep -Fq "$reason" "$tmp/log" || { cat "$tmp/log" >&2;exit 1; }
    echo "$testname caught $reason"
}
mutate delivery.go 's/o.Scope == "protected"/false/' TestLean 'oracle mismatch'
mutate delivery.go 's/case !o.Capacity:/case false:/' TestStops 'stop ignored insufficient-capacity'
mutate delivery.go 's/if o.Health == "bad"/if false/' TestRoutes 'wrong route'
mutate delivery.go 's/if plan.ID != expected/if false/g' TestChanges 'stale proposal reached writer'
mutate delivery.go 's/if plan.Action == "retire"/if false/' TestRetirement 'retirement was dispatched'
mutate delivery.go 's/if plan.Outcome == "reconcile"/if false/' TestLostReply 'retry despite uncertainty'
mutate input.go 's/ || seen\[key\] {/ {/' TestDocuments 'ambiguous policy accepted'
