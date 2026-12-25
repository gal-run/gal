package main

import (
	"encoding/json"
	"flag"
	"io"
	"net/http"
	"net/http/httptest"
	"net/url"
	"os"
	"path/filepath"
	"regexp"
	"slices"
	"strings"
	"sync"
	"testing"
	"time"

	"github.com/gal-run/gal/products/gal/services/internal/api"
)

// keep writes the document of the tests to a file, so that it can be compared with the form that NIST gives out.
var keep = flag.String("keep", "", "write the assessment results of the tests to this file")

var (
	day   = time.Date(2027, 3, 1, 12, 0, 0, 0, time.UTC)
	tried = day.AddDate(0, 0, -2)
)

func at(computer, state, why string) State {
	return State{Computer: computer, Agent: "Claude Code", State: state, Why: why, TriedAt: tried}
}

// Chapter 14: what holds, what doesn't and what nobody knows are never mixed up, and the worst of the three is the answer.
func TestADecisionHoldsOnlyIfEveryRuleOfItWasSeenToHold(t *testing.T) {
	yes, no, dark := at("laptop", holds, ""), at("server", "open", "it was read"), at("server", unknown, "there is another Claude Code since it was tried")
	for name, c := range map[string]struct {
		decisions []Decision
		rules     []Seen
		want      string
	}{
		"held everywhere":            {[]Decision{{Rule: "run git push", Ref: "R-1"}}, []Seen{{"deny run git push", []State{yes, yes}}}, holds},
		"open on one computer":       {[]Decision{{Rule: "run git push", Ref: "R-1"}}, []Seen{{"deny run git push", []State{yes, no}}}, open},
		"not known on one computer":  {[]Decision{{Rule: "run git push", Ref: "R-1"}}, []Seen{{"deny run git push", []State{yes, dark}}}, unknown},
		"open is worse":              {[]Decision{{Rule: "run git push", Ref: "R-1"}}, []Seen{{"deny run git push", []State{no, dark}}}, open},
		"partly isn't whole":         {[]Decision{{Rule: "read keys", Ref: "R-1"}}, []Seen{{"deny read keys", []State{at("laptop", "partly", "a script can")}}}, open},
		"nobody has tried it":        {[]Decision{{Rule: "run git push", Ref: "R-1"}}, nil, unknown},
		"tried without an answer":    {[]Decision{{Rule: "run git push", Ref: "R-1"}}, []Seen{{"deny run git push", nil}}, unknown},
		"another rule holds":         {[]Decision{{Rule: "run git push", Ref: "R-1"}}, []Seen{{"deny run git pull", []State{yes}}}, unknown},
		"one of its two rules":       {[]Decision{{Rule: "read a", Ref: "R-1"}, {Rule: "read b", Ref: "R-1"}}, []Seen{{"deny read a", []State{yes}}}, unknown},
		"two with the same words":    {[]Decision{{Rule: "read a", Ref: "R-1"}, {Rule: "read a (2)", Ref: "R-1"}}, []Seen{{"deny read a", []State{yes}}, {"ask read a", []State{yes}}}, holds},
		"only one of the two":        {[]Decision{{Rule: "read a", Ref: "R-1"}, {Rule: "read a (2)", Ref: "R-1"}}, []Seen{{"deny read a", []State{yes}}}, unknown},
		"its last day is over":       {[]Decision{{Rule: "run git push", Ref: "R-1", State: "ended", Until: "2027-02-01"}}, []Seen{{"deny run git push", []State{yes}}}, open},
		"a judge, after an action":   {[]Decision{{Rule: "write *.md, after read keys", Ref: "R-1"}}, []Seen{{"judge write *.md, after read keys", []State{yes}}}, holds},
		"a rule about everything":    {[]Decision{{Rule: "everything", Ref: "R-1"}}, []Seen{{"ask", []State{yes}}}, holds},
		"the words of another state": {[]Decision{{Rule: "run git push", Ref: "R-1"}}, []Seen{{"deny run git push", []State{at("laptop", "something new", "")}}}, open},
	} {
		e := gather("shop", "shop", 30, c.decisions, c.rules, nil)
		if len(e.Findings) != 1 || e.Findings[0].State != c.want || (c.want == holds) != (len(e.Findings[0].Why) == 0) {
			t.Errorf("%s: %+v, want %s", name, e.Findings, c.want)
		}
	}
}

