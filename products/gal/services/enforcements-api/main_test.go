package main

import (
	"encoding/json"
	"fmt"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"

	"github.com/gal-run/gal/products/gal/services/internal/api"
)

var start = time.Date(2027, 1, 10, 12, 0, 0, 0, time.UTC)

type register_ struct {
	t   *testing.T
	h   http.Handler
	now *time.Time
}

func open_(t *testing.T, token string) register_ {
	now := start
	return register_{t, newHandler(service{api.Folder(t.TempDir()), 7, func() time.Time { return now }}, token), &now}
}

func (r register_) do(method, path, body string) (int, string) {
	req := httptest.NewRequest(method, "http://localhost"+path, strings.NewReader(body))
	w := httptest.NewRecorder()
	r.h.ServeHTTP(w, req)
	return w.Code, w.Body.String()
}

// proof is a report of one computer: what it saw for two rules in Claude Code, when, and with which rules.
func proof(computer, rules, tried string, at time.Time, push, read string) string {
	return fmt.Sprintf(`{"schema":1,"project":"shop","computer":%q,"rules":%q,"tried":%q,"agents":[{"id":"claude-code","name":"Claude Code","at":%d}],
"rows":[{"name":"deny run git push*","files":1,"agents":{"claude-code":{"answer":%q}}},{"name":"deny read .env","files":1,"agents":{"claude-code":{"answer":%q}}}]}`,
		computer, rules, tried, at.Unix(), push, read)
}

func (r register_) put(computer, body string) {
	r.t.Helper()
	if code, said := r.do("PUT", "/v1/proofs/shop/"+computer, body); code != 204 {
		r.t.Fatalf("%d %s", code, said)
	}
}

// states is every state as "rule | computer | state | why".
func (r register_) states() []string {
	r.t.Helper()
	code, body := r.do("GET", "/v1/proofs/shop", "")
	var p Project
	if err := json.Unmarshal([]byte(body), &p); code != 200 || err != nil {
		r.t.Fatal(code, body, err)
	}
	var all []string
	for _, rule := range p.Rules {
		for _, s := range rule.States {
			all = append(all, strings.TrimSuffix(rule.Name+" | "+s.Computer+" | "+s.State+" | "+s.Why, " | "))
		}
	}
	return all
}

func equal(t *testing.T, got []string, want ...string) {
	t.Helper()
	if strings.Join(got, "\n") != strings.Join(want, "\n") {
		t.Fatalf("got:\n%s\nwant:\n%s", strings.Join(got, "\n"), strings.Join(want, "\n"))
	}
}

func TestARuleHoldsOnlyAsFarAsATrySawIt(t *testing.T) {
	r := open_(t, "")
	r.put("a1", proof("laptop", "r1", "r1", start, "yes", "partly"))
	equal(t, r.states(), "deny run git push* | laptop | holds", "deny read .env | laptop | partly")
	r.put("a1", proof("laptop", "r1", "r1", start, "no", "not known"))
	equal(t, r.states(), "deny run git push* | laptop | doesn't hold", "deny read .env | laptop | not known")
}

// Theorem 3: a register says that a guard is on only if it has a report that isn't older than it allows.
func TestATryCountsForSomeDaysOnly(t *testing.T) {
	r := open_(t, "")
	r.put("a1", proof("laptop", "r1", "r1", start, "yes", "yes"))
	*r.now = start.Add(7*24*time.Hour - time.Second)
	equal(t, r.states(), "deny run git push* | laptop | holds", "deny read .env | laptop | holds")
	*r.now = start.Add(7 * 24 * time.Hour)
	equal(t, r.states(), "deny run git push* | laptop | not known | last tried 7 days ago", "deny read .env | laptop | not known | last tried 7 days ago")
}

