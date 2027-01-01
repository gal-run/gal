// Follow-up to measure.go. Reuse the frozen search and change its input order.
package main

import (
	"encoding/csv"
	"fmt"
	"math/rand/v2"
	"os"
	"reflect"
	"strconv"
	"testing"
)

type forecast struct {
	peak, tried int
	ok          bool
}

// Small integer experiments. Limit the product before the multiplication.
func predict(jobs menu, states int) forecast {
	f := forecast{1, 0, true}
	var before, after cost
	maxima := make([]cost, len(jobs))
	for j, opts := range jobs {
		for _, v := range opts {
			for i, d := range v {
				maxima[j][i] = max(maxima[j][i], d)
			}
		}
		for i, d := range maxima[j] {
			after[i] += d
		}
	}
	width := 1
	for j, opts := range jobs {
		f.tried += width * len(opts)
		if f.tried*(states+1) > 250000 {
			return forecast{}
		}
		width = 1
		for i, d := range maxima[j] {
			before[i] += d
			after[i] -= d
			factor := 1 + min(before[i], after[i])
			if factor > 16384/width {
				return forecast{}
			}
			width *= factor
		}
		f.peak = max(f.peak, width)
	}
	return f
}

func choose(jobs menu, states int) (menu, string, forecast) {
	if f := predict(jobs, states); f.ok {
		return jobs, "given", f
	}
	var keys []cost
	groups := map[cost][]int{}
	for j, opts := range jobs {
		var key cost
		for _, v := range opts {
			for i, d := range v {
				if d > 0 {
					key[i] = 1
				}
			}
		}
		if groups[key] == nil {
			keys = append(keys, key)
		}
		groups[key] = append(groups[key], j)
	}
	var ordered menu
	seen := make([]bool, len(jobs))
	for _, key := range keys {
		for _, j := range groups[key] {
			if seen[j] {
				panic("repeated index")
			}
			seen[j] = true
			ordered = append(ordered, jobs[j])
		}
	}
	if len(ordered) != len(jobs) {
		panic("missing index")
	}
	if f := predict(ordered, states); f.ok {
		return ordered, "grouped", f
	}
	return jobs, "unchecked", forecast{}
}

func TestOrder(t *testing.T) {
	file, err := os.Create(os.Getenv("ORDER_CSV"))
	if err != nil {
		t.Fatal(err)
	}
	fmt.Fprintln(file, "case,states,order,width_bound,work_bound,status,width,work,count")
	n, grouped := 0, 0
	check := func(name string, jobs menu, room cost, states, target int, expect string) {
		t.Helper()
		ordered, label, b := choose(jobs, states)
		r := solve(ordered, room, true)
		if b.ok && (r.status != "exact" || r.tried > b.tried || r.peak > b.peak) {
			t.Fatal("false bound", name)
		}
		if r.status != expect || r.status == "exact" && r.count != target {
			t.Fatal("answer", name, r)
		}
		if label == "grouped" {
			grouped++
		}
		if expect == "exact" && states == 16 && !b.ok {
			t.Fatal("missing guarantee", name)
		}
		if name != "small" {
			fmt.Fprintf(file, "%s,%d,%s,%d,%d,%s,%d,%d,%d\n", name, states, label, b.peak, b.tried, r.status, r.peak, r.tried, r.count)
		}
		n++
	}
	f, err := os.Open("data/small-20270101.csv")
	if err != nil {
		t.Fatal(err)
	}
	rows, err := csv.NewReader(f).ReadAll()
	if err != nil || len(rows) != 13825 {
		t.Fatal("small cases")
	}
	if err := f.Close(); err != nil {
		t.Fatal(err)
	}
	menus := menu{nil, {{1}}, {{0, 1, 1}}, {{1, 0, 1}, {0, 1, 1}}, {{2}, {0, 2}}, {{0, 0, 1}}}
	for _, row := range rows[1:] {
		parse := func(i int) int {
			n, e := strconv.Atoi(row[i])
			if e != nil {
				t.Fatal(e)
			}
			return n
		}
		m, b := parse(0), parse(1)
		jobs := menu{menus[m/36], menus[m/6%6], menus[m%6]}
		check("small", jobs, cost{b / 16, b / 4 % 4, b % 4}, 1, parse(2), "exact")
	}
	pairs := func(rounds bool) (menu, cost) {
		var room cost
		jobs := make(menu, 40)
		for j := range jobs {
			site := j / 2
			if rounds {
				site = j % 20
			}
			c := cost{20: 1}
			c[site], room[site] = 1, 1
			jobs[j] = []cost{c}
		}
		return jobs, room
	}
	for _, states := range []int{1, 16} {
		for _, label := range []string{"adjacent", "rounds"} {
			jobs, room := pairs(label == "rounds")
			for _, s := range []int{0, 1, 10, 19, 20, 40} {
				room[20] = s
				check(fmt.Sprintf("%s-%d", label, s), jobs, room, states, min(20, s), "exact")
			}
		}
	}
	g := rand.New(rand.NewPCG(7, 19))
	for i := 0; i < 256; i++ {
		jobs, room := pairs(false)
		room[20] = 19
		g.Shuffle(len(jobs), func(i, j int) { jobs[i], jobs[j] = jobs[j], jobs[i] })
		check(fmt.Sprintf("shuffle-%03d", i), jobs, room, 16, 19, "exact")
	}
	var width menu
	for i := 0; i < 15; i++ {
		width = append(width, []cost{{1 << i}})
	}
	width = append(width, []cost{{32767}})
	check("width", width, cost{32767}, 1, 15, "width")
	work := make(menu, 128)
	for j := range work {
		for i := 0; i < 16; i++ {
			var c cost
			c[i%4] = 1
			work[j] = append(work[j], c)
		}
	}
	check("work", work, cost{32, 32, 32, 32}, 1, 128, "work")
	if err := file.Close(); err != nil {
		t.Fatal(err)
	}
	t.Log("checked", n, "grouped", grouped)
	if sorted, label, _ := choose(work, 1); label != "unchecked" || !reflect.DeepEqual(sorted, work) {
		t.Fatal("changed fallback")
	}
}