// An agent that works somewhere else, or that doesn't ask, can't be left out of the answer.
func TestAnAgentThatWasntTriedOrDoesntAskIsntCovered(t *testing.T) {
	decisions, rules := []Decision{{Rule: "run git push", Ref: "R-1"}}, []Seen{{"deny run git push", []State{at("laptop", holds, "")}}}
	for _, c := range []struct {
		computer, agent, asks, want string
	}{
		{"laptop", "Claude Code", "yes", holds}, {"laptop", "Claude Code", unknown, holds}, {"laptop", "Claude Code", "no", unknown},
		{"laptop", "Codex", "yes", unknown}, {"server", "Claude Code", "no", unknown}, {"server", "Claude Code", unknown, holds},
	} {
		if e := gather("shop", "shop", 30, decisions, rules, []Guard{{Computer: c.computer, Agent: c.agent, Asks: c.asks}}); e.Findings[0].State != c.want {
			t.Errorf("%+v: %+v", c, e.Findings[0])
		}
	}
}

// whole is a project with one of each.
func whole() Evidence {
	asked := day.Add(-time.Hour)
	return gather("shop", "The shop", 30, []Decision{
		{Rule: "read keys/**", Ref: "AC.7", Owner: "Dana", Until: "2027-09-01"},
		{Rule: "run git push", Ref: "12/b", Owner: "Dana"},
		{Rule: "connect", Ref: "R-3"},
		{Rule: "run rm"},
	}, []Seen{
		{"deny read keys/**", []State{at("laptop", holds, ""), at("server", holds, "")}},
		{"deny run git push", []State{at("laptop", "open", "it ran\n  anyway")}},
		{"say \"Use pnpm.\"", []State{at("laptop", unknown, "it didn't come to it")}},
	}, []Guard{{Computer: "laptop", Agent: "Claude Code", Asks: "yes", AskedAt: &asked, Refusals: 3, SentAt: day}, {Computer: "server", Agent: "Codex", Asks: unknown, Why: "it hasn't asked in the last days", SentAt: day}})
}

