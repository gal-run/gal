#!/bin/sh
# Go and Lean run locally. The isolated faults touch only temporary copies.
set -eu
cd "$(dirname "$0")"
export GOTOOLCHAIN=local GOENV=off GOWORK=off GOPROXY=off GOFLAGS= GOSUMDB=off
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
test "$(go env GOVERSION)" = go1.26.12
lean --version | grep -F 'version 4.36.0,'
test -z "$(gofmt -l .)"
go vet ./...
for f in formal/Team.lean formal/Wave.lean formal/Division.lean; do
    lean -DwarningAsError=true "$f" >>"$tmp/out"
done
# Accept only the standard foundations and require all 24 reports.
awk '/^\047/ {
    print
    sub(/^.*depends on axioms: /,"")
    if ($0 !~ /does not depend on any axioms$/) {
        gsub(/propext|Classical[.]choice|Quot[.]sound|[][ ,]/,"")
        if ($0!="") exit 1
    }
    n++
    next
}
{print > cases}
END {if (n!=24) exit 1}' cases="$tmp/cases" "$tmp/out"
export TEAMS_CASES="$tmp/cases"
go test -v -race -count=1 -timeout=90s ./...
go test -race -count=20 -run 'TestConcurrent|TestCompetingAnswers' .
mutate(){
    file=$1 pattern=$2 name=$3 reason=$4
    out="$tmp/$name"
    mkdir "$out"
    cp go.mod ./*.go "$out"
    chmod u+w "$out/$file"
    sed "$pattern" "$file" >"$out/$file"
    if cmp -s "$out/$file" "$file"; then echo "no mutation for $name" >&2; exit 1; fi
    if (cd "$out" && go test -count=1 -timeout=60s -run "^$name$" .) >"$tmp/log" 2>&1; then
        echo "$name survived its fault" >&2
        exit 1
    fi
    grep -Fq -- "--- FAIL: $name " "$tmp/log" && grep -Fq "$reason" "$tmp/log" ||
        { cat "$tmp/log" >&2; exit 1; }
    echo "$name caught $reason"
}
mutate teams.go 's/pending >= threshold/pending > threshold/' TestLean 'Lean mismatch slots'
mutate teams.go 's/delete(q.busy, h.owner)/\/\/ deliberate slot leak/' TestConversation 'waiting held a worker'
mutate teams.go 's/q.balance -= j.task.Cost/q.balance -= 0/' TestBudget 'wrong debit'
mutate teams.go 's/j.state != Ready || //' TestConcurrent 'competing claims broke exclusivity'
mutate teams.go 's/q.busy\[worker\] != nil || //' TestAdmission 'worker got two tasks'
mutate decision.go 's/j.state = Refused/j.state = Ready/' TestRefusal 'refusal released work'
mutate decision.go 's/if d.ID != id {/if id == "" {/' TestAudience 'old audience accepted'
mutate decision.go 's/delete(q.pending, key)/q.pending[key] = d/' TestCompetingAnswers 'competing answers had inconsistent effects'
