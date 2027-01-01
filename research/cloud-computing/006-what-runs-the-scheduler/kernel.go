// One bounded count experiment. No external services, claims or library imports.
package main

import (
	"bufio"
	"fmt"
	"os"
	"time"
)

type cost struct{ a, b, s int }

func menu(m, n int) [][]cost {
	a, b, heavy := cost{1, 0, 1}, cost{0, 1, 1}, cost{0, 2, 1}
	rows := [][][]cost{{{a, b}}, {{a}, {b}}, {{a, heavy}, {{1, 0, 0}}, {b}}}[m]
	out := make([][]cost, n)
	for i := range out {
		out[i] = rows[i%len(rows)]
	}
	return out
}

func solve(jobs [][]cost, limit cost) int {
	old := map[int]int{0: 0}
	best := 0
	for _, choices := range jobs {
		next := make(map[int]int, 2*len(old))
		for key, count := range old {
			if prior, ok := next[key]; !ok || count > prior {
				next[key] = count
			}
			x, y, z := key>>16, (key>>8)&255, key&255
			for _, v := range choices {
				a, b, s := x+v.a, y+v.b, z+v.s
				if a > limit.a || b > limit.b || s > limit.s {
					continue
				}
				k := (a << 16) | (b << 8) | s
				if count+1 > next[k] {
					next[k] = count + 1
				}
				if count+1 > best {
					best = count + 1
				}
			}
		}
		old = next
	}
	return best
}

func main() {
	in := bufio.NewReader(os.Stdin)
	for {
		var m, n int
		var room cost
		if _, err := fmt.Fscan(in, &m, &n, &room.a, &room.b, &room.s); err != nil {
			return
		}
		jobs := menu(m, n)
		start := time.Now()
		count := solve(jobs, room)
		fmt.Println(count, time.Since(start).Nanoseconds())
	}
}
