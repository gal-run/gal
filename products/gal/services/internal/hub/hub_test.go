package hub

import (
	"bufio"
	"errors"
	"fmt"
	"os"
	"strings"
	"testing"
)

func TestDecisionTable(t *testing.T) {
	f, err := os.Open("testdata/decisions.txt")
	if err != nil {
		t.Fatal(err)
	}
	defer f.Close()
	lines := bufio.NewScanner(f)
	n := 0
	for lines.Scan() {
		var p, m, d, r, c, want bool
		if _, err = fmt.Sscan(lines.Text(), &p, &m, &d, &r, &c, &want); err != nil {
			t.Fatal(err)
		}
		if Approve(p, m, d, r, c) != want {
			t.Fatal("decision differs from Lean", lines.Text())
		}
		b := Board{}
		v, err := b.Submit(Actor{"one", "a", false}, Draft{"provider-choice", "Check consent.", "Preview only", "Nothing sent", ""})
		if err != nil {
			t.Fatal(err)
		}
		if !p {
			b.Items[0].State = Returned
		}
		actor := Actor{"two", "b", m}
		if !d {
			actor.Person = "one"
		}
		_, err = b.Decide(actor, v.ID, Accepted, "Reviewed", r, c)
		if (err == nil) != want {
			t.Fatal("review differs from Lean", lines.Text(), err)
		}
		if _, err = Plan(b.Items[0]); (err == nil) != want {
			t.Fatal("plan differs from Lean", lines.Text())
		}
		n++
	}
	if lines.Err() != nil || n != 32 {
		t.Fatal(n)
	}
}
func TestRevision(t *testing.T) {
	b := Board{}
	user := Actor{"a", "team", false}
	editor := Actor{"b", "gal", true}
	d := Draft{"raptor-trust", "Check for trust.", "No agent permission", "Stop", ""}
	for _, n := range []int{0, 1, 1000, 1001} {
		if field(strings.Repeat("a", n), 1000) != (n == 1 || n == 1000) {
			t.Fatal(n)
		}
	}
	p, err := b.Submit(user, d)
	if err != nil {
		t.Fatal(err)
	}
	q, err := b.Submit(user, d)
	if err != nil || p.ID != q.ID || len(b.Items) != 1 {
		t.Fatal("retry")
	}
	d.Parent = p.ID
	d.Instruction = "Explain revoking trust."
	if _, err = b.Submit(user, d); err == nil {
		t.Fatal("pending parent")
	}
	if _, err = b.Decide(editor, p.ID, Returned, "Cover revocation.", false, false); err != nil {
		t.Fatal(err)
	}
	if _, err = b.Submit(Actor{"x", "team", false}, d); err == nil {
		t.Fatal("parent not owned")
	}
	q, err = b.Submit(user, d)
	if err != nil || q.ID == p.ID {
		t.Fatal(err)
	}
	d.Expected = "Try again"
	if _, err = b.Submit(user, d); !errors.Is(err, ErrConflict) {
		t.Fatal(err)
	}
	q, err = b.Decide(editor, q.ID, Accepted, "Relevant, respectful and concrete.", true, true)
	if err != nil {
		t.Fatal(err)
	}
	if _, err = b.Decide(editor, q.ID, Returned, "Late", false, false); err == nil {
		t.Fatal("terminal state")
	}
	text, err := Plan(q)
	if err != nil || !strings.Contains(text, q.Draft.Instruction) || !strings.Contains(text, "products/gal/docs/try.md") {
		t.Fatal("missing question")
	}
	q.Draft.Expected = "different"
	if _, err = Plan(q); err == nil {
		t.Fatal("changed content")
	}
	for _, bad := range []string{"", " ", "x\ny", "x\u202ey", "x\u200dy"} {
		d.Instruction = bad
		if valid(d) {
			t.Fatal("unsafe text")
		}
	}
	d.Instruction = "a"
	d.Task = "other"
	if valid(d) {
		t.Fatal("outside project")
	}
}
func TestCapacity(t *testing.T) {
	b := Board{}
	user := Actor{"a", "team", false}
	for i := 0; i < 33; i++ {
		_, err := b.Submit(user, Draft{"provider-choice", fmt.Sprint(i), "Sample", "Expected", ""})
		if (i == 32) != errors.Is(err, ErrFull) {
			t.Fatal(i, err)
		}
	}
	if len(b.Items) != 32 {
		t.Fatal("too many proposals")
	}
}
