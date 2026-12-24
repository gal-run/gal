package main

import (
	"encoding/json"
	"fmt"
	"net/http"
	"net/http/httptest"
	"os"
	"strings"
	"sync"
	"testing"
	"time"

	"github.com/gal-run/gal/products/gal/services/internal/api"
)

var start = time.Date(2027, 3, 1, 23, 59, 0, 0, time.UTC)

type server struct {
	t      *testing.T
	h      http.Handler
	now    *time.Time
	folder api.Folder
}

func open(t *testing.T) server {
	now, folder := start, api.Folder(t.TempDir())
	return server{t, newHandler(service{folder, func() time.Time { return now }, &sync.Mutex{}}, ""), &now, folder}
}

func (s server) do(method, path, body string) (int, string) {
	w := httptest.NewRecorder()
	s.h.ServeHTTP(w, httptest.NewRequest(method, "http://localhost"+path, strings.NewReader(body)))
	return w.Code, w.Body.String()
}

func (s server) put(decisions string) {
	s.t.Helper()
	if code, said := s.do("PUT", "/v1/decisions/shop", `{"schema":1,"project":"shop","computer":"laptop","decisions":`+decisions+`}`); code != 204 {
		s.t.Fatalf("%d %s", code, said)
	}
}

func (s server) get() Project {
	s.t.Helper()
	code, body := s.do("GET", "/v1/decisions/shop", "")
	var p Project
	if err := json.Unmarshal([]byte(body), &p); code != 200 || err != nil {
		s.t.Fatal(code, body, err)
	}
	return p
}

// Theorem 10: nothing is let through without an owner and a date that isn't over. A date that is over asks a person.
func TestWhatADecisionAnswersToday(t *testing.T) {
	for _, c := range []struct {
		d            Decision
		today, state string
	}{
		{Decision{Verdict: "deny"}, "deny", noOwner},
		{Decision{Verdict: "deny", Owner: "Dana"}, "deny", inForce},
		{Decision{Verdict: "deny", Owner: "Dana", Until: "2027-03-01"}, "deny", endsSoon},
		{Decision{Verdict: "deny", Owner: "Dana", Until: "2027-03-31"}, "deny", endsSoon},
		{Decision{Verdict: "deny", Owner: "Dana", Until: "2027-04-01"}, "deny", inForce},
		{Decision{Verdict: "deny", Owner: "Dana", Until: "2027-02-28"}, "ask", ended},
		{Decision{Verdict: "allow", Owner: "Dana", Until: "2027-06-01"}, "allow", inForce},
		{Decision{Verdict: "allow", Until: "2027-06-01"}, "ask", noOwner},
		{Decision{Verdict: "allow", Owner: "Dana"}, "ask", inForce},
		{Decision{Verdict: "allow", Owner: "Dana", Until: "2027-02-28"}, "ask", ended},
	} {
		if got := standing(c.d, start); got.Today != c.today || got.State != c.state {
			t.Errorf("%+v: %s, %s; want %s, %s", c.d, got.Today, got.State, c.today, c.state)
		}
	}
}

func TestEveryChangeIsWrittenDownAndSealed(t *testing.T) {
	s := open(t)
	s.put(`[{"rule":"a","verdict":"deny"},{"rule":"b","verdict":"ask"}]`)
	s.put(`[{"rule":"a","verdict":"deny"},{"rule":"b","verdict":"ask"}]`)
	if got := s.get().Record; len(got) != 2 {
		t.Fatal("nothing changed, so nothing is added", got)
	}
	s.put(`[{"rule":"a","verdict":"ask","owner":"Dana"}]`)
	p := s.get()
	if !p.Sealed || len(p.Record) != 4 || p.Record[0].Rule != "b" || p.Record[0].After != nil || p.Record[1].Before.Verdict != "deny" || p.Record[1].After.Owner != "Dana" || p.Record[1].From != "laptop" {
		t.Fatalf("%+v", p)
	}
	// Somebody changes an old line, or takes one out.
	path := s.folder.Path("shop.json")
	raw, err := os.ReadFile(path)
	if err != nil {
		t.Fatal(err)
	}
	var k kept
	for name, change := range map[string]func(){
		"changed":   func() { k.Record[0].After.Verdict = "allow" },
		"taken out": func() { k.Record = k.Record[1:] },
		"renamed":   func() { k.Record[1].From = "nobody" },
	} {
		k = kept{}
		if err := json.Unmarshal(raw, &k); err != nil {
			t.Fatal(err)
		}
		change()
		if sealed(k.Record) {
			t.Error("the record still looks whole after a line was " + name)
		}
	}
}

