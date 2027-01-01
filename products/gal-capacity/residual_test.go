package capacity

import (
	"encoding/csv"
	"fmt"
	"math"
	"math/rand/v2"
	"os"
	"reflect"
	"strconv"
	"testing"
)

// Independent input generator for the ordered grid from study 007.
func TestGrid(t *testing.T) {
	path := os.Getenv("CAPACITY_GRID")
	if path == "" {
		t.Skip("supply the independent study 007 CSV for all ordered inputs")
	}
	f, err := os.Open(path)
	if err != nil {
		t.Fatal(err)
	}
	defer f.Close()
	table, err := csv.NewReader(f).ReadAll()
	if err != nil || len(table) != 13825 || len(table[0]) != 7 {
		t.Fatal("incomplete ordered grid")
	}
	menus := [][]triple{nil, {{1}}, {{0, 1, 1}}, {{1, 0, 1}, {0, 1, 1}}, {{2}, {0, 2}}, {{0, 0, 1}}}
	// Only the two identity columns and the count determine our expectations.
	base := sample(t)
	base["claims"] = object{}
	base["protected"] = object{"actual": object{"A": 0, "B": 0, "service": 0}}
	for index, row := range table[1:] {
		m, k := index/64, index%64
		if row[0] != strconv.Itoa(m) || row[1] != strconv.Itoa(k) {
			t.Fatal("grid identity", index)
		}
		want, e := strconv.Atoi(row[2])
		if e != nil || want < 0 || want > 3 {
			t.Fatal("grid answer", index)
		}
		choices := [][]triple{menus[m/36], menus[m/6%6], menus[m%6]}
		room := triple{k / 16, k / 4 % 4, k % 4}
		base["capacity"] = object{"A": room[0], "B": room[1], "service": room[2]}
		jobs := object{}
		for j, opts := range choices {
			o := object{}
			for a, c := range opts {
				o[strconv.Itoa(a)] = sparse(c)
			}
			jobs[strconv.Itoa(j)] = o
		}
		base["requests"] = jobs
		r := run(t, base)
		exact(t, r, want, want, want)
		if r.States["actual"].Count != want {
			t.Fatal("wrong state count", index)
		}
		witness(t, choices, r.Fixed, room)
		witness(t, choices, r.States["actual"], room)
	}
	t.Log("all 13824 grid counts and placements agree")
}

func expensive(t testing.TB) object {
	m := sample(t)
	m["capacity"] = object{"a": 32, "b": 32, "c": 32, "d": 32}
	m["claims"] = object{}
	m["protected"] = object{"available": object{"a": 0, "b": 0, "c": 0, "d": 0}}
	jobs := object{}
	for i := 0; i < 128; i++ {
		opts := object{}
		for k := 0; k < 16; k++ {
			opts[fmt.Sprint(k)] = object{string(rune('a' + k%4)): 1}
		}
		jobs[fmt.Sprint(i)] = opts
	}
	m["requests"] = jobs
	return m
}

func paired(t testing.TB, sites []int, shared, states int) object {
	m := sample(t)
	caps, protection, jobs := object{"shared": shared}, object{}, object{}
	for i := 0; i < 20; i++ {
		caps[fmt.Sprintf("host%02d", i)] = 1
	}
	for id, site := range sites {
		jobs[fmt.Sprintf("job%02d", id)] = object{"only": object{fmt.Sprintf("host%02d", site): 1, "shared": 1}}
	}
	for i := 0; i < states; i++ {
		p := object{}
		for name := range caps {
			p[name] = 0
		}
		protection[fmt.Sprintf("s%02d", i)] = p
	}
	m["claims"], m["requests"], m["protected"], m["capacity"] = object{}, jobs, protection, caps
	return m
}

func checkPair(t *testing.T, m object, plan Plan, want int) {
	t.Helper()
	if plan.Count != want || len(plan.Placements) != want || len(plan.Debit) != 21 || plan.Debit["shared"] != int64(want) {
		t.Fatal("pair count or shared debit")
	}
	hosts := map[string]int64{}
	for id, name := range plan.Placements {
		opts, ok := m["requests"].(object)[id].(object)
		if !ok || name != "only" {
			t.Fatal("renamed request")
		}
		for axis := range opts[name].(object) {
			if axis != "shared" {
				hosts[axis]++
			}
		}
	}
	for axis := range m["capacity"].(object) {
		if axis == "shared" {
			continue
		}
		used, ok := plan.Debit[axis]
		if !ok || hosts[axis] > 1 || used != hosts[axis] {
			t.Fatal("host debit", axis)
		}
	}
}

