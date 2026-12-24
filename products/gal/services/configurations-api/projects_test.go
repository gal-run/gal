package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strings"
	"sync"
	"testing"
	"time"

	"github.com/gal-run/gal/products/gal/services/internal/api"
)

const report = `{"schema":2,"project":"shop","agents":[{"id":"claude-code","name":"Claude Code"}],"agents_found":true,
"arrives":[{"name":"CLAUDE.md","files":1,"agents":{"claude-code":{"answer":"yes"}}},{"name":"AGENTS.md","files":1,"agents":{"claude-code":{"answer":"partly","why":"CLAUDE.md names it"}}}],
"fixes":[{"what":"Claude Code doesn't read AGENTS.md.","do":"echo '@AGENTS.md' >> CLAUDE.md","is_command":true}],"documentation_read":"2026-12-14"}`

func serve(t *testing.T, folder, token string) func(method, path, body, auth string) *httptest.ResponseRecorder {
	t.Helper()
	h, err := newHandler(Store{api.Folder(folder), &sync.Mutex{}}, Computers{api.Folder(filepath.Join(folder, "computers")), 7, time.Now}, token)
	if err != nil {
		t.Fatal(err)
	}
	return func(method, path, body, auth string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(method, path, strings.NewReader(body))
		r.Host = "127.0.0.1:8411"
		if auth != "" {
			r.Header.Set("Authorization", auth)
		}
		w := httptest.NewRecorder()
		h.ServeHTTP(w, r)
		return w
	}
}

func TestAReportThatIsSentIsListedAndShown(t *testing.T) {
	folder := t.TempDir()
	call := serve(t, folder, "")
	if body := call("GET", "/v1/projects", "", "").Body.String(); body != "[]" {
		t.Fatalf("an empty store lists %s", body)
	}
	if w := call("PUT", "/v1/projects/shop", report, ""); w.Code != http.StatusNoContent {
		t.Fatalf("%d %s", w.Code, w.Body)
	}
	call("PUT", "/v1/projects/tidy", strings.Replace(report, `[{"what":"Claude Code doesn't read AGENTS.md.","do":"echo '@AGENTS.md' >> CLAUDE.md","is_command":true}]`, "[]", 1), "")
	var all []Summary
	// Another process that uses the same folder sees the same: nothing is held in memory.
	if err := json.Unmarshal(serve(t, folder, "")("GET", "/v1/projects", "", "").Body.Bytes(), &all); err != nil {
		t.Fatal(err)
	}
	if len(all) != 2 || all[0].ID != "shop" || all[0].ToFix != 1 || all[1].ToFix != 0 || all[0].Agents[0] != "Claude Code" || all[0].SentAt.IsZero() {
		t.Fatalf("%+v", all)
	}
	var one Project
	if err := json.Unmarshal(call("GET", "/v1/projects/shop", "", "").Body.Bytes(), &one); err != nil {
		t.Fatal(err)
	}
	if one.Report.Arrives[1].Agents["claude-code"] != (Cell{Answer: "partly", Why: "CLAUDE.md names it"}) || one.Report.Fixes[0].Do != "echo '@AGENTS.md' >> CLAUDE.md" {
		t.Fatalf("%+v", one)
	}
}

func TestOnlyAReportIsKept(t *testing.T) {
	folder := t.TempDir()
	call := serve(t, folder, "")
	for name, c := range map[string]struct {
		path, body string
		code       int
	}{
		"the text of a file":   {"/v1/projects/a", strings.Replace(report, `"files":1,`, `"files":1,"text":"KEY=x",`, 1), 400},
		"a text as a name":     {"/v1/projects/a", strings.Replace(report, "CLAUDE.md", strings.Repeat("x", 501), 1), 400},
		"another schema":       {"/v1/projects/a", strings.Replace(report, `"schema":2`, `"schema":1`, 1), 400},
		"an unknown answer":    {"/v1/projects/a", strings.Replace(report, `"yes"`, `"maybe"`, 1), 400},
		"an agent without one": {"/v1/projects/a", strings.Replace(report, `{"claude-code":{"answer":"yes"}}`, `{}`, 1), 400},
		"no JSON":              {"/v1/projects/a", "hello", 400},
		"too much":             {"/v1/projects/a", `{"project":"` + strings.Repeat("x", api.Largest) + `"}`, 400},
		"a way out":            {"/v1/projects/..%2F..%2Fa", report, 400},
		"a hidden file":        {"/v1/projects/.a", report, 400},
	} {
		if w := call("PUT", c.path, c.body, ""); w.Code != c.code {
			t.Errorf("%s: %d %s", name, w.Code, w.Body)
		}
	}
	files, _ := os.ReadDir(folder)
	if len(files) != 0 {
		t.Fatalf("%d files were kept", len(files))
	}
}

func TestATokenIsAskedForEverywhereAProjectIsShown(t *testing.T) {
	call := serve(t, t.TempDir(), "made-up")
	for _, c := range []struct{ method, path string }{{"GET", "/v1/projects"}, {"GET", "/v1/projects/shop"}, {"PUT", "/v1/projects/shop"}} {
		for _, auth := range []string{"", "Bearer wrong", "made-up"} {
			if w := call(c.method, c.path, report, auth); w.Code != http.StatusUnauthorized {
				t.Errorf("%s %s with %q: %d", c.method, c.path, auth, w.Code)
			}
		}
	}
	if w := call("PUT", "/v1/projects/shop", report, "Bearer made-up"); w.Code != http.StatusNoContent {
		t.Fatal(w.Code)
	}
	if w := call("GET", "/v1/agents", "", ""); w.Code != http.StatusOK {
		t.Fatal("what the studies know is for everybody")
	}
}

