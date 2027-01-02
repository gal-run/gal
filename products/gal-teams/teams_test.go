package teams

import (
	"fmt"
	"math"
	"reflect"
	"sync"
	"testing"
)

func must(t *testing.T, err error) {
	t.Helper()
	if err != nil {
		t.Fatal(err)
	}
}

func setup(t *testing.T, p Policy, b uint64, tasks ...Task) (Lead, Workers) {
	t.Helper()
	l, w, err := New("edition", p, b)
	must(t, err)
	must(t, l.Register(tasks...))
	return l, w
}

func take(t *testing.T, w Workers, name string) *Claim {
	t.Helper()
	c, err := w.Take("edition", name)
	must(t, err)
	if c == nil {
		t.Fatal("expected a claim")
	}
	return c
}

func question() Question { return Question{"Style?", "revision 7", []string{"A", "B"}, "A"} }

func TestConversation(t *testing.T) {
	l, w := setup(t, Policy{Workers: 2, Questions: 2}, 5, Task{"a", 1}, Task{"b", 1}, Task{"c", 1})
	x, y := take(t, w, "one"), take(t, w, "two")
	if c, err := w.Take("edition", "one"); err != nil || c != nil {
		t.Fatal("worker already busy")
	}
	q := question()
	must(t, x.Ask(q))
	first := l.Inspect().Questions[0].ID
	q.Suggestion = "B"
	must(t, y.Ask(q))
	q.Options[0] = "altered"
	s := l.Inspect()
	if len(s.Active) != 0 || len(s.Questions) != 1 {
		t.Fatal("waiting held a worker or split one question")
	}
	d := s.Questions[0]
	if d.Owners["a"] != "A" || d.Owners["b"] != "B" || d.Options[0] != "A" {
		t.Fatal("lost the suggestions")
	}
	delete(d.Owners, "a")
	d.Options[0] = "changed"
	s.Tasks["a"] = Done
	z := take(t, w, "one")
	if z.Task().Name != "c" || z.Answer() != "" {
		t.Fatal("worker did not move to independent work")
	}
	if x.Finish() != ErrStale {
		t.Fatal("expired claim accepted")
	}
	must(t, z.Finish())
	before := l.Inspect()
	if l.Reply("edition", first, "A") != ErrStale {
		t.Fatal("old audience accepted")
	}
	if l.Reply("other", d.ID, "A") != ErrStale {
		t.Fatal("wrong scope accepted")
	}
	if l.Reply("edition", d.ID, "C") != ErrInput || l.Reply("edition", d.ID, " ") != ErrInput {
		t.Fatal("bad answer accepted")
	}
	if !reflect.DeepEqual(before, l.Inspect()) {
		t.Fatal("invalid reply changed state")
	}
	must(t, l.Reply("edition", d.ID, "A"))
	if l.Refuse("edition", d.ID) != ErrStale {
		t.Fatal("reply replayed")
	}
	if r := l.Inspect(); r.Tasks["a"] != Ready || r.Tasks["b"] != Ready || len(r.Questions) > 0 {
		t.Fatal("answer did not reach both tasks")
	}
	for _, name := range []string{"a", "b"} {
		c := take(t, w, "one")
		if c.Task().Name != name || c.Answer() != "A" {
			t.Fatal("answer not carried")
		}
		if x.Finish() != ErrStale {
			t.Fatal("old claim ended a later attempt")
		}
		must(t, c.Finish())
	}
	if l.Inspect().Balance != 0 {
		t.Fatal("resume escaped cost")
	}
}

func TestRefusal(t *testing.T) {
	l, w := setup(t, Policy{Workers: 1, Questions: 2}, 8, Task{"a", 1}, Task{"b", 1}, Task{"c", 1})
	q := question()
	must(t, take(t, w, "one").Ask(q))
	a := l.Inspect().Questions[0].ID
	q.Options = []string{"B", "A"}
	must(t, take(t, w, "one").Ask(q))
	if len(l.Inspect().Questions) != 2 {
		t.Fatal("different choices combined")
	}
	if c, err := w.Take("edition", "one"); c != nil || err != nil {
		t.Fatal("threshold ignored")
	}
	must(t, l.Refuse("edition", a))
	s := l.Inspect()
	if s.Tasks["a"] != Refused || s.Tasks["b"] != Waiting {
		t.Fatal("refusal released work")
	}
	must(t, take(t, w, "one").Finish())
	id := s.Questions[0].ID
	must(t, l.Reply("edition", id, "B"))
	must(t, take(t, w, "one").Ask(q))
	if l.Reply("edition", id, "A") != ErrStale {
		t.Fatal("old answer crossed a round")
	}
}

