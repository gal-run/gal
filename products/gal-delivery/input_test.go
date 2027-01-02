package delivery

import (
	"bytes"
	"os"
	"strings"
	"testing"
)

func TestDocuments(t *testing.T) {
	policy, err := os.ReadFile("examples/policy.json")
	if err != nil {
		t.Fatal(err)
	}
	change, err := os.ReadFile("examples/change.json")
	if err != nil {
		t.Fatal(err)
	}
	parse := func(p, o string) error {
		_, _, err := Read(strings.NewReader(p), strings.NewReader(o))
		return err
	}
	p, o := string(policy), string(change)
	a, b, err := Read(bytes.NewReader(policy), bytes.NewReader(change))
	if err != nil {
		t.Fatal(err)
	}
	plan := proposal(t, a, b)
	if plan.ID != "e0a17c781332d7cadd17ef54da1bced4d13e4c68cbdf3f86e1a22eaa79f40755" {
		t.Fatal("proposal representation changed")
	}
	for _, bad := range []string{
		strings.Replace(p, `"merge":`, `"merge":"off","merge":`, 1),
		strings.Replace(p, `"merge":`, `"m\u0065rge":"off","merge":`, 1),
		strings.Replace(p, `"project"`, `"Project"`, 1),
		strings.Replace(p, `"merge"`, `"delete"`, 1),
		strings.Replace(p, `"auto"`, `"yes"`, 1),
		strings.Replace(p, `"auto"`, "null", 1),
		strings.Replace(p, `"revision": 3`, `"revision": 3.0`, 1),
		strings.Replace(p, `"owner"`, `"approval":"yes","owner"`, 1),
		p + "{}", p + "false", "null", "[]",
	} {
		if parse(bad, o) == nil {
			t.Fatal("ambiguous policy accepted")
		}
	}
	for _, bad := range []string{
		strings.Replace(o, `"open":`, `"open":false,"open":`, 1),
		strings.Replace(o, `"open":`, `"Open":`, 1),
		strings.Replace(o, `"checked":`, `"approved":true,"checked":`, 1),
		strings.Replace(o, `"checked": true`, `"checked": 1`, 1),
		strings.Replace(o, `"generation": 7`, `"generation": -1`, 1),
		strings.Replace(o, `"scope"`, `"command":[],"scope"`, 1),
		strings.Replace(o, `"ordinary"`, `"privileged"`, 1),
		o + "\xff", o + " {}", o[:len(o)-2], strings.Repeat("[", 20000),
	} {
		if parse(p, bad) == nil {
			t.Fatal("ambiguous observation accepted")
		}
	}
	full := o + strings.Repeat(" ", MaxInput-len(o))
	if parse(p, full) != nil || parse(p, full+" ") == nil {
		t.Fatal("wrong input bound")
	}
	for _, field := range []string{`"open": true,`, `"checked": true,`, `"capacity": true`} {
		incomplete := strings.Replace(o, field, "", 1)
		x, y, err := Read(strings.NewReader(p), strings.NewReader(incomplete))
		if err == nil && proposal(t, x, y).Outcome != "blocked" {
			t.Fatal("absent permission became true")
		}
	}
}
