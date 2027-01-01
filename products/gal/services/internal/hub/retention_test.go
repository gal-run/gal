package hub

import (
	"bufio"
	"errors"
	"fmt"
	"os"
	"strings"
	"testing"
)

var sample = Draft{Task: "provider-choice", Instruction: "Check the preview.", Example: "Did it send?", Expected: "No."}

func TestWritePreconditions(t *testing.T) {
	source := Tasks()[0].Source
	f, err := os.Open("testdata/retention.txt")
	if err != nil {
		t.Fatal(err)
	}
	defer f.Close()
	lines := bufio.NewScanner(f)
	rows := 0
	for lines.Scan() {
		var changed int
		var same, want bool
		if _, err := fmt.Sscan(lines.Text(), &changed, &same, &want); err != nil {
			t.Fatal(err)
		}
		b := Board{}
		a := Actor{"a", "team", false}
		seen := b.Generation(a.Team)
		if changed == 1 {
			b.Erase(a.Team)
		}
		supplied := source
		if !same {
			supplied = "superseded"
		}
		if Writable(seen, b.Generation(a.Team), same) != want {
			t.Fatal("generation differs from Lean", lines.Text())
		}
		_, err = b.SubmitAt(a, sample, seen, Revision, supplied)
		if (err == nil) != want {
			t.Fatal("submit differs from Lean", lines.Text())
		}
		rows++
	}
	if lines.Err() != nil || rows != 4 {
		t.Fatal("missing rows")
	}
}

func TestErasure(t *testing.T) {
	b := Board{}
	a := Actor{"a", "team", false}
	keep := Actor{"b", "other", false}
	first, err := b.Submit(a, sample)
	if err != nil {
		t.Fatal(err)
	}
	original, err := b.Submit(keep, sample)
	if err != nil {
		t.Fatal(err)
	}
	b.Erase(a.Team)
	if _, err := b.SubmitAt(a, sample, first.Generation, Revision, first.Evidence.Source); !errors.Is(err, ErrConflict) {
		t.Fatal("stale submission")
	}
	next, err := b.Submit(a, sample)
	if err != nil || first.ID == next.ID {
		t.Fatal("identity reused")
	}
	if _, err = b.Decide(Actor{"m", "gal", true}, first.ID, Accepted, "checked", true, true); err == nil {
		t.Fatal("old decision")
	}
	b.Erase(a.Team)
	pending := b.Generation(a.Team)
	for i := 0; i < 514; i++ {
		b.Erase(fmt.Sprint("team-", i))
	}
	if len(b.Deleted) > 512 || b.Generation(a.Team) == pending || b.Generation(a.Team) == first.Generation {
		t.Fatal("bounded deletion marker rotation")
	}
	again, err := b.Submit(keep, sample)
	if err != nil || again.ID != original.ID || len(b.Items) != 1 {
		t.Fatal("unrelated workspace changed")
	}
}

func TestHistory(t *testing.T) {
	b := Board{}
	a := Actor{"a", "team", false}
	editor := Actor{"r", "other", true}
	current, err := b.Submit(a, sample)
	if err != nil {
		t.Fatal(err)
	}
	for _, change := range []func(*Proposal){
		func(p *Proposal) { p.Revision = strings.Repeat("9", 40) },
		func(p *Proposal) { p.Evidence.Source = strings.Repeat("8", 64) },
		func(p *Proposal) { p.Format++ },
		func(p *Proposal) { p.Evidence.ID = "former-task"; p.Draft.Task = p.Evidence.ID },
	} {
		old := current
		change(&old)
		old.ID = identity(old)
		b.Items = append(b.Items, old)
		if old.Current() {
			t.Fatal("superseded")
		}
		if _, err := b.Decide(editor, old.ID, Accepted, "Reviewed", true, true); !errors.Is(err, ErrConflict) {
			t.Fatal("stale accepted")
		}
		old.State, old.Reviewer, old.Conduct, old.Relevant = Accepted, "r", true, true
		if _, err := Plan(old); err == nil {
			t.Fatal("superseded plan")
		}
	}
	if len(b.Items) != 5 {
		t.Fatal("lost a version")
	}
	if _, err := b.Decide(editor, current.ID, Accepted, "Reviewed", true, true); err != nil {
		t.Fatal(err)
	}
	if _, err := Plan(b.Items[0]); err != nil {
		t.Fatal(err)
	}
}

func TestBoardCapacity(t *testing.T) {
	b := Board{}
	var last Proposal
	for i := 0; i < 512; i++ {
		d := sample
		d.Example = fmt.Sprint(i)
		var err error
		last, err = b.Submit(Actor{fmt.Sprint(i / 32), "team", false}, d)
		if err != nil {
			t.Fatal(i, err)
		}
	}
	if _, err := b.Submit(Actor{"new", "team", false}, sample); !errors.Is(err, ErrFull) {
		t.Fatal("global capacity")
	}
	if p, err := b.Submit(Actor{last.Author, last.Team, false}, last.Draft); err != nil || p.ID != last.ID || len(b.Items) != 512 {
		t.Fatal("retry at capacity")
	}
}
