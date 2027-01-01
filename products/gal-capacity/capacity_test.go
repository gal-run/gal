package capacity

import (
	"bytes"
	"encoding/json"
	"fmt"
	"math"
	"os"
	"reflect"
	"testing"
)

var ref = Reference{"demo", 7, 10}

func sample(t testing.TB) object {
	t.Helper()
	data, err := os.ReadFile("examples/shared.json")
	if err != nil {
		t.Fatal(err)
	}
	m := object{}
	if err := json.Unmarshal(data, &m); err != nil {
		t.Fatal(err)
	}
	return m
}
func raw(t testing.TB, m object) []byte {
	t.Helper()
	data, err := json.Marshal(m)
	if err != nil {
		t.Fatal(err)
	}
	return data
}
func run(t testing.TB, m object) Reply { t.Helper(); return Evaluate(raw(t, m), ref) }
func refuseOnly(t testing.TB, r Reply, want string) {
	t.Helper()
	if r.Reason != want || r.Binding || r.Comparison != nil || r.Status == "exact" {
		t.Fatalf("wanted refusal %s, got %+v", want, r)
	}
}
func exact(t testing.TB, r Reply, f, a, u int) {
	t.Helper()
	if r.Binding || r.Status != "exact" || r.Comparison == nil || r.Fixed.Count != f || r.Adaptive != a || r.Possible != u {
		t.Fatalf("expected counts %d/%d/%d, got %+v", f, a, u, r)
	}
}

func TestMixed(t *testing.T) {
	m := sample(t)
	r := run(t, m)
	exact(t, r, 2, 2, 2)
	if !reflect.DeepEqual(r.Fixed.Placements, map[string]string{"local": "A", "other": "B"}) ||
		!reflect.DeepEqual(r.Fixed.Debit, map[string]int64{"A.cpu": 1, "B.cpu": 1, "shared.io": 1}) {
		t.Fatal("wrong witness")
	}
	r.States["first"].Placements["local"] = "changed"
	if r.Fixed.Placements["local"] != "A" {
		t.Fatal("aliased result")
	}
	m["capacity"].(object)["A.cpu"] = 9
	exact(t, run(t, m), 2, 2, 2)
	m["capacity"].(object)["shared.io"] = 3
	exact(t, run(t, m), 3, 3, 3)
}
func TestPending(t *testing.T) {
	m := sample(t)
	m["claims"].(object)["closing"] = object{"shared.io": 1}
	exact(t, run(t, m), 1, 1, 1)
	m["claims"].(object)["another"] = object{"shared.io": 1}
	refuseOnly(t, run(t, m), "baseline_overcommitted")
}
func TestInterval(t *testing.T) {
	data := raw(t, sample(t))
	for _, tick := range []int64{9, 12, 13} {
		refuseOnly(t, Evaluate(data, Reference{"demo", 7, tick}), "outside_interval")
	}
	for _, tick := range []int64{10, 11} {
		exact(t, Evaluate(data, Reference{"demo", 7, tick}), 2, 2, 2)
	}
	refuseOnly(t, Evaluate(data, Reference{"demo", 8, 10}), "stale_version")
	refuseOnly(t, Evaluate(data, Reference{"old", 7, 10}), "stale_version")
	for key, v := range map[string]int{"covered_until": 17, "return_by": 11} {
		m := sample(t)
		m[key] = v
		refuseOnly(t, run(t, m), "short_protection")
	}
}
func TestCoverage(t *testing.T) {
	for key := range sample(t) {
		m := sample(t)
		delete(m, key)
		refuseOnly(t, run(t, m), "missing_fields")
	}
	m := sample(t)
	m["complete"] = false
	refuseOnly(t, run(t, m), "incomplete")
	m = sample(t)
	delete(m["protected"].(object)["first"].(object), "A.cpu")
	refuseOnly(t, run(t, m), "missing_resource")
	m = sample(t)
	m["protected"] = object{}
	refuseOnly(t, run(t, m), "no_states")
	m = sample(t)
	m["capacity"] = object{}
	refuseOnly(t, run(t, m), "no_resources")
}
func TestDuplicate(t *testing.T) {
	doc := raw(t, sample(t))
	doubled := bytes.Replace(doc, []byte(`"flex":`), []byte(`"fl\u0065x":{},"flex":`), 1)
	refuseOnly(t, Evaluate(doubled, ref), invalid)
	m := sample(t)
	m["claims"].(object)["flex"] = object{"B.cpu": 1}
	refuseOnly(t, run(t, m), invalid)
}
func TestMalformed(t *testing.T) {
	for _, bad := range []string{"", "1", "{}", "[]", "null", "{", "\xff", "\x00", "[[]]", " "} {
		if Evaluate([]byte(bad), ref).Comparison != nil {
			t.Fatal("malformed result")
		}
	}
	data := raw(t, sample(t))
	refuseOnly(t, Evaluate(append(data, []byte("{}")...), ref), invalid)
	for _, bad := range []any{true, nil, -1, 1.25, "3", uint64(1) << 63, []int{1}, object{}} {
		m := sample(t)
		m["capacity"].(object)["A.cpu"] = bad
		refuseOnly(t, run(t, m), invalid)
	}
	for _, v := range []object{{}, {"A.cpu": 0}, {"other": 1}} {
		m := sample(t)
		m["requests"] = object{"one": object{"choice": v}}
		refuseOnly(t, run(t, m), invalid)
	}
}
func TestBoundary(t *testing.T) {
	m := sample(t)
	m["capacity"] = object{"x": math.MaxInt64}
	m["claims"] = object{}
	m["protected"] = object{"here": object{"x": 0}}
	m["requests"] = object{"a": object{"large": object{"x": math.MaxInt64}}, "b": object{"small": object{"x": 1}}}
	exact(t, run(t, m), 1, 1, 1)
	m["claims"] = object{"earlier": object{"x": math.MaxInt64}, "late": object{"x": 1}}
	refuseOnly(t, run(t, m), "baseline_overcommitted")
	m["claims"] = object{}
	m["requests"] = object{}
	exact(t, run(t, m), 0, 0, 0)
	m["requests"] = object{"blocked": object{}}
	r := run(t, m)
	exact(t, r, 0, 0, 0)
	if r.Ready != 1 {
		t.Fatal("missing ready request")
	}
}
func TestRetainLarger(t *testing.T) {
	m := sample(t)
	m["capacity"] = object{"x": 2}
	m["claims"] = object{}
	m["protected"] = object{"here": object{"x": 0}}
	m["requests"] = object{"a": object{"one": object{"x": 2}}, "b": object{"one": object{"x": 1}}, "c": object{"one": object{"x": 1}}}
	exact(t, run(t, m), 2, 2, 2)
}

