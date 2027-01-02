package teams

import (
	"bufio"
	"fmt"
	"os"
	"reflect"
	"strconv"
	"strings"
	"testing"
)

// Exercise production transitions, taking expectations only from Lean's output.
func TestLean(t *testing.T) {
	path := os.Getenv("TEAMS_CASES")
	if path == "" {
		t.Skip("use sh check.sh for Lean comparisons")
	}
	f, err := os.Open(path)
	must(t, err)
	defer f.Close()
	rows := bufio.NewScanner(f)
	counts := map[string]int{}
	for rows.Scan() {
		line := rows.Text()
		r := strings.NewReader(line)
		var kind string
		_, err := fmt.Fscan(r, &kind)
		must(t, err)
		counts[kind]++
		read := func(args ...any) {
			_, err := fmt.Fscan(r, args...)
			must(t, err)
			if r.Len() != 0 {
				t.Fatal("trailing fields", line)
			}
		}
		var ok bool
		switch kind {
		case "slots":
			var p Policy
			var busy, waiting, want int
			var closed bool
			read(&p.Workers, &p.Questions, &busy, &waiting, &p.Pause, &p.Review, &closed, &want)
			ok = p.places(busy, waiting, closed) == want
		case "release":
			var scope, facts, lead, refuse, want bool
			read(&scope, &facts, &lead, &refuse, &want)
			l, w := setup(t, Policy{Workers: 1, Questions: 2}, 2, Task{"a", 1})
			must(t, take(t, w, "x").Ask(question()))
			id := l.Inspect().Questions[0].ID
			src := "edition"
			if !scope {
				src = "old"
			}
			if !facts {
				id = "different decision"
			}
			sender := l
			if !lead {
				sender = Lead{}
			}
			if refuse {
				err = sender.Refuse(src, id)
			} else {
				err = sender.Reply(src, id, "A")
			}
			ok = (l.Inspect().Tasks["a"] == Ready) == want && (err == nil) == (scope && facts && lead)
		case "ask":
			var same, group bool
			var want int
			read(&same, &group, &want)
			l, w := setup(t, Policy{Workers: 2, Questions: 2, Separate: !group}, 2, Task{"a", 1}, Task{"b", 1})
			q := question()
			must(t, take(t, w, "x").Ask(q))
			if !same {
				q.Facts = "revision 8"
			}
			must(t, take(t, w, "y").Ask(q))
			ok = len(l.Inspect().Questions) == want
		case "admit":
			var current, ready, open, want bool
			var limit, busy, units int
			read(&current, &ready, &open, &limit, &busy, &units, &want)
			// Seed even saturated snapshots directly. No public constructor permits zero workers.
			l, w := setup(t, Policy{Workers: max(1, limit), Questions: 1}, uint64(units))
			l.q.policy.Workers = limit
			for i := range busy {
				l.q.busy[strconv.Itoa(i)] = &lease{}
			}
			if ready {
				must(t, l.Register(Task{"a", 1}))
			}
			if !open {
				l.Close()
			}
			scope := "edition"
			if !current {
				scope = "old"
			}
			c, _ := w.Take(scope, "x")
			ok = (c != nil) == want
		case "wave":
			var compatible, n, places, cost, units, want, left int
			read(&compatible, &n, &places, &cost, &units, &want, &left)
			l, w := setup(t, Policy{Workers: max(1, places), Questions: 1}, uint64(units))
			for i := range n {
				must(t, l.Register(Task{strconv.Itoa(i), uint64(cost)}))
			}
			if compatible == 0 || places == 0 {
				l.Close()
			}
			for i := range n {
				w.Take("edition", strconv.Itoa(i))
			}
			s := l.Inspect()
			ok = len(s.Active) == want && s.Balance == uint64(left)
		case "work":
			var b, split, x, y, want, separate int
			read(&b, &split, &x, &y, &want, &separate)
			// Only the connected account is implemented. Exercise both priority orders.
			ok = true
			for _, order := range [][2]int{{x, y}, {y, x}} {
				l, w := setup(t, Policy{Workers: 2, Questions: 1}, uint64(b))
				count := 0
				for worker, n := range order {
					for j := range n {
						name := strconv.Itoa(worker) + "-" + strconv.Itoa(j)
						must(t, l.Register(Task{name, 1}))
						c, err := w.Take("edition", strconv.Itoa(worker))
						must(t, err)
						if c != nil {
							must(t, c.Finish())
							count++
						}
					}
				}
				ok = ok && count == want && l.Inspect().Balance == uint64(b-want)
			}
		default:
			t.Fatal("unexpected case", line)
		}
		if !ok {
			t.Fatal("Lean mismatch", line)
		}
	}
	must(t, rows.Err())
	if !reflect.DeepEqual(counts, map[string]int{"slots": 1152, "release": 16, "ask": 4, "admit": 384, "wave": 2592, "work": 8280}) {
		t.Fatal(counts)
	}
	t.Log("checked", counts)
}