// Theorem 11: what only makes it stricter needs nobody's yes, so the record says which changes don't.
func TestAChangeThatLetsMoreThroughIsMarked(t *testing.T) {
	d := func(verdict, until string) *Decision {
		return &Decision{Rule: "a", Verdict: verdict, Owner: "Dana", Until: until}
	}
	nobodys := &Decision{Rule: "a", Verdict: "allow", Until: "2027-06-01"}
	for name, c := range map[string]struct {
		before, after *Decision
		looser        bool
	}{
		"a new refusal":                  {nil, d("deny", ""), false},
		"a new permission":               {nil, d("allow", "2027-06-01"), true},
		"a refusal goes":                 {d("deny", ""), nil, true},
		"a question goes":                {d("ask", ""), nil, true},
		"a permission goes":              {d("allow", "2027-06-01"), nil, false},
		"deny to ask":                    {d("deny", ""), d("ask", ""), true},
		"allow to ask":                   {d("allow", "2027-06-01"), d("ask", ""), false},
		"a program decides instead":      {d("deny", ""), d("program", ""), true},
		"a permission lasts longer":      {d("allow", "2027-06-01"), d("allow", "2027-07-01"), true},
		"a permission ends sooner":       {d("allow", "2027-06-01"), d("allow", "2027-05-01"), false},
		"a refusal gets an end":          {d("deny", ""), d("deny", "2027-06-01"), true},
		"a refusal lasts longer":         {d("deny", "2027-06-01"), d("deny", ""), false},
		"a question gets an end":         {d("ask", ""), d("ask", "2027-06-01"), false},
		"a permission without an owner":  {nil, nobodys, false},
		"a permission gets an owner":     {nobodys, d("allow", "2027-06-01"), true},
		"a permission gets a date":       {d("allow", ""), d("allow", "2027-06-01"), true},
		"a permission loses its owner":   {d("allow", "2027-06-01"), nobodys, false},
		"a refusal becomes nobody's yes": {d("deny", ""), nobodys, true},
		"one that never counted goes":    {nobodys, nil, false},
		"only another owner":             {&Decision{Verdict: "deny", Owner: "Dana"}, &Decision{Verdict: "deny", Owner: "Noa"}, false},
	} {
		if got := looser(c.before, c.after); got != c.looser {
			t.Errorf("%s: %v", name, got)
		}
	}
	s := open(t)
	s.put(`[{"rule":"a","verdict":"deny"}]`)
	s.put(`[]`)
	if r := s.get().Record; !r[0].Looser || r[1].Looser {
		t.Fatal(r)
	}
}

// Many computers send at once: no line of the record is lost, and it stays whole.
func TestThoseWhoSendAtOnceDontLoseALine(t *testing.T) {
	s := open(t)
	s.put(`[]`)
	var all sync.WaitGroup
	for i := range 40 {
		all.Go(func() {
			body := fmt.Sprintf(`{"schema":1,"project":"shop","computer":"c%d","decisions":[{"rule":"r%d","verdict":"deny"}]}`, i, i)
			if code, said := s.do("PUT", "/v1/decisions/shop", body); code != 204 {
				t.Error(code, said)
			}
		})
	}
	all.Wait()
	// The first adds one rule, and each of the others adds its own and takes away the one before.
	if p := s.get(); !p.Sealed || len(p.Record) != 79 {
		t.Fatal(p.Sealed, len(p.Record))
	}
}