func TestPlacementOrders(t *testing.T) {
	g := rand.New(rand.NewPCG(7, 19))
	for i := -2; i < 256; i++ {
		sites := make([]int, 40)
		for j := range sites {
			sites[j] = j / 2
			if i == -1 {
				sites[j] = j % 20
			}
		}
		budgets := []int{0, 1, 10, 19, 20, 40}
		states := []int{1, 16}
		if i >= 0 {
			g.Shuffle(len(sites), func(a, b int) { sites[a], sites[b] = sites[b], sites[a] })
			budgets, states = []int{19}, []int{16}
		}
		for _, shared := range budgets {
			for _, n := range states {
				m := paired(t, sites, shared, n)
				r := run(t, m)
				want := min(shared, 20)
				exact(t, r, want, want, want)
				if len(r.States) != n {
					t.Fatal("lost state")
				}
				checkPair(t, m, r.Fixed, want)
				for id := range m["protected"].(object) {
					checkPair(t, m, r.States[id], want)
				}
			}
		}
	}
}

func TestMultipleBudgets(t *testing.T) {
	sites := make([]int, 40)
	for j := range sites {
		sites[j] = j % 20
	}
	m := paired(t, sites, 20, 16)
	for i := 0; i < 16; i++ {
		m["protected"].(object)[fmt.Sprintf("s%02d", i)].(object)["shared"] = i
	}
	r := run(t, m)
	exact(t, r, 5, 5, 20)
	checkPair(t, m, r.Fixed, 5)
	for i := 0; i < 16; i++ {
		checkPair(t, m, r.States[fmt.Sprintf("s%02d", i)], 20-i)
	}
	// The fixed comparison is easy. A later search exhausts the
	// allowance. A partial result would misstate the whole comparison.
	m = expensive(t)
	m["protected"].(object)["blocked"] = object{"a": 32, "b": 32, "c": 32, "d": 32}
	refuseOnly(t, run(t, m), limited)
}

func TestBoundArithmetic(t *testing.T) {
	if boundSum(math.MaxInt64-1, 2) != math.MaxInt64 || boundSum(3, 4) != 7 {
		t.Fatal("unsafe sum")
	}
	m := sample(t)
	m["capacity"] = object{"cpu": math.MaxInt64}
	m["protected"] = object{"today": object{"cpu": 0}}
	m["claims"] = object{}
	m["requests"] = object{"a": object{"only": object{"cpu": math.MaxInt64}}, "b": object{"only": object{"cpu": math.MaxInt64}}, "c": object{"only": object{"cpu": 1}}}
	r := run(t, m)
	exact(t, r, 1, 1, 1)
	b, reason := read(raw(t, m), ref)
	if reason != "" {
		t.Fatal(reason)
	}
	b.prepare()
	if b.future[0][0] != math.MaxInt64 || b.future[1][0] != math.MaxInt64 || certified(b.jobs, b.future, 1, 1) {
		t.Fatal("overflowed width")
	}
	k := clipped([4]int64{3}, &vector{7}, &vector{3}, 1)
	if k[0] != 3 {
		t.Fatal("remaining demand understated")
	}
	// The two requests at each host carry distinct names and the same resources.
	sites := make([]int, 40)
	for i := range sites {
		sites[i] = i % 20
	}
	b, reason = read(raw(t, paired(t, sites, 19, 16)), ref)
	if reason != "" {
		t.Fatal(reason)
	}
	if certified(b.jobs, suffix(b.jobs, 21), 21, 16) {
		t.Fatal("false order bound")
	}
	b.prepare()
	if b.jobs[1].id != "job20" || !certified(b.jobs, b.future, 21, 16) {
		t.Fatal("missed certified order")
	}
	out := run(t, paired(t, sites, 19, 16))
	if !reflect.DeepEqual(out, run(t, paired(t, sites, 19, 16))) {
		t.Fatal("unstable grouping")
	}
}
