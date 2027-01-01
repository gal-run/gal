package capacity

import (
	"bytes"
	"encoding/json"
	"errors"
	"os"
	"os/exec"
	"reflect"
	"testing"
)

func binary(t *testing.T, path string, input []byte) {
	t.Helper()
	want := Evaluate(input, ref)
	proc := exec.Command(path, "--epoch", "demo", "--revision", "7", "--at", "10")
	proc.Stdin = bytes.NewReader(input)
	data, err := proc.Output()
	code := 0
	if err != nil {
		var exit *exec.ExitError
		if !errors.As(err, &exit) {
			t.Fatal(err)
		}
		code = exit.ExitCode()
	}
	if code != map[string]int{"exact": 0, "unknown": 3, "invalid": 2}[want.Status] {
		t.Fatalf("incorrect exit %d", code)
	}
	var got Reply
	if err := json.Unmarshal(data, &got); err != nil {
		t.Fatal(err)
	}
	if !reflect.DeepEqual(got, want) {
		t.Fatal("executable and typed results disagree")
	}
	doc := map[string]any{}
	if err := json.Unmarshal(data, &doc); err != nil || doc["binding"] != false {
		t.Fatal("missing nonbinding flag")
	}
	if code != 0 {
		for _, field := range []string{"fixed", "states", "possible", "adaptive"} {
			if _, sent := doc[field]; sent {
				t.Fatal("proposal on failure")
			}
		}
	}
}

func TestBinary(t *testing.T) {
	path := os.Getenv("CAPACITY_TEST_EXE")
	if path == "" {
		t.Skip("run check.sh to exercise the application")
	}
	m := sample(t)
	binary(t, path, raw(t, m))
	m["revision"] = 8
	binary(t, path, raw(t, m))
	for _, data := range [][]byte{[]byte("{"), []byte("{}"), []byte(`{"x":1,"x":2}`), make([]byte, MaxBytes+1)} {
		binary(t, path, data)
	}
	for _, s := range shapes {
		binary(t, path, raw(t, document(t, forty(s.kind), map[string]triple{"known": s.room})))
	}
	sites := make([]int, 40)
	for i := range sites {
		sites[i] = i % 20
	}
	binary(t, path, raw(t, paired(t, sites, 19, 16)))
	binary(t, path, raw(t, expensive(t)))
}
