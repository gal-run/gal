package capacity

import (
	"encoding/csv"
	"fmt"
	"math/rand/v2"
	"os"
	"strconv"
	"testing"
)

type triple [3]int

var labels = [3]string{"A", "B", "service"}

func sparse(cost triple) object {
	v := object{}
	for i, n := range cost {
		if n != 0 {
			v[labels[i]] = n
		}
	}
	return v
}
func fromIndex(n int) triple { return triple{n / 9, (n / 3) % 3, n % 3} }

func document(t testing.TB, menu [][]triple, rooms map[string]triple) object {
	m := sample(t)
	jobs, states := object{}, object{}
	supply := object{}
	for _, axis := range labels {
		supply[axis] = 40
	}
	for id, choices := range menu {
		opts := object{}
		for i, cost := range choices {
			opts[fmt.Sprint(i)] = sparse(cost)
		}
		jobs[fmt.Sprint(id)] = opts
	}
	for key, room := range rooms {
		p := object{}
		for i, k := range labels {
			p[k] = 40 - room[i]
		}
		states[key] = p
	}
	m["claims"], m["capacity"], m["protected"], m["requests"] = object{}, supply, states, jobs
	return m
}
func menuFor(name string) [][]triple {
	a, b := triple{1, 0, 1}, triple{0, 1, 1}
	switch name {
	case "flexible":
		return [][]triple{{a, b}, {a, b}}
	case "pinned":
		return [][]triple{{a}, {b}}
	default:
		return [][]triple{{a, {0, 2, 1}}, {{1, 0, 0}}, {b}}
	}
}
func witness(t *testing.T, menu [][]triple, plan Plan, room triple) {
	t.Helper()
	if len(plan.Placements) != plan.Count {
		t.Fatal("missing assignment")
	}
	var use triple
	for req, choice := range plan.Placements {
		j, e := strconv.Atoi(req)
		k, f := strconv.Atoi(choice)
		if e != nil || f != nil || j < 0 || j >= len(menu) || k < 0 || k >= len(menu[j]) {
			t.Fatal("nonexistent placement")
		}
		for i, v := range menu[j][k] {
			use[i] += v
		}
	}
	for i, k := range labels {
		amount, ok := plan.Debit[k]
		if !ok || int64(use[i]) != amount || use[i] > room[i] {
			t.Fatal("infeasible assignment")
		}
	}
}

func TestStudy(t *testing.T) {
	path := os.Getenv("CAPACITY_ORACLE")
	if path == "" {
		t.Skip("supply the independent study 005 CSV for the full comparison")
	}
	file, err := os.Open(path)
	if err != nil {
		t.Fatal(err)
	}
	defer file.Close()
	lines, err := csv.NewReader(file).ReadAll()
	if err != nil || len(lines) != 1135 {
		t.Fatal("incomplete oracle")
	}
	missing := map[string]bool{}
	for _, kind := range []string{"flexible", "pinned", "mixed"} {
		for i := 0; i < 27; i++ {
			for j := i; j < 27; j++ {
				missing[fmt.Sprint(kind, "/", i, "/", j)] = true
			}
		}
	}
	for _, row := range lines[1:] {
		n := func(i int) int {
			v, err := strconv.Atoi(row[i])
			if err != nil {
				t.Fatal(err)
			}
			return v
		}
		id := fmt.Sprint(row[0], "/", n(1), "/", n(2))
		if !missing[id] {
			t.Fatal("missing or duplicate case", id)
		}
		delete(missing, id)
		a, b := fromIndex(n(1)), fromIndex(n(2))
		menu := menuFor(row[0])
		result := run(t, document(t, menu, map[string]triple{"first": a, "second": b}))
		exact(t, result, n(3), n(4), n(5))
		witness(t, menu, result.Fixed, a)
		witness(t, menu, result.Fixed, b)
		witness(t, menu, result.States["first"], a)
		witness(t, menu, result.States["second"], b)
	}
	if len(missing) != 0 {
		t.Fatal("incomplete set")
	}
	t.Log("all 1134 counts and named witnesses match the study constraints")
}

var shapes = []struct {
	name, kind string
	room       triple
	count      int
}{
	{"full", "flexible", triple{20, 20, 40}, 40},
	{"shared", "flexible", triple{20, 20, 39}, 39},
	{"mixed", "mixed", triple{20, 20, 18}, 31},
	{"asymmetric", "mixed", triple{10, 30, 16}, 26},
}

func forty(kind string) [][]triple {
	choices := menuFor(kind)
	jobs := make([][]triple, 40)
	for i := range jobs {
		jobs[i] = choices[i%len(choices)]
	}
	return jobs
}
func TestShapes(t *testing.T) {
	for _, s := range shapes {
		menu := forty(s.kind)
		r := run(t, document(t, menu, map[string]triple{"known": s.room}))
		exact(t, r, s.count, s.count, s.count)
		witness(t, menu, r.Fixed, s.room)
	}
}
func TestGenerated(t *testing.T) {
	r := rand.New(rand.NewPCG(3, 91))
	for trial := 0; trial < 160; trial++ {
		menu := make([][]triple, 5)
		for j := range menu {
			for k := r.IntN(4); k > 0; k-- {
				cost := triple{r.IntN(3), r.IntN(3), r.IntN(3)}
				if cost != (triple{}) {
					menu[j] = append(menu[j], cost)
				}
			}
		}
		rooms := map[string]triple{}
		best := map[string]int{}
		for _, name := range []string{"a", "b", "c"} {
			rooms[name] = triple{r.IntN(7), r.IntN(7), r.IntN(7)}
		}
		common := 0
		var enumerate func(int, int, triple)
		enumerate = func(j, count int, used triple) {
			if j < len(menu) {
				enumerate(j+1, count, used)
				for _, cost := range menu[j] {
					enumerate(j+1, count+1, triple{used[0] + cost[0], used[1] + cost[1], used[2] + cost[2]})
				}
				return
			}
			all := true
			for name, room := range rooms {
				if used[0] <= room[0] && used[1] <= room[1] && used[2] <= room[2] {
					best[name] = max(best[name], count)
				} else {
					all = false
				}
			}
			if all {
				common = max(common, count)
			}
		}
		enumerate(0, 0, triple{})
		got := run(t, document(t, menu, rooms))
		exact(t, got, common, min(best["a"], best["b"], best["c"]), max(best["a"], best["b"], best["c"]))
		for k, room := range rooms {
			if got.States[k].Count != best[k] {
				t.Fatal("wrong optimal state")
			}
			witness(t, menu, got.Fixed, room)
			witness(t, menu, got.States[k], room)
		}
	}
}

func BenchmarkPlanner(b *testing.B) {
	for _, s := range shapes {
		b.Run(s.name, func(b *testing.B) {
			doc := raw(b, document(b, forty(s.kind), map[string]triple{"known": s.room}))
			b.ResetTimer()
			for i := 0; i < b.N; i++ {
				r := Evaluate(doc, ref)
				if r.Status != "exact" || r.Fixed.Count != s.count {
					b.Fatal("changed result")
				}
			}
		})
	}
}