func TestATryWithOtherRulesSaysNothing(t *testing.T) {
	r := open_(t, "")
	r.put("a1", proof("laptop", "r1", "r1", start, "yes", "yes"))
	*r.now = start.Add(time.Minute)
	// The second computer has newer rules, so what the first one saw is about rules that are no longer the valid ones.
	r.put("b2", proof("tower", "r2", "r2", start, "yes", "no"))
	equal(t, r.states(), "deny run git push* | tower | holds", "deny run git push* | laptop | not known | the rules have changed since it was tried",
		"deny read .env | tower | doesn't hold", "deny read .env | laptop | not known | the rules have changed since it was tried")
	// Rules that changed on the computer itself after its last try.
	r.put("b2", proof("tower", "r3", "r2", start, "yes", "yes"))
	for _, state := range r.states() {
		if !strings.Contains(state, "the rules have changed") {
			t.Fatal(state)
		}
	}
}

func TestTheListCountsWhatHoldsAndWhatDoesnt(t *testing.T) {
	r := open_(t, "")
	r.put("a1", proof("laptop", "r1", "r1", start, "yes", "no"))
	r.put("b2", proof("tower", "r1", "r1", start, "partly", "not known"))
	code, body := r.do("GET", "/v1/proofs", "")
	var lines []Line
	if err := json.Unmarshal([]byte(body), &lines); code != 200 || err != nil || len(lines) != 1 {
		t.Fatal(code, body, err)
	}
	if l := lines[0]; l.ID != "shop" || l.Computers != 2 || l.Holds != 1 || l.Open != 2 || l.Unknown != 1 {
		t.Fatalf("%+v", l)
	}
}

func TestOnlyNamesAndAnswersComeIn(t *testing.T) {
	r := open_(t, "")
	good := proof("laptop", "r1", "r1", start, "yes", "yes")
	for name, c := range map[string]struct{ path, body string }{
		"a field more":      {"/v1/proofs/shop/a1", strings.Replace(good, `"schema":1`, `"schema":1,"text":"x"`, 1)},
		"a time to come":    {"/v1/proofs/shop/a1", proof("laptop", "r1", "r1", start.Add(2*time.Hour), "yes", "yes")},
		"no time":           {"/v1/proofs/shop/a1", proof("laptop", "r1", "r1", time.Time{}, "yes", "yes")},
		"another answer":    {"/v1/proofs/shop/a1", proof("laptop", "r1", "r1", start, "maybe", "yes")},
		"a text too long":   {"/v1/proofs/shop/a1", proof(strings.Repeat("x", api.Longest+1), "r1", "r1", start, "yes", "yes")},
		"another schema":    {"/v1/proofs/shop/a1", strings.Replace(good, `"schema":1`, `"schema":2`, 1)},
		"a hidden computer": {"/v1/proofs/shop/.a1", good},
		"a hidden project":  {"/v1/proofs/.shop/a1", good},
	} {
		if code, said := r.do("PUT", c.path, c.body); code != 400 {
			t.Errorf("%s: %d %s", name, code, said)
		}
	}
	if code, _ := r.do("GET", "/v1/proofs/shop", ""); code != 404 {
		t.Fatal("something that was refused was kept")
	}
}

func TestWithATokenOnlyThoseWhoHaveIt(t *testing.T) {
	r := open_(t, "secret")
	if code, _ := r.do("GET", "/v1/proofs", ""); code != 401 {
		t.Fatal(code)
	}
	if code, _ := r.do("PUT", "/v1/proofs/shop/a1", proof("laptop", "r1", "r1", start, "yes", "yes")); code != 401 {
		t.Fatal(code)
	}
}

func TestAnotherSiteCannotWriteThroughABrowserHere(t *testing.T) {
	r := open_(t, "")
	req := httptest.NewRequest("PUT", "http://localhost/v1/proofs/shop/a1", strings.NewReader(proof("laptop", "r1", "r1", start, "yes", "yes")))
	req.Header.Set("Sec-Fetch-Site", "cross-site")
	w := httptest.NewRecorder()
	r.h.ServeHTTP(w, req)
	if w.Code != 403 {
		t.Fatal(w.Code, w.Body)
	}
}
