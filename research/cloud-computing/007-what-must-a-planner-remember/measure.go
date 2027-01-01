// Standalone experiment. No imports from a product or from its tests.
package main

import (
	"bufio"
	"fmt"
	"os"
	"path/filepath"
)

type cost [21]int
type menu [][]cost
type partial struct {
	left  cost
	picks string // Pairs of one-byte request and placement numbers.
}

type result struct {
	status             string
	count, peak, tried int
}

func solve(jobs menu, room cost, clipped bool) result {
	r := result{"exact", -1, 1, 0}
	future := make([]cost, len(jobs)+1)
	for i := len(jobs) - 1; i >= 0; i-- {
		var largest cost
		for _, option := range jobs[i] {
			for k, d := range option {
				largest[k] = max(largest[k], d)
			}
		}
		for k := range room {
			future[i][k] = future[i+1][k] + largest[k]
		}
	}
	layer := []partial{{left: room}}
	for i, options := range jobs {
		if len(options) == 0 {
			continue
		}
		index := make(map[cost]int)
		var next []partial
		insert := func(p partial) bool {
			key := p.left
			if clipped {
				for k := range key {
					key[k] = min(key[k], future[i+1][k])
				}
			}
			if slot, ok := index[key]; ok {
				if len(p.picks) > len(next[slot].picks) {
					next[slot] = p
				}
				return true
			}
			if len(next) == 16384 {
				r.status = "width"
				return false
			}
			index[key] = len(next)
			next = append(next, p)
			r.peak = max(r.peak, len(next))
			return true
		}
		for _, p := range layer {
			if !insert(p) {
				return r
			}
		}
		for _, p := range layer {
		choices:
			for j, x := range options {
				if r.tried == 250000 {
					r.status = "work"
					return r
				}
				r.tried++
				left := p.left
				for k, d := range x {
					left[k] -= d
					if left[k] < 0 {
						continue choices
					}
				}
				if !insert(partial{left, p.picks + string([]byte{byte(i), byte(j)})}) {
					return r
				}
			}
		}
		layer = next
	}
	best := layer[0]
	for _, p := range layer {
		if len(p.picks) > len(best.picks) {
			best = p
		}
	}
	debit := cost{}
	last := -1
	for i := 0; i < len(best.picks); i += 2 {
		j := int(best.picks[i])
		if j <= last {
			panic("request used twice")
		}
		last = j
		for k, d := range jobs[j][best.picks[i+1]] {
			debit[k] += d
		}
	}
	for k, n := range debit {
		if n > room[k] || room[k]-n != best.left[k] {
			panic("wrong witness")
		}
	}
	r.count = len(best.picks) / 2
	return r
}

func save(name string, write func(*bufio.Writer)) {
	f, err := os.Create(filepath.Join(os.Args[1], name+"-20270101.csv"))
	if err != nil {
		panic(err)
	}
	w := bufio.NewWriter(f)
	write(w)
	if err := w.Flush(); err != nil {
		panic(err)
	}
	if err := f.Close(); err != nil {
		panic(err)
	}
}

func small(w *bufio.Writer) {
	menus := menu{nil, {{1}}, {{0, 1, 1}}, {{1, 0, 1}, {0, 1, 1}}, {{2}, {0, 2}}, {{0, 0, 1}}}
	expected := bufio.NewScanner(os.Stdin)
	if !expected.Scan() || expected.Text() != "menu,room,count" {
		panic("no oracle")
	}
	fmt.Fprintln(w, "menu,room,count,full_width,clipped_width,full_work,clipped_work")
	n, narrower, fewer := 0, 0, 0
	for m := 0; m < 216; m++ {
		jobs := menu{menus[m/36], menus[m/6%6], menus[m%6]}
		for b := 0; b < 64; b++ {
			room := cost{b / 16, b / 4 % 4, b % 4}
			x, y := solve(jobs, room, false), solve(jobs, room, true)
			if !expected.Scan() || expected.Text() != fmt.Sprintf("%d,%d,%d", m, b, x.count) {
				panic("full count differs from Lean")
			}
			if x.count != y.count {
				panic(fmt.Sprintf("clipped count differs from Lean on %d,%d", m, b))
			}
			if y.peak > x.peak || y.tried > x.tried {
				panic("extra work")
			}
			if y.peak < x.peak {
				narrower++
			}
			if y.tried < x.tried {
				fewer++
			}
			n++
			fmt.Fprintf(w, "%d,%d,%d,%d,%d,%d,%d\n", m, b, x.count, x.peak, y.peak, x.tried, y.tried)
		}
	}
	if expected.Scan() || expected.Err() != nil {
		panic("oracle length")
	}
	fmt.Println("cases", n, "lower peak", narrower, "fewer extensions", fewer)
}

func large(w *bufio.Writer) {
	fmt.Fprintln(w, "case,optimum,full_status,full_width,full_work,clipped_status,clipped_width,clipped_work")
	gained := 0
	test := func(label string, jobs menu, room cost, target int) {
		x, y := solve(jobs, room, false), solve(jobs, room, true)
		for _, t := range []result{x, y} {
			if t.status == "exact" && t.count != target {
				panic("scale count")
			}
		}
		if x.status == "exact" && y.status != "exact" {
			panic("lost answer")
		}
		if label[:3] == "adj" && x.status != "exact" && y.status == "exact" {
			gained++
		}
		if (label == "width" || label == "work") && y.status != label {
			panic("wrong limit")
		}
		fmt.Fprintf(w, "%s,%d,%s,%d,%d,%s,%d,%d\n", label, target, x.status, x.peak, x.tried, y.status, y.peak, y.tried)
	}
	for _, order := range []string{"adjacent", "rounds"} {
		jobs := make(menu, 40)
		var room cost
		for i := range jobs {
			site := i / 2
			if order == "rounds" {
				site = i % 20
			}
			c := cost{20: 1}
			c[site], room[site] = 1, 1
			jobs[i] = []cost{c}
		}
		for _, s := range []int{0, 1, 10, 19, 20, 40} {
			room[20] = s
			test(fmt.Sprintf("%s-%d", order, s), jobs, room, min(s, 20))
		}
	}
	flex := make(menu, 100)
	for j := range flex {
		flex[j] = []cost{{1}, {0, 1}}
	}
	test("flexible", flex, cost{100, 100}, 100)
	var powers menu
	for i := 0; i < 15; i++ {
		powers = append(powers, []cost{{1 << i}})
	}
	test("powers", powers, cost{32767}, 15)
	test("width", append(powers, []cost{{32767}}), cost{32767}, 15)
	heavy := make(menu, 128)
	for j := range heavy {
		for i := 0; i < 16; i++ {
			var c cost
			c[i%4] = 1
			heavy[j] = append(heavy[j], c)
		}
	}
	test("work", heavy, cost{32, 32, 32, 32}, 128)
	if gained == 0 {
		panic("no recovery")
	}
	fmt.Println("additional adjacent answers", gained)
}

func main() {
	if len(os.Args) != 2 {
		panic("supply a new data directory")
	}
	if err := os.Mkdir(os.Args[1], 0755); err != nil {
		panic(err)
	}
	save("small", small)
	save("scale", large)
}
