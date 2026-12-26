package main

import (
	"encoding/json"
	"errors"
	"fmt"
	"net/http"
	"net/http/httptest"
	"os"
	"slices"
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

// watch puts what one computer knows about Claude Code into a report. A time is how long before `start` it was, and below zero there is none.
func watch(report string, asked, alone time.Duration, refusals int) string {
	at := func(d time.Duration) string {
		if d < 0 {
			return "null"
		}
		return fmt.Sprint(start.Add(-d).Unix())
	}
	return strings.TrimSuffix(report, "}") + fmt.Sprintf(`,"watch":[{"id":"claude-code","name":"Claude Code","asked":%s,"refused":%s,"refusals":%d,"alone":%s}]}`, at(asked), at(asked), refusals, at(alone))
}

func (r register_) guards() []string {
	r.t.Helper()
	code, body := r.do("GET", "/v1/proofs/shop", "")
	var p Project
	if err := json.Unmarshal([]byte(body), &p); code != 200 || err != nil {
		r.t.Fatal(code, body, err)
	}
	var all []string
	for _, g := range p.Guards {
		all = append(all, strings.TrimSuffix(fmt.Sprintf("%s | %s | %s | %d | %s", g.Computer, g.Agent, g.Asks, g.Refusals, g.Why), " | "))
	}
	return all
}

// Theorem 2: a guard that is switched off doesn't say so. The agent's own list does, and then nobody knows what still holds.
func TestAnAgentThatDoesntAskIsNamed(t *testing.T) {
	r := open_(t, "")
	report := proof("laptop", "r1", "r1", start, "yes", "yes")
	r.put("a1", watch(report, time.Hour, -1, 3))
	equal(t, r.guards(), "laptop | Claude Code | yes | 3")
	equal(t, r.states(), "deny run git push* | laptop | holds", "deny read .env | laptop | holds")
	r.put("a1", watch(report, 2*time.Hour, time.Hour, 3))
	equal(t, r.guards(), "laptop | Claude Code | no | 3 | it worked without asking on 10 January at 11:00 UTC")
	equal(t, r.states(), "deny run git push* | laptop | not known | it worked without asking gal", "deny read .env | laptop | not known | it worked without asking gal")
	_, body := r.do("GET", "/v1/proofs", "")
	var lines []Line
	if err := json.Unmarshal([]byte(body), &lines); err != nil || lines[0].Quiet != 1 || lines[0].Holds != 0 {
		t.Fatal(body, err)
	}
	// It asks again.
	r.put("a1", watch(report, 0, -1, 0))
	equal(t, r.guards(), "laptop | Claude Code | yes | 0")
}

// Theorem 3 for the agents: what was heard too long ago isn't known.
func TestWhatWasHeardLongAgoIsntKnown(t *testing.T) {
	r := open_(t, "")
	never := `{"schema":1,"project":"shop","computer":"laptop","rules":"r1","tried":"","agents":[],"rows":[]}`
	r.put("a1", watch(never, -1, -1, 0))
	equal(t, r.guards(), "laptop | Claude Code | not known | 0 | it hasn't asked yet")
	r.put("a1", watch(never, 7*24*time.Hour, -1, 0))
	equal(t, r.guards(), "laptop | Claude Code | not known | 0 | last asked 7 days ago")
	r.put("a1", watch(never, 0, -1, 0))
	*r.now = start.Add(7*24*time.Hour - time.Second)
	equal(t, r.guards(), "laptop | Claude Code | yes | 0")
	*r.now = start.Add(7 * 24 * time.Hour)
	equal(t, r.guards(), "laptop | Claude Code | not known | 0 | last heard of 7 days ago")
}

func TestOnlyNamesAndAnswersComeIn(t *testing.T) {
	r := open_(t, "")
	good := proof("laptop", "r1", "r1", start, "yes", "yes")
	for name, c := range map[string]struct{ path, body string }{
		"a field more":          {"/v1/proofs/shop/a1", strings.Replace(good, `"schema":1`, `"schema":1,"text":"x"`, 1)},
		"a time to come":        {"/v1/proofs/shop/a1", proof("laptop", "r1", "r1", start.Add(2*time.Hour), "yes", "yes")},
		"no time":               {"/v1/proofs/shop/a1", proof("laptop", "r1", "r1", time.Time{}, "yes", "yes")},
		"another answer":        {"/v1/proofs/shop/a1", proof("laptop", "r1", "r1", start, "maybe", "yes")},
		"a text too long":       {"/v1/proofs/shop/a1", proof(strings.Repeat("x", api.Longest+1), "r1", "r1", start, "yes", "yes")},
		"another schema":        {"/v1/proofs/shop/a1", strings.Replace(good, `"schema":1`, `"schema":2`, 1)},
		"asked in time to come": {"/v1/proofs/shop/a1", strings.Replace(watch(good, 0, -1, 0), `"asked":`, `"asked":9`, 1)},
		"fewer than none":       {"/v1/proofs/shop/a1", watch(good, 0, -1, -1)},
		"no agent at all":       {"/v1/proofs/shop/a1", `{"schema":1,"project":"shop","computer":"laptop","rules":"r1","tried":"","agents":[],"rows":[],"watch":[]}`},
		"a hidden computer":     {"/v1/proofs/shop/.a1", good},
		"a hidden project":      {"/v1/proofs/.shop/a1", good},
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

func TestAFullTeamHearsIt(t *testing.T) {
	folder := api.Folder(t.TempDir())
	h := newHandler(service{folder, 7, func() time.Time { return start }}, "")
	full := folder.For("o1")
	if err := errors.Join(os.MkdirAll(string(full), 0o700), os.WriteFile(full.Path("rest"), nil, 0o600), os.Truncate(full.Path("rest"), 64<<20)); err != nil {
		t.Fatal(err)
	}
	for team, want := range map[string]int{"o1": 413, "o2": 204} {
		r, w := httptest.NewRequest("PUT", "http://localhost/v1/proofs/shop/laptop", strings.NewReader(proof("laptop", "x", "x", start, "yes", "yes"))), httptest.NewRecorder()
		r.Header.Set(api.Team, team)
		h.ServeHTTP(w, r)
		if w.Code != want {
			t.Errorf("%s: %d %s", team, w.Code, w.Body)
		}
	}
}

// The team sees what was refused: when, on which computer, in which agent and by which rules, the newest first.
func TestWhatWasRefusedIsListed(t *testing.T) {
	r := open_(t, "")
	report := func(computer string, which ...string) string {
		return strings.TrimSuffix(proof(computer, "r1", "r1", start, "yes", "yes"), "}") +
			`,"watch":[{"id":"claude-code","name":"Claude Code","asked":null,"refused":null,"refusals":0,"alone":null,"which":[` + strings.Join(which, ",") + `]}]}`
	}
	one := func(before time.Duration, rule string) string {
		return fmt.Sprintf(`{"at":%d,"rules":[%q]}`, start.Add(-before).Unix(), rule)
	}
	list := func() []string {
		t.Helper()
		code, body := r.do("GET", "/v1/proofs/shop", "")
		var p Project
		if err := json.Unmarshal([]byte(body), &p); code != 200 || err != nil {
			t.Fatal(code, body, err)
		}
		var all []string
		for _, x := range p.Refused {
			all = append(all, x.At.Format("15:04")+" | "+x.Computer+" | "+x.Agent+" | "+strings.Join(x.Rules, "; "))
		}
		return all
	}
	r.put("a1", report("laptop", one(time.Hour, "deny run git push*"), one(7*24*time.Hour, "too old to matter")))
	r.put("b2", report("tower", one(time.Minute, "deny read .env")))
	equal(t, list(), "11:59 | tower | Claude Code | deny read .env", "11:00 | laptop | Claude Code | deny run git push*")
	// Only the rules' names come in, never what was refused, and only so many.
	for name, body := range map[string]string{
		"the command":      report("laptop", fmt.Sprintf(`{"at":%d,"rules":["r"],"command":"cat .env"}`, start.Unix())),
		"a rule too long":  report("laptop", one(0, strings.Repeat("x", api.Longest+1))),
		"a time to come":   report("laptop", one(-2*time.Hour, "r")),
		"no time":          report("laptop", `{"rules":["r"]}`),
		"no rule":          report("laptop", fmt.Sprintf(`{"at":%d,"rules":[]}`, start.Unix())),
		"no list of rules": report("laptop", fmt.Sprintf(`{"at":%d}`, start.Unix())),
		"too many":         report("laptop", slices.Repeat([]string{one(0, "r")}, 21)...),
		"too many rules":   report("laptop", fmt.Sprintf(`{"at":%d,"rules":[%s"r"]}`, start.Unix(), strings.Repeat(`"r",`, 100))),
	} {
		if code, said := r.do("PUT", "/v1/proofs/shop/a1", body); code != 400 {
			t.Errorf("%s: %d %s", name, code, said)
		}
	}
	// A team with much to say gets the last hundred.
	for i := range 6 {
		r.put(fmt.Sprintf("c%d", i), report(fmt.Sprintf("c%d", i), slices.Repeat([]string{one(time.Duration(i)*time.Second, "r")}, 20)...))
	}
	if all := list(); len(all) != 100 {
		t.Fatal(len(all))
	}
}
