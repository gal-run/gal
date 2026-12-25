package main

import (
	"errors"
	"io/fs"
	"net/http/httptest"
	"os"
	"strings"
	"testing"
	"time"

	"github.com/gal-run/gal/products/gal/services/internal/api"
)

// asks sends a request of one team, as the accounts API or the one that reads GitHub does.
func asks(s service, team, from, method, path, body string) (int, string) {
	r := httptest.NewRequest(method, "http://localhost"+path, strings.NewReader(body))
	r.Header.Set(api.Team, team)
	if from != "" {
		r.Header.Set(api.From, from)
	}
	w := httptest.NewRecorder()
	newHandler(s, "").ServeHTTP(w, r)
	return w.Code, w.Body.String()
}

const one = `{"schema":1,"project":"shop","computer":"laptop","decisions":[{"rule":"a","verdict":"deny"}]}`

func TestAFullTeamHearsItAndWhatIsGoneIsStillWrittenDown(t *testing.T) {
	now := start
	s := service{api.Folder(t.TempDir()), func() time.Time { return now }, &api.Lanes{}}
	if code, said := asks(s, "o1", api.AtGitHub, "PUT", "/v1/decisions/shop", one); code != 204 {
		t.Fatal(code, said)
	}
	rest := s.folder.For("o1").Path("rest")
	if err := errors.Join(os.WriteFile(rest, nil, 0o600), os.Truncate(rest, 64<<20)); err != nil {
		t.Fatal(err)
	}
	two := strings.Replace(one, `"deny"`, `"ask"`, 1)
	if code, said := asks(s, "o1", api.AtGitHub, "PUT", "/v1/decisions/shop", two); code != 413 || !strings.Contains(said, "64 MB") {
		t.Errorf("a team that is full: %d %s", code, said)
	}
	k, err := s.For("o1").read("shop")
	if err != nil || k.Report.Decisions[0].Verdict != "deny" || len(k.Record) != 1 {
		t.Errorf("what was refused changed something: %+v %v", k, err)
	}
	// What is shown is older than what was sent, and everybody who asks hears so.
	for _, path := range []string{"/v1/decisions", "/v1/decisions/shop"} {
		if code, said := asks(s, "o1", "", "GET", path, ""); code != 200 || !strings.Contains(said, `"missed_at":"2027-03-01T23:59:00Z"`) {
			t.Errorf("%s: %d %s", path, code, said)
		}
	}
	now = now.Add(time.Hour)
	asks(s, "o1", api.AtGitHub, "PUT", "/v1/decisions/shop", two)
	if again, err := s.For("o1").read("shop"); err != nil || !again.MissedAt.Equal(*k.MissedAt) {
		t.Errorf("the first one counts: %v %v", again.MissedAt, err)
	}
	// The same decisions as before need no more room, and then what is shown is right again.
	if code, said := asks(s, "o1", api.AtGitHub, "PUT", "/v1/decisions/shop", one); code != 204 {
		t.Errorf("the same as before: %d %s", code, said)
	}
	if again, err := s.For("o1").read("shop"); err != nil || again.MissedAt != nil {
		t.Errorf("%v %v", again.MissedAt, err)
	}
	if code, said := asks(s, "o1", "", "PUT", "/v1/decisions/new", one); code != 413 {
		t.Errorf("a new project: %d %s", code, said)
	}
	if _, err := s.For("o1").read("new"); !errors.Is(err, fs.ErrNotExist) {
		t.Errorf("nothing is shown of it: %v", err)
	}
	if code, said := asks(s, "o2", "", "PUT", "/v1/decisions/shop", one); code != 204 {
		t.Errorf("another team: %d %s", code, said)
	}
	// It isn't at GitHub any more, so it must not look as if it counted.
	if code, said := asks(s, "o1", api.AtGitHub, "DELETE", "/v1/decisions/shop", ""); code != 204 {
		t.Errorf("what is gone: %d %s", code, said)
	}
	if k, err := s.For("o1").read("shop"); err != nil || k.MissedAt != nil || len(k.Report.Decisions) != 0 || len(k.Record) != 2 || !sealed(k.Record) {
		t.Errorf("%+v %v", k, err)
	}
}

func TestOneTeamDoesntWaitForAnother(t *testing.T) {
	s := service{api.Folder(t.TempDir()), time.Now, &api.Lanes{}}
	s.For("o1").lane().Lock() // a write of this team that takes long
	for _, c := range []struct{ method, path, body string }{{"PUT", "/v1/decisions/shop", one}, {"DELETE", "/v1/decisions/shop", ""}, {"DELETE", "/v1/everything", ""}} {
		done := make(chan int, 1)
		go func() {
			code, _ := asks(s, "o2", api.AtGitHub, c.method, c.path, c.body)
			done <- code
		}()
		select {
		case code := <-done:
			if code != 204 {
				t.Error(c.method, c.path, code)
			}
		case <-time.After(5 * time.Second):
			t.Fatal(c.method, c.path, "waits for the other team")
		}
	}
}