func swap(t testing.TB, n int) object {
	m := sample(t)
	m["capacity"] = object{"a": n, "b": n}
	m["protected"] = object{"left": object{"a": 0, "b": n}, "right": object{"a": n, "b": 0}}
	m["claims"] = object{}
	jobs := object{}
	for i := 0; i < n; i++ {
		jobs[fmt.Sprint(i)] = object{"left": object{"a": 1}, "right": object{"b": 1}}
	}
	m["requests"] = jobs
	return m
}
func TestOppositeSites(t *testing.T) {
	for _, n := range []int{1, 2, 10, 40} {
		exact(t, run(t, swap(t, n)), 0, n, n)
	}
	m := swap(t, 40)
	m["protected"] = object{"known": object{"a": 20, "b": 20}}
	exact(t, run(t, m), 40, 40, 40)
}
func TestSearchStops(t *testing.T) {
	refuseOnly(t, Evaluate(make([]byte, MaxBytes+1), ref), limited)
	refuseOnly(t, run(t, swap(t, 129)), limited)
	m := swap(t, 100)
	m["protected"] = object{"many": object{"a": 0, "b": 0}}
	result := run(t, m)
	exact(t, result, 100, 100, 100)
	if len(result.Fixed.Placements) != 100 || result.Fixed.Debit["a"]+result.Fixed.Debit["b"] != 100 {
		t.Fatal("missing flexible assignments")
	}
	m = swap(t, 15)
	m["capacity"] = object{"x": 32767}
	m["protected"] = object{"width": object{"x": 0}}
	for i := 0; i < 15; i++ {
		m["requests"].(object)[fmt.Sprint(i)] = object{"only": object{"x": 1 << i}}
	}
	result = run(t, m)
	exact(t, result, 15, 15, 15)
	if len(result.Fixed.Placements) != 15 || result.Fixed.Debit["x"] != 32767 {
		t.Fatal("missing power assignments")
	}
	m["requests"].(object)["z"] = object{"all": object{"x": 32767}}
	refuseOnly(t, run(t, m), limited)
	refuseOnly(t, run(t, expensive(t)), limited)
}
func TestAxes(t *testing.T) {
	for _, n := range []int{1, 4, 5, 8, 9, 16, 17, 32, 33} {
		m := sample(t)
		caps, p := object{}, object{}
		last := ""
		for i := 0; i < n; i++ {
			last = fmt.Sprintf("axis%02d", i)
			caps[last] = 2
			p[last] = 1
		}
		m["capacity"] = caps
		m["protected"] = object{"now": p}
		m["claims"] = object{}
		m["requests"] = object{"x": object{"p": object{last: 1}}, "y": object{"q": object{last: 1}}}
		r := run(t, m)
		if n > 32 {
			refuseOnly(t, r, limited)
			continue
		}
		exact(t, r, 1, 1, 1)
		if r.Fixed.Debit[last] != 1 || len(r.Minimum) != n {
			t.Fatal("last axis lost")
		}
	}
}

func TestRepeat(t *testing.T) {
	data := raw(t, sample(t))
	expected := Evaluate(data, ref)
	for i := 0; i < 25; i++ {
		if !reflect.DeepEqual(Evaluate(data, ref), expected) {
			t.Fatal("unstable tie")
		}
	}
}
