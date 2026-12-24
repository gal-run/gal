package main

import (
	"encoding/json"
	"fmt"
	"net/http"
	"net/http/httptest"
	"strings"
	"sync"
	"testing"
	"time"

	"github.com/gal-run/gal/products/gal/services/internal/api"
)

const day = 24 * time.Hour

// noon is a time in the middle of the tests' own today.
var noon = time.Date(2027, 1, 10, 12, 0, 0, 0, time.UTC)

func set(name string, number uint64, until, problem string, agents, without []string) Set {
	return Set{Schema: 1, Computer: "tower", Name: name, Number: number, Until: until, Problem: problem, Agents: agents, Without: without}
}

func TestWhatCountsOnAComputer(t *testing.T) {
	claude, codex := []string{"Claude Code"}, []string{"Codex"}
	for name, c := range map[string]struct {
		set    Set
		age    time.Duration
		answer string
		why    string
	}{
		"the newest":              {set("Acme", 7, "2027-03-01", "", claude, nil), 0, "yes", ""},
		"on its last day":         {set("Acme", 7, "2027-01-10", "", claude, nil), 0, "yes", ""},
		"the day after":           {set("Acme", 7, "2027-01-09", "", claude, nil), 0, "no", "the last day is over"},
		"the one before":          {set("Acme", 6, "2027-03-01", "", claude, nil), 0, "no", "number 7 is out"},
		"changed by somebody":     {set("", 0, "", "the signature isn't good", claude, nil), 0, "no", "waits for a person: the signature"},
		"in some agents":          {set("Acme", 7, "2027-03-01", "", claude, codex), 0, "partly", "not in Codex"},
		"in none":                 {set("Acme", 7, "2027-03-01", "", nil, codex), 0, "no", "no agent asks"},
		"heard of six days ago":   {set("Acme", 7, "2027-03-01", "", claude, nil), 7*day - time.Second, "yes", ""},
		"heard of seven days ago": {set("Acme", 7, "2027-03-01", "", claude, nil), 7 * day, "not known", "last heard of 7 days ago"},
	} {
		if answer, why := judge(keptSet{noon.Add(-c.age), c.set}, 7, 7, noon); answer != c.answer || !strings.Contains(why, c.why) || (why == "") != (c.why == "") {
			t.Errorf("%s: %s, %q", name, answer, why)
		}
	}
}

func TestTheListOfComputers(t *testing.T) {
	folder := t.TempDir()
	h, err := newHandler(Store{api.Folder(t.TempDir()), &sync.Mutex{}}, Computers{api.Folder(folder), 7, func() time.Time { return noon }}, "")
	if err != nil {
		t.Fatal(err)
	}
	call := func(method, path, body string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(method, "/v1/computers"+path, strings.NewReader(body))
		r.Host = "127.0.0.1:8411"
		w := httptest.NewRecorder()
		h.ServeHTTP(w, r)
		return w
	}
	if body := call("GET", "", "").Body.String(); call("GET", "", "").Code != http.StatusOK || body != "[]" {
		t.Fatalf("an empty store lists %s", body)
	}
	body := `{"schema":1,"computer":%q,"name":%q,"number":%d,"until":"2027-03-01","agents":["Claude Code"],"without":[]}`
	for id, one := range map[string]string{"a": fmt.Sprintf(body, "attic", "Acme", 7), "b": fmt.Sprintf(body, "tower", "Acme", 6), "c": fmt.Sprintf(body, "guest", "Other", 1)} {
		if w := call("PUT", "/"+id, one); w.Code != http.StatusNoContent {
			t.Fatalf("%d %s", w.Code, w.Body)
		}
	}
	var all []Computer
	if err := json.Unmarshal(call("GET", "", "").Body.Bytes(), &all); err != nil {
		t.Fatal(err)
	}
	// What needs somebody comes first, and the number of one company says nothing about another.
	if len(all) != 3 || all[0].Set.Computer != "tower" || all[0].Why != "number 7 is out" || all[1].Answer != "yes" || all[2].Answer != "yes" || all[0].SentAt != noon {
		t.Fatalf("%+v", all)
	}
	good := fmt.Sprintf(body, "tower", "Acme", 6)
	for name, bad := range map[string]string{
		"another schema":   strings.Replace(good, `"schema":1`, `"schema":2`, 1),
		"the rules":        strings.Replace(good, `{`, `{"rules":"[end]",`, 1),
		"no last day":      strings.Replace(good, "2027-03-01", "soon", 1),
		"no number":        strings.Replace(good, `"number":6`, `"number":0`, 1),
		"no name":          strings.Replace(good, `"Acme"`, `""`, 1),
		"a very long name": strings.Replace(good, "Acme", strings.Repeat("a", 600), 1),
	} {
		if w := call("PUT", "/b", bad); w.Code != http.StatusBadRequest {
			t.Errorf("%s: %d", name, w.Code)
		}
	}
	if w := call("PUT", "/..%2Fx", good); w.Code < 400 {
		t.Errorf("a path out of the folder: %d", w.Code)
	}
}