func TestBudget(t *testing.T) {
	l, w := setup(t, Policy{Workers: 3, Questions: 1}, 3, Task{"large", 4}, Task{"exact", 3}, Task{"extra", 1})
	c := take(t, w, "one")
	if c.Task().Name != "exact" || l.Inspect().Balance != 0 {
		t.Fatal("wrong debit")
	}
	if d, err := w.Take("edition", "one"); d != nil || err != nil {
		t.Fatal("duplicate worker")
	}
	if d, err := w.Take("edition", "two"); d != nil || err != nil {
		t.Fatal("overdraft")
	}
	must(t, c.Ask(question()))
	must(t, l.Reply("edition", l.Inspect().Questions[0].ID, "A"))
	if d, err := w.Take("edition", "two"); d != nil || err != nil {
		t.Fatal("free resume")
	}
	l, w = setup(t, Policy{Workers: 1, Questions: 1}, math.MaxUint64, Task{"max", math.MaxUint64})
	must(t, take(t, w, "one").Finish())
	if l.Inspect().Balance != 0 {
		t.Fatal("integer boundary")
	}
}

func TestAdmission(t *testing.T) {
	if _, _, err := New("", Policy{}, 1); err != ErrInput {
		t.Fatal("invalid setup")
	}
	l, w := setup(t, Policy{Workers: 3, Questions: 2}, 9, Task{"a", 1}, Task{"b", 1}, Task{"c", 1})
	for _, bad := range []Task{{"a", 1}, {" ", 1}, {"z", 0}, {"d", 1}} {
		if l.Register(Task{"d", 1}, bad) != ErrInput || len(l.Inspect().Tasks) != 3 {
			t.Fatal("partial registration")
		}
	}
	if c, err := w.Take("old", "one"); err != ErrStale || c != nil {
		t.Fatal("obsolete worker")
	}
	x := take(t, w, "one")
	if c, err := w.Take("edition", "one"); err != nil || c != nil {
		t.Fatal("worker got two tasks")
	}
	if x.Ask(Question{"?", "facts", []string{"a", "a"}, "a"}) != ErrInput {
		t.Fatal("duplicate options")
	}
	y := take(t, w, "two")
	must(t, x.Fail())
	if c, err := w.Take("edition", "three"); err != ErrClosed || c != nil {
		t.Fatal("failure left admission open")
	}
	if y.Ask(question()) != ErrClosed {
		t.Fatal("closed team asked a question")
	}
	must(t, y.Finish())
	if l.Register(Task{"d", 1}) != ErrClosed {
		t.Fatal("registration after closure")
	}
}

func TestConcurrent(t *testing.T) {
	for _, n := range []int{1, 16} {
		tasks := make([]Task, n)
		for i := range tasks {
			tasks[i] = Task{fmt.Sprint(i), 1}
		}
		budget := uint64(1)
		if n == 1 {
			budget = 16
		}
		l, w := setup(t, Policy{Workers: 16, Questions: 2}, budget, tasks...)
		start := make(chan struct{})
		var wg sync.WaitGroup
		for i := range 16 {
			wg.Go(func() {
				<-start
				_, err := w.Take("edition", fmt.Sprint(i))
				if err != nil {
					t.Error(err)
				}
			})
		}
		close(start)
		wg.Wait()
		s := l.Inspect()
		if len(s.Active) != 1 || s.Balance != budget-1 {
			t.Fatalf("competing claims broke exclusivity: %+v", s)
		}
	}
}

func TestCompetingAnswers(t *testing.T) {
	l, w := setup(t, Policy{Workers: 2, Questions: 2}, 4, Task{"a", 1}, Task{"b", 1})
	for _, name := range []string{"x", "y"} {
		must(t, take(t, w, name).Ask(question()))
	}
	id := l.Inspect().Questions[0].ID
	done := make(chan error, 2)
	go func() { done <- l.Reply("edition", id, "A") }()
	go func() { done <- l.Refuse("edition", id) }()
	a, b := <-done, <-done
	s := l.Inspect()
	if !(a == nil && b == ErrStale || b == nil && a == ErrStale) || s.Tasks["a"] != s.Tasks["b"] || s.Tasks["a"] == Waiting {
		t.Fatal("competing answers had inconsistent effects")
	}
}

func TestAudience(t *testing.T) {
	l, w := setup(t, Policy{Workers: 2, Questions: 2}, 4, Task{"a", 1}, Task{"b", 1})
	must(t, take(t, w, "x").Ask(question()))
	old := l.Inspect().Questions[0].ID
	must(t, take(t, w, "y").Ask(question()))
	if l.Reply("edition", old, "A") != ErrStale {
		t.Fatal("old audience accepted")
	}
	if s := l.Inspect(); s.Tasks["a"] != Waiting || s.Tasks["b"] != Waiting {
		t.Fatal("stale reply affected tasks")
	}
}
