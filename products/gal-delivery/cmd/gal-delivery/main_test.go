package main

import (
	"bytes"
	"encoding/json"
	"os"
	"strings"
	"testing"
)

func TestCommand(t *testing.T) {
	var out, errout bytes.Buffer
	invoke := func(arg, input string, want int) string {
		out.Reset()
		errout.Reset()
		if code := run([]string{arg}, strings.NewReader(input), &out, &errout); code != want {
			t.Fatalf("status %d want %d: %s", code, want, errout.String())
		}
		return out.String()
	}
	if v := invoke("--version", "", 0); v != "gal-delivery 0.1.0\n" {
		t.Fatal("version")
	}
	change, err := os.ReadFile("../../examples/change.json")
	if err != nil {
		t.Fatal(err)
	}
	file := "../../examples/policy.json"
	request := string(change)
	for _, tc := range []struct {
		before, after, outcome string
		code                   int
	}{
		{"ordinary", "ordinary", "ready", 0},
		{"ordinary", "protected", "review", 1},
		{"absent", "unknown", "reconcile", 1},
		{"absent", "applied", "recorded", 1},
		{"merge", "release", "review", 1},
		{"merge", "retire", "blocked", 1},
	} {
		raw := invoke(file, strings.Replace(request, tc.before, tc.after, 1), tc.code)
		var plan struct{ Outcome string }
		if err := json.Unmarshal([]byte(raw), &plan); err != nil || plan.Outcome != tc.outcome {
			t.Fatal("invalid response")
		}
	}
	if invoke(file, "{}", 2) != "" || invoke("missing-file", request, 2) != "" {
		t.Fatal("unexpected output")
	}
}
