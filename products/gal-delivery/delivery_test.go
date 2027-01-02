package delivery

import (
	"bufio"
	"fmt"
	"os"
	"strings"
	"testing"
)

func fixture() (Policy, Observation) {
	return Policy{Schema, "orchard", "maintainers", 3, map[string]string{"merge": "auto"}},
		Observation{Schema, "orchard", "main", "pr-42", 7, strings.Repeat("a", 40),
			strings.Repeat("b", 40), strings.Repeat("c", 40), strings.Repeat("d", 64),
			"merge", "ordinary", "pending", "absent", true, true, true}
}

func proposal(t *testing.T, p Policy, o Observation) Proposal {
	t.Helper()
	v, err := Assess(p, o)
	if err != nil {
		t.Fatal(err)
	}
	return v
}

func TestLean(t *testing.T) {
	f, err := os.Open("testdata/decisions.txt")
	if err != nil {
		t.Fatal(err)
	}
	defer f.Close()
	scanner := bufio.NewScanner(f)
	seen := map[string]bool{}
	for scanner.Scan() {
		var mode, receipt, want string
		var eligible, guarded, approved bool
		row := scanner.Text()
		n, err := fmt.Sscan(row, &mode, &receipt, &eligible, &guarded, &approved, &want)
		key := fmt.Sprint(mode, receipt, eligible, guarded, approved)
		if n != 6 || err != nil || seen[key] {
			t.Fatalf("invalid oracle row %q", row)
		}
		seen[key] = true
		p, o := fixture()
		p.Actions["merge"] = mode
		o.Receipt = receipt
		o.Checked = eligible
		if guarded {
			o.Scope = "protected"
		}
		id := ""
		if approved {
			id = proposal(t, p, o).ID
		}
		got, err := assess(p, o, id)
		if err != nil || got.Outcome != want {
			t.Fatalf("oracle mismatch %q got %q %v", row, got.Outcome, err)
		}
	}
	if scanner.Err() != nil || len(seen) != 72 {
		t.Fatal("incomplete oracle")
	}
}

func TestStops(t *testing.T) {
	p, o := fixture()
	if v := proposal(t, p, o); v.Outcome != "ready" {
		t.Fatal(v)
	}
	for name, mutate := range map[string]func(*Observation){
		"held":                  func(o *Observation) { o.Open = false },
		"insufficient-capacity": func(o *Observation) { o.Capacity = false },
		"classify-change":       func(o *Observation) { o.Scope = "unknown" },
		"check-prerequisites":   func(o *Observation) { o.Checked = false; o.Tree = "" },
	} {
		x := o
		mutate(&x)
		v := proposal(t, p, x)
		if v.Outcome != "blocked" || v.Reason != name {
			t.Fatalf("stop ignored %s", name)
		}
	}
	delete(p.Actions, "merge")
	if proposal(t, p, o).Outcome != "blocked" {
		t.Fatal("missing action enabled")
	}
}

func TestRoutes(t *testing.T) {
	p, o := fixture()
	for _, a := range strings.Fields("save transfer review merge build release canary promote confirm retire") {
		p.Actions = map[string]string{a: "auto", "rollback": "review"}
		o.Phase = a
		for _, h := range []string{"pending", "good", "bad"} {
			o.Health = h
			action, out := a, "ready"
			if a == "promote" || a == "confirm" || a == "retire" {
				if h == "pending" {
					out = "blocked"
				}
				if h == "bad" {
					action, out = "rollback", "review"
				}
			}
			v := proposal(t, p, o)
			if v.Outcome != out || v.Action != action {
				t.Fatalf("wrong route %s %s", a, h)
			}
		}
	}
	delete(p.Actions, "rollback")
	if proposal(t, p, o).Outcome != "blocked" {
		t.Fatal("borrowed forward permission")
	}
}

func TestBinding(t *testing.T) {
	p, o := fixture()
	original := proposal(t, p, o)
	for name, mutate := range map[string]func(*Policy, *Observation){
		"project":    func(p *Policy, o *Observation) { p.Project = "mill"; o.Project = p.Project },
		"owner":      func(p *Policy, o *Observation) { p.Owner = "other" },
		"policy":     func(p *Policy, o *Observation) { p.Revision++ },
		"action":     func(p *Policy, o *Observation) { p.Actions["build"] = "review" },
		"target":     func(p *Policy, o *Observation) { o.Target = "other" },
		"change":     func(p *Policy, o *Observation) { o.Change = "pr-43" },
		"generation": func(p *Policy, o *Observation) { o.Generation++ },
		"base":       func(p *Policy, o *Observation) { o.Base = o.Head },
		"head":       func(p *Policy, o *Observation) { o.Head = o.Tree },
		"tree":       func(p *Policy, o *Observation) { o.Tree = o.Head },
		"evidence":   func(p *Policy, o *Observation) { o.Evidence = strings.Repeat("e", 64) },
		"phase":      func(p *Policy, o *Observation) { o.Phase = "save" },
		"scope":      func(p *Policy, o *Observation) { o.Scope = "protected" },
		"health":     func(p *Policy, o *Observation) { o.Health = "good" },
		"receipt":    func(p *Policy, o *Observation) { o.Receipt = "applied" },
		"hold":       func(p *Policy, o *Observation) { o.Open = false },
		"checks":     func(p *Policy, o *Observation) { o.Checked = false },
		"capacity":   func(p *Policy, o *Observation) { o.Capacity = false },
	} {
		q, x := fixture()
		mutate(&q, &x)
		if proposal(t, q, x).ID == original.ID {
			t.Fatalf("unbound %s", name)
		}
	}
}

func TestBoundary(t *testing.T) {
	p, o := fixture()
	o.Base, o.Head, o.Tree = strings.Repeat("a", 64), strings.Repeat("b", 64), strings.Repeat("c", 64)
	o.Generation = ^uint64(0) - 1
	if proposal(t, p, o).Outcome != "ready" {
		t.Fatal("last usable generation")
	}
	for _, mutate := range []func(*Observation){
		func(x *Observation) { x.Base = strings.Repeat("0", 64) },
		func(x *Observation) { x.Head = x.Head[:40] },
		func(x *Observation) { x.Tree = "" },
		func(x *Observation) { x.Generation++ },
		func(x *Observation) { x.Generation = 0 },
		func(x *Observation) { x.Phase = "rollback" },
		func(x *Observation) { x.Project = "other" },
		func(x *Observation) { x.Evidence = "short" },
		func(x *Observation) { x.Receipt = "" },
		func(x *Observation) { x.Health = "" },
		func(x *Observation) { x.Scope = "safe" },
	} {
		x := o
		mutate(&x)
		if _, err := Assess(p, x); err == nil {
			t.Fatal("accepted invalid observation")
		}
	}
}
