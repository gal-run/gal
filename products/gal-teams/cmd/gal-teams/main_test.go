package main

import (
	"bytes"
	"encoding/json"
	"os"
	"strings"
	"testing"

	"github.com/gal-run/gal/products/gal-teams"
)

func TestReplay(t *testing.T) {
	in, err := os.Open("../../examples/edition.tsv")
	if err != nil {
		t.Fatal(err)
	}
	defer in.Close()
	var out bytes.Buffer
	if err := run(nil, in, &out); err != nil {
		t.Fatal(err)
	}
	var last teams.Status
	d := json.NewDecoder(&out)
	for d.More() {
		last = teams.Status{}
		if err := d.Decode(&last); err != nil {
			t.Fatal(err)
		}
	}
	if last.Balance != 0 || len(last.Tasks) != 3 || len(last.Questions) != 0 || len(last.Active) != 0 {
		t.Fatal(last)
	}
	for _, s := range last.Tasks {
		if s != teams.Done {
			t.Fatal(last)
		}
	}
}

func TestRefusals(t *testing.T) {
	prefix := "start\ts\t2\t2\t5\nready\ta\t1\ntake\tworker\n"
	for _, s := range []string{"", "take\tx", "start\ts\t1\t2\t-1", prefix + "finish\t1\nfinish\t1", prefix + "ask\t1\tmissing", prefix + "reply\ts\tbad\tA", prefix + "unknown"} {
		if run(nil, strings.NewReader(s), &bytes.Buffer{}) == nil {
			t.Fatalf("accepted %q", s)
		}
	}
}
