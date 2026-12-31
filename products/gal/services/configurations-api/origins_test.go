package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"net/http/httptest"
	"os"
	"strings"
	"sync"
	"testing"
	"time"

	"github.com/gal-run/gal/products/gal/services/internal/api"
)

func sampleSource(machine, revision string) string {
	return strings.Replace(report, `"project":"shop"`, fmt.Sprintf(`"project":%q,"computer":%q`, revision, machine), 1)
}

func originAPI(t *testing.T, dir string) func(string, string, string, string) *httptest.ResponseRecorder {
	t.Helper()
	s, err := open(dir)
	if err != nil {
		t.Fatal(err)
	}
	h, err := newHandler(s, Computers{api.Folder(t.TempDir()), 7, time.Now}, "test")
	if err != nil {
		t.Fatal(err)
	}
	return func(method, team, from, body string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(method, "/v1/projects/shop", strings.NewReader(body))
		r.Header.Set("Authorization", "Bearer test")
		r.Header.Set(api.Team, team)
		if from == "github" {
			r.Header.Set(api.From, api.AtGitHub)
		}
		w := httptest.NewRecorder()
		h.ServeHTTP(w, r)
		return w
	}
}
func projectOf(t *testing.T, w *httptest.ResponseRecorder) Project {
	t.Helper()
	var p Project
	if w.Code != 200 || json.Unmarshal(w.Body.Bytes(), &p) != nil {
		t.Fatalf("report response %d", w.Code)
	}
	return p
}
func TestOriginSpec(t *testing.T) {
	raw, err := os.ReadFile("formal/expected.txt")
	if err != nil {
		t.Fatal(err)
	}
	machines := []string{"", "work", "home"}
	check := func(t *testing.T, p *Project, id, want int) {
		t.Helper()
		got := 0
		if p != nil {
			for _, s := range p.snapshots() {
				if (id == 0 && s.From == "github") || (id > 0 && s.From == "" && s.Report.Computer == machines[id]) {
					if got != 0 {
						t.Fatal("duplicate source")
					}
					if _, err := fmt.Sscan(s.Report.Project, &got); err != nil {
						t.Fatal(err)
					}
				}
			}
		}
		if got != want {
			t.Fatalf("source mismatch at %d got %d want %d", id, got, want)
		}
	}
	rows := 0
	for _, line := range strings.Split(strings.TrimSpace(string(raw)), "\n") {
		var a, b, i, kept, after int
		if n, _ := fmt.Sscanf(line, "report %d %d %d %d %d", &a, &b, &i, &kept, &after); n != 5 {
			t.Fatal(line)
		}
		call := originAPI(t, t.TempDir())
		for revision, id := range []int{a, b} {
			from := ""
			if id == 0 {
				from = "github"
			}
			r := strings.Replace(report, `"project":"shop"`, fmt.Sprintf(`"project":"%d","computer":%q`, revision+1, machines[id]), 1)
			if w := call("PUT", "o1", from, r); w.Code != 204 {
				t.Fatal(w.Code)
			}
		}
		p := projectOf(t, call("GET", "o1", "", ""))
		check(t, &p, i, kept)
		if w := call("DELETE", "o1", "github", ""); w.Code != 204 {
			t.Fatal(w.Code)
		}
		w := call("GET", "o1", "", "")
		if w.Code == 404 && a == 0 && b == 0 {
			check(t, nil, i, after)
		} else {
			p = projectOf(t, w)
			check(t, &p, i, after)
		}
		rows++
	}
	if rows != 27 {
		t.Fatal(rows)
	}
}
func TestDistinctMachinesSurviveRestartAndCompetingWrites(t *testing.T) {
	folder := t.TempDir()
	call := originAPI(t, folder)
	var wg sync.WaitGroup
	for _, id := range []string{"work", "home"} {
		wg.Go(func() {
			for range 8 {
				if w := call("PUT", "o1", "", sampleSource(id, id)); w.Code != 204 {
					t.Error(w.Code)
				}
			}
		})
	}
	wg.Wait()
	call = originAPI(t, folder)
	p := projectOf(t, call("GET", "o1", "", ""))
	if len(p.Others) != 1 || p.Report.Computer == p.Others[0].Report.Computer || p.Source == p.Others[0].Source {
		t.Fatal("lost an origin")
	}
	if w := call("GET", "o2", "", ""); w.Code != 404 {
		t.Fatal("team leak")
	}
	before := call("GET", "o1", "", "").Body.Bytes()
	if w := call("PUT", "o1", "", `{"schema":99}`); w.Code != 400 {
		t.Fatal(w.Code)
	}
	if !bytes.Equal(before, call("GET", "o1", "", "").Body.Bytes()) {
		t.Fatal("failed write changed reports")
	}
}
func TestOldProjectAndLimit(t *testing.T) {
	folder := t.TempDir()
	call := originAPI(t, folder)
	old := api.Folder(folder).For("o1")
	if err := old.Write(old.Path("shop.json"), []byte("{}\n"+`{"id":"shop","from":"","sent_at":"2026-12-26T12:00:00Z","report":{"schema":2,"project":"old","computer":"desk"}}`+"\n")); err != nil {
		t.Fatal(err)
	}
	if w := call("PUT", "o1", "", sampleSource("two", "2")); w.Code != 204 {
		t.Fatal(w.Code)
	}
	p := projectOf(t, call("GET", "o1", "", ""))
	if len(p.Others) != 1 || p.Others[0].Report.Project != "old" {
		t.Fatal("old record lost")
	}
	for i := 2; i < 32; i++ {
		if w := call("PUT", "o1", "", sampleSource(fmt.Sprint(i), "new")); w.Code != 204 {
			t.Fatal(i, w.Code)
		}
	}
	if w := call("PUT", "o1", "", sampleSource("33", "new")); w.Code != 413 {
		t.Fatal("source overflow", w.Code)
	}
	if w := call("PUT", "o1", "", sampleSource("desk", "replace")); w.Code != 204 {
		t.Fatal("replacement refused at limit", w.Code)
	}
	if p := projectOf(t, call("GET", "o1", "", "")); len(p.Others) != 31 || p.Report.Computer != "desk" {
		t.Fatal("wrong sources at limit")
	}
}

// A record of gal 0.9.3 has no computer's name. The next report that names its computer takes its place: nothing else
// could ever replace it, and its findings would stay counted. One that GitHub sent stays.
func TestUnnamedReportIsReplaced(t *testing.T) {
	for from, kept := range map[string]int{"": 0, api.AtGitHub: 1} {
		folder := t.TempDir()
		call := originAPI(t, folder)
		old := api.Folder(folder).For("o1")
		record := fmt.Sprintf(`{"id":"shop","from":%q,"sent_at":"2026-12-26T12:00:00Z","report":{"schema":2,"project":"old"}}`, from)
		if err := old.Write(old.Path("shop.json"), []byte("{}\n"+record+"\n")); err != nil {
			t.Fatal(err)
		}
		if w := call("PUT", "o1", "", sampleSource("desk", "new")); w.Code != 204 {
			t.Fatal(w.Code)
		}
		if p := projectOf(t, call("GET", "o1", "", "")); p.Report.Computer != "desk" || len(p.Others) != kept {
			t.Fatalf("from %q: %d other reports, want %d", from, len(p.Others), kept)
		}
	}
}