func TestTheListSaysWhatNeedsSomebody(t *testing.T) {
	s := open(t)
	s.put(`[{"rule":"a","verdict":"deny"},{"rule":"b","verdict":"ask","owner":"Dana","until":"2027-01-01"},{"rule":"c","verdict":"ask","owner":"Dana","until":"2027-03-02"}]`)
	code, body := s.do("GET", "/v1/decisions", "")
	var lines []Line
	if err := json.Unmarshal([]byte(body), &lines); code != 200 || err != nil || len(lines) != 1 {
		t.Fatal(code, body, err)
	}
	if l := lines[0]; l.Rules != 3 || l.NoOwner != 1 || l.Ended != 1 || l.EndsSoon != 1 {
		t.Fatalf("%+v", l)
	}
}

func TestOnlyDecisionsComeIn(t *testing.T) {
	s := open(t)
	for name, decisions := range map[string]string{
		"a field more":    `[{"rule":"a","verdict":"deny","text":"x"}]`,
		"no name":         `[{"rule":"","verdict":"deny"}]`,
		"a name twice":    `[{"rule":"a","verdict":"deny"},{"rule":"a","verdict":"ask"}]`,
		"another word":    `[{"rule":"a","verdict":"maybe"}]`,
		"no date":         `[{"rule":"a","verdict":"deny","until":"soon"}]`,
		"a text too long": `[{"rule":"` + strings.Repeat("x", api.Longest+1) + `","verdict":"deny"}]`,
	} {
		if code, said := s.do("PUT", "/v1/decisions/shop", `{"schema":1,"project":"shop","computer":"laptop","decisions":`+decisions+`}`); code != 400 {
			t.Errorf("%s: %d %s", name, code, said)
		}
	}
	if code, _ := s.do("GET", "/v1/decisions/shop", ""); code != 404 {
		t.Fatal("something that was refused was kept")
	}
}

func TestAnotherSiteCannotWriteThroughABrowserHere(t *testing.T) {
	s := open(t)
	req := httptest.NewRequest("PUT", "http://localhost/v1/decisions/shop", strings.NewReader(`{"schema":1,"project":"shop","computer":"laptop","decisions":[]}`))
	req.Header.Set("Sec-Fetch-Site", "cross-site")
	w := httptest.NewRecorder()
	s.h.ServeHTTP(w, req)
	if w.Code != 403 {
		t.Fatal(w.Code, w.Body)
	}
}

func TestOnlyWhatWasReadAtGitHubIsTakenAway(t *testing.T) {
	s := open(t)
	ask := func(method, from, computer string) (int, Project) {
		r := httptest.NewRequest(method, "http://127.0.0.1/v1/decisions/shop", strings.NewReader(`{"schema":1,"project":"shop","computer":"`+computer+`","decisions":[{"rule":"secrets/*","verdict":"deny","owner":"Dana"}]}`))
		if from != "" {
			r.Header.Set(api.From, from)
		}
		w := httptest.NewRecorder()
		s.h.ServeHTTP(w, r)
		var p Project
		json.Unmarshal(w.Body.Bytes(), &p)
		return w.Code, p
	}
	// After each step: how many rules there are, and how many lines the record has. It never gets shorter (formal/Reports.lean of repositories-api).
	for n, step := range []struct {
		method, from         string
		want, rules, changes int
	}{
		{"DELETE", "github", 204, 0, 0},
		{"PUT", "github", 204, 1, 1}, {"DELETE", "", 405, 1, 1}, {"DELETE", "github", 204, 0, 2}, {"DELETE", "github", 204, 0, 2},
		{"PUT", "github", 204, 1, 3}, {"PUT", "", 204, 1, 3}, {"DELETE", "github", 204, 1, 3},
	} {
		if got, _ := ask(step.method, step.from, "GitHub"); got != step.want {
			t.Errorf("%d: %s from %q = %d, want %d", n, step.method, step.from, got, step.want)
		}
		code, p := ask("GET", "", "")
		if there := n > 0; (code == 200) != there || len(p.Decisions) != step.rules || len(p.Record) != step.changes || p.Sealed != there {
			t.Errorf("%d: after %s from %q: %d %+v", n, step.method, step.from, code, p)
		}
	}
}