func TestTheDocumentSaysWhatIsKnownAndNoMore(t *testing.T) {
	raw, err := json.MarshalIndent(results(whole(), day), "", "  ")
	if err != nil {
		t.Fatal(err)
	}
	if *keep != "" {
		if err := os.WriteFile(*keep, raw, 0o600); err != nil {
			t.Fatal(err)
		}
	}
	var doc struct {
		Results struct {
			UUID    string
			Results []struct {
				Start, End   string
				Observations []struct{ UUID, Title, Description, Collected, Expires string }
				Findings     []struct {
					Title  string
					Target struct {
						ID     string `json:"target-id"`
						Status struct{ State, Reason, Remarks string }
					}
					Related []struct {
						UUID string `json:"observation-uuid"`
					} `json:"related-observations"`
				}
			}
		} `json:"assessment-results"`
	}
	if err := json.Unmarshal(raw, &doc); err != nil {
		t.Fatal(err)
	}
	one := doc.Results.Results[0]
	var got []string
	for _, f := range one.Findings {
		got = append(got, strings.Join([]string{f.Title, f.Target.ID, f.Target.Status.State, f.Target.Status.Reason, f.Target.Status.Remarks}, "|"))
		for _, r := range f.Related {
			if !slices.ContainsFunc(one.Observations, func(o struct{ UUID, Title, Description, Collected, Expires string }) bool { return o.UUID == r.UUID }) {
				t.Errorf("%s names an observation that isn't there", f.Title)
			}
		}
	}
	want := []string{"12/b|_12_b|not-satisfied|fail|deny run git push in Claude Code on laptop: it ran anyway", "AC.7|AC.7|satisfied|pass|", "R-3|R-3|not-satisfied|other|connect: nobody has tried it"}
	if !slices.Equal(got, want) {
		t.Errorf("%q", got)
	}
	if one.Start != "2027-02-27T12:00:00Z" || one.End != "2027-03-01T12:00:00Z" || len(one.Observations) != 6 {
		t.Errorf("%s to %s, %d observations", one.Start, one.End, len(one.Observations))
	}
	form := regexp.MustCompile(`^[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$`)
	seen := map[string]bool{}
	for _, o := range one.Observations {
		if !form.MatchString(o.UUID) || seen[o.UUID] || o.Description == "" {
			t.Errorf("%+v", o)
		}
		seen[o.UUID] = true
	}
	if first := one.Observations[0]; first.Collected != "2027-02-27T12:00:00Z" || first.Expires != "2027-03-29T12:00:00Z" {
		t.Errorf("%+v", first)
	}
	// The same thing has the same name in the next report.
	if again := results(whole(), day.Add(time.Hour)); uuid("shop", "finding", "AC.7") != again["assessment-results"].(object)["results"].(list)[0].(object)["findings"].(list)[1].(object)["uuid"] {
		t.Error("a finding has another name in the next report")
	}
	// A project without anything has no empty lists, which OSCAL refuses.
	if raw, _ := json.Marshal(results(Evidence{ID: "x", Name: "x"}, day)); strings.Contains(string(raw), "[]") || strings.Contains(string(raw), "null") {
		t.Errorf("%s", raw)
	}
}

// behind stands in for the two services.
func behind(t *testing.T, team string, decisions, proofs string) sources {
	h := http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.Header.Get("Authorization") != "Bearer word" || r.Header.Get(api.Team) != team {
			w.WriteHeader(http.StatusUnauthorized)
			return
		}
		switch r.URL.Path {
		case "/v1/decisions":
			io.WriteString(w, `[{"id":"shop"}]`)
		case "/v1/decisions/shop":
			io.WriteString(w, decisions)
		case "/v1/proofs/shop":
			io.WriteString(w, proofs)
		case "/v1/decisions/broken":
			w.WriteHeader(http.StatusInternalServerError)
		default:
			http.NotFound(w, r)
		}
	})
	s := httptest.NewServer(h)
	t.Cleanup(s.Close)
	to, _ := url.Parse(s.URL)
	return sources{to, to, "word", s.Client()}
}

const (
	decisions = `{"name":"The shop","decisions":[{"rule":"run git push","verdict":"deny","ref":"R-1","state":"in force"}]}`
	proofs    = `{"name":"The shop","days":30,"rules":[{"name":"deny run git push","states":[{"computer":"laptop","agent":"Codex","state":"holds","tried_at":"2027-02-27T12:00:00Z"}]}]}`
)

func TestWhoMayAskAndWhatIsAnswered(t *testing.T) {
	h := newHandler(service{behind(t, "o7", decisions, proofs), "", func() time.Time { return day }})
	ask := func(path, token, team string) (int, string) {
		r := httptest.NewRequest("GET", "http://localhost"+path, nil)
		if token != "" {
			r.Header.Set("Authorization", "Bearer "+token)
		}
		r.Header.Set(api.Team, team)
		w := httptest.NewRecorder()
		h.ServeHTTP(w, r)
		return w.Code, w.Body.String()
	}
	if code, body := ask("/v1/evidence/shop", "word", "o7"); code != 200 || !strings.Contains(body, `"state":"satisfied"`) {
		t.Error(code, body)
	}
	for path, want := range map[string]int{"/v1/evidence/none": 404, "/v1/evidence/..%2fshop": 404, "/v1/evidence/broken": 502} {
		if code, body := ask(path, "word", "o7"); code != want || strings.Contains(body, "127.0.0.1") {
			t.Error(path, code, body)
		}
	}
	if code, _ := ask("/v1/evidence/shop", "", "o7"); code != 401 {
		t.Error("without the word:", code)
	}
	if code, _ := ask("/v1/evidence/shop", "word", "o8"); code == 200 {
		t.Error("another team can read it")
	}
}