func TestAnotherSiteCannotUseABrowserHere(t *testing.T) {
	h, _ := newHandler(Store{api.Folder(t.TempDir()), &sync.Mutex{}}, Computers{}, "")
	r := httptest.NewRequest("PUT", "http://127.0.0.1:8411/v1/projects/shop", strings.NewReader(report))
	r.Header.Set("Sec-Fetch-Site", "cross-site")
	w := httptest.NewRecorder()
	if h.ServeHTTP(w, r); w.Code != http.StatusForbidden {
		t.Errorf("a page of another site wrote: %d", w.Code)
	}
	r = httptest.NewRequest("GET", "http://evil.example:8411/v1/projects", nil)
	w = httptest.NewRecorder()
	if h.ServeHTTP(w, r); w.Code != http.StatusForbidden {
		t.Errorf("another name for this computer was answered: %d", w.Code)
	}
}

func TestOneBadFileDoesNotHideTheOthers(t *testing.T) {
	folder := t.TempDir()
	call := serve(t, folder, "")
	call("PUT", "/v1/projects/shop", report, "")
	os.WriteFile(filepath.Join(folder, "bad.json"), []byte("{"), 0o600)
	if body := call("GET", "/v1/projects", "", "").Body.String(); !strings.Contains(body, "shop") {
		t.Fatal(body)
	}
	if w := call("GET", "/v1/projects/bad", "", ""); w.Code != http.StatusInternalServerError || strings.Contains(w.Body.String(), folder) {
		t.Fatalf("%d %s", w.Code, w.Body)
	}
}

func TestAStartTakesAwayWhatAStopLeft(t *testing.T) {
	folder := filepath.Join(t.TempDir(), "made", "at", "start")
	if _, err := open(folder); err != nil {
		t.Fatal(err)
	}
	serve(t, folder, "")("PUT", "/v1/projects/shop", report, "")
	os.WriteFile(filepath.Join(folder, ".new-123"), []byte("{"), 0o600)
	if _, err := open(folder); err != nil {
		t.Fatal(err)
	}
	if files, _ := os.ReadDir(folder); len(files) != 1 || files[0].Name() != "shop.json" {
		t.Fatalf("%v", files)
	}
}

func TestReadersNeverSeeHalfAReport(t *testing.T) {
	call := serve(t, t.TempDir(), "")
	call("PUT", "/v1/projects/shop", report, "")
	var all sync.WaitGroup
	for range 8 {
		all.Go(func() {
			for range 50 {
				if w := call("PUT", "/v1/projects/shop", report, ""); w.Code != http.StatusNoContent {
					t.Errorf("write: %d", w.Code)
				}
				if w := call("GET", "/v1/projects/shop", "", ""); w.Code != http.StatusOK {
					t.Errorf("read: %d", w.Code)
				}
			}
		})
	}
	all.Wait()
}

func TestTheServiceIsForThisComputerUnlessItHasAToken(t *testing.T) {
	for _, c := range []struct {
		address, token string
		ok             bool
	}{{"", "", true}, {"localhost:1", "", true}, {"[::1]:1", "", true}, {"0.0.0.0:1", "", false}, {":1", "", false}, {"10.0.0.1:1", "", false}, {"0.0.0.0:1", "x", true}, {"no port", "x", false}} {
		env := map[string]string{"GAL_ADDR": c.address, "GAL_TOKEN": c.token, "HOME": "/home/x"}
		if _, _, _, err := api.Settings(func(k string) string { return env[k] }, "127.0.0.1:8411", "projects"); (err == nil) != c.ok {
			t.Errorf("%q with token %q: %v", c.address, c.token, err)
		}
	}
}

func TestOnlyWhatIsListedIsServed(t *testing.T) {
	call := serve(t, t.TempDir(), "")
	for _, c := range []struct {
		method, path string
		code         int
	}{{"GET", "/healthz", 200}, {"GET", "/v1/studies/portable", 200}, {"POST", "/v1/agents", 405}, {"DELETE", "/v1/projects/shop", 405}, {"GET", "/v1/projects/shop", 404}, {"GET", "/v1/projects/.x", 404}, {"GET", "/", 404}} {
		if w := call(c.method, c.path, "", ""); w.Code != c.code {
			t.Errorf("%s %s = %d, want %d", c.method, c.path, w.Code, c.code)
		}
	}
}

func TestOnlyWhatWasReadAtGitHubIsTakenAway(t *testing.T) {
	h, err := newHandler(Store{api.Folder(t.TempDir()), &sync.Mutex{}}, Computers{}, "")
	if err != nil {
		t.Fatal(err)
	}
	ask := func(method, path, from string) int {
		body := ""
		if method == "PUT" {
			body = report
		}
		r := httptest.NewRequest(method, "http://127.0.0.1"+path, strings.NewReader(body))
		if from != "" {
			r.Header.Set(api.From, from)
		}
		w := httptest.NewRecorder()
		h.ServeHTTP(w, r)
		return w.Code
	}
	for _, step := range []struct {
		method, from string
		want         int
	}{
		{"PUT", "github", 204}, {"DELETE", "", 405}, {"DELETE", "somebody", 405}, {"GET", "", 200}, {"DELETE", "github", 204}, {"GET", "", 404}, {"DELETE", "github", 204},
		// A computer has sent it since then.
		{"PUT", "github", 204}, {"PUT", "", 204}, {"DELETE", "github", 204}, {"GET", "", 200},
	} {
		if got := ask(step.method, "/v1/projects/shop", step.from); got != step.want {
			t.Errorf("%s from %q = %d, want %d", step.method, step.from, got, step.want)
		}
	}
	if got := ask("DELETE", "/v1/projects/@o42", "github"); got != 404 {
		t.Errorf("a whole team = %d", got)
	}
}