// assistant stands in for CISO Assistant 4.5. It is written after its public source: the paths, the words, and that it wants the key as a Token.
type assistant struct {
	sync.Mutex
	controls, evidences []item
	asked, files        []string
	observations        []string
	refuse              string
}

func (a *assistant) ServeHTTP(w http.ResponseWriter, r *http.Request) {
	a.Lock()
	defer a.Unlock()
	body, _ := io.ReadAll(r.Body)
	a.asked = append(a.asked, r.Method+" "+r.URL.Path)
	answer := func(code int, v any) {
		w.WriteHeader(code)
		json.NewEncoder(w).Encode(v)
	}
	switch path := r.Method + " " + r.URL.Path; {
	case r.Header.Get("Authorization") != "Token key":
		answer(401, object{"detail": "Invalid token."})
	case a.refuse == path:
		answer(403, object{"detail": "no"})
	case path == "GET /api/applied-controls/":
		answer(200, object{"count": len(a.controls), "results": a.controls})
	case path == "GET /api/evidences/":
		answer(200, object{"results": slices.DeleteFunc(slices.Clone(a.evidences), func(i item) bool { return !strings.Contains(i.Name, r.URL.Query().Get("search")) })})
	case path == "POST /api/evidences/":
		var sent struct {
			Name, Folder string
			Controls     []string `json:"applied_controls"`
		}
		json.Unmarshal(body, &sent)
		one := item{ID: "e1", Name: sent.Name}
		one.Folder.ID = sent.Folder
		for _, id := range sent.Controls {
			one.Controls = append(one.Controls, struct {
				ID string `json:"id"`
			}{id})
		}
		a.evidences = append(a.evidences, one)
		// What it answers names only the ids.
		answer(201, object{"id": "e1", "name": sent.Name, "folder": sent.Folder, "applied_controls": sent.Controls})
	case path == "POST /api/evidence-revisions/":
		var sent struct{ Evidence, Observation string }
		json.Unmarshal(body, &sent)
		a.observations = append(a.observations, sent.Evidence+": "+sent.Observation)
		answer(201, object{"id": "r1", "evidence": sent.Evidence, "folder": "f1"})
	case path == "POST /api/evidence-revisions/r1/upload/":
		a.files = append(a.files, r.Header.Get("Content-Disposition")+" "+string(body))
		answer(200, object{})
	default:
		answer(404, object{})
	}
}

func TestTheRegisterGetsWhatIsNewAndNothingElse(t *testing.T) {
	there := &assistant{}
	control := item{ID: "c1", RefID: "R-1"}
	control.Folder.ID = "f1"
	there.controls = []item{control, {ID: "c2", RefID: "R-10"}}
	s := httptest.NewServer(there)
	defer s.Close()
	to, _ := url.Parse(s.URL)
	now, folder := day, api.Folder(t.TempDir())
	c := &CISO{to, "key", "o7", s.Client(), func() time.Time { return now }}
	from := behind(t, "o7", decisions, proofs)
	send := func(want int) {
		t.Helper()
		if err := c.all(t.Context(), from, folder); err != nil {
			t.Fatal(err)
		}
		if len(there.observations) != want || len(there.files) != want || len(there.evidences) != 1 {
			t.Fatalf("%d revisions, %d files, %d evidences; want %d", len(there.observations), len(there.files), len(there.evidences), want)
		}
	}
	send(1)
	if said := there.observations[0]; !strings.HasPrefix(said, "e1: It holds. ") || !strings.Contains(said, "- deny run git push: holds in Codex on laptop") {
		t.Error(said)
	}
	if file := there.files[0]; !strings.HasPrefix(file, `attachment; filename="gal-evidence.json" {`) || !strings.Contains(file, "assessment-results") {
		t.Error(file)
	}
	// Nothing is new an hour later. A week later it comes again.
	now = now.Add(time.Hour)
	send(1)
	now = now.Add(atLeast)
	send(2)
	// What stops holding comes at once.
	from = behind(t, "o7", decisions, strings.Replace(proofs, `"holds"`, `"open","why":"it ran"`, 1))
	send(3)
	if said := there.observations[2]; !strings.Contains(said, "It doesn't hold.") || !strings.Contains(said, "it ran") {
		t.Error(said)
	}
	for _, asked := range there.asked {
		if !strings.HasPrefix(asked, "GET ") && !slices.Contains([]string{"POST /api/evidences/", "POST /api/evidence-revisions/", "POST /api/evidence-revisions/r1/upload/"}, asked) {
			t.Errorf("it changed something else: %s", asked)
		}
	}
}

func TestWhatGoesWrongAtTheRegisterIsSaidAndTriedAgain(t *testing.T) {
	control := item{ID: "c1", RefID: "R-1"}
	for name, c := range map[string]struct {
		there *assistant
		want  string
	}{
		"no control":   {&assistant{}, "0 controls have this reference"},
		"two controls": {&assistant{controls: []item{control, control}}, "2 controls have this reference"},
		"no right":     {&assistant{controls: []item{control}, refuse: "POST /api/evidence-revisions/"}, "answers 403"},
	} {
		s := httptest.NewServer(c.there)
		to, _ := url.Parse(s.URL)
		folder := api.Folder(t.TempDir())
		err := (&CISO{to, "key", "o7", s.Client(), func() time.Time { return day }}).all(t.Context(), behind(t, "o7", decisions, proofs), folder)
		if err == nil || !strings.Contains(err.Error(), c.want) || strings.Contains(err.Error(), "key") {
			t.Errorf("%s: %v", name, err)
		}
		if len(known(folder, "ciso.json")) != 0 {
			t.Errorf("%s: it is kept as sent", name)
		}
		s.Close()
	}
}

func TestTheAddressAndTheKeyOfTheRegister(t *testing.T) {
	file := filepath.Join(t.TempDir(), "key")
	if err := os.WriteFile(file, []byte("key\n"), 0o600); err != nil {
		t.Fatal(err)
	}
	for _, c := range []struct {
		at, team string
		good     bool
	}{{"https://risks.example.com", "o7", true}, {"http://127.0.0.1:8443", "", true}, {"http://risks.example.com", "", false}, {"https://risks.example.com/a", "", false}, {"https://risks.example.com", "acme", false}} {
		env := map[string]string{"GAL_CISO_URL": c.at, "GAL_CISO_TOKEN_FILE": file, "GAL_CISO_TEAM": c.team}
		if to, err := ciso(func(n string) string { return env[n] }); (err == nil) != c.good || c.good && to.token != "key" {
			t.Errorf("%+v: %v", c, err)
		}
	}
	if to, err := ciso(func(string) string { return "" }); to != nil || err != nil {
		t.Error("it wants a register that nobody has named")
	}
}

// The decisions that are shown are older than the ones that were sent, so none of them can be said to hold.
func TestWhatHadNoRoomIsntKnown(t *testing.T) {
	missed := strings.Replace(decisions, `"decisions":`, `"missed_at":"2027-02-28T08:00:00Z","decisions":`, 1)
	for sent, want := range map[string]string{decisions: holds, missed: unknown} {
		e, err := behind(t, "o7", sent, proofs).evidence(t.Context(), "o7", "shop")
		if err != nil || len(e.Findings) != 1 || e.Findings[0].State != want || (want == unknown) != strings.Contains(strings.Join(e.Findings[0].Why, ""), "2027-02-28") {
			t.Errorf("%s: %+v %v", want, e.Findings, err)
		}
	}
}
