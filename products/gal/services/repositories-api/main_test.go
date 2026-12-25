package main

import (
	"cmp"
	"context"
	"crypto"
	"crypto/rand"
	"crypto/rsa"
	"crypto/sha1"
	"crypto/sha256"
	"crypto/x509"
	"encoding/base64"
	"encoding/hex"
	"encoding/json"
	"encoding/pem"
	"errors"
	"fmt"
	"io"
	"maps"
	"net/http"
	"net/http/httptest"
	"net/url"
	"os"
	"os/exec"
	"path"
	"path/filepath"
	"slices"
	"strconv"
	"strings"
	"sync"
	"sync/atomic"
	"testing"
	"time"

	"github.com/gal-run/gal/products/gal/services/internal/api"
	"github.com/gal-run/gal/products/gal/services/internal/github"
)

// repo is a repository of the stand-in for GitHub. A name that starts with @ is a link to its text.
type repo struct {
	id        int
	name      string
	pushed    string
	branch    string // main, if it doesn't say another
	archived  bool
	truncated bool
	// most is how many names one list of it holds. Zero is all.
	most  int
	files map[string]string
}

// hub stands in for GitHub: one team with some repositories.
type hub struct {
	*httptest.Server
	mu    sync.Mutex
	key   *rsa.PublicKey
	teams []map[string]any
	repos []*repo
	// broken is what a path that holds this text answers.
	broken map[string]int
	asked  []string
	// slow lets the lists of so many repositories through. Then GitHub doesn't answer any more. Below zero it always does.
	slow atomic.Int64
	// seen is told each question before it is answered.
	seen func(path string)
}

func sumOf(text string) string { sum := sha1.Sum([]byte(text)); return hex.EncodeToString(sum[:]) }

func (h *hub) take() []string {
	h.mu.Lock()
	defer h.mu.Unlock()
	out := h.asked
	h.asked = nil
	return out
}

// isApp checks the word of the app as GitHub does.
func (h *hub) isApp(word string) bool {
	parts := strings.Split(strings.TrimPrefix(word, "Bearer "), ".")
	if len(parts) != 3 {
		return false
	}
	sum := sha256.Sum256([]byte(parts[0] + "." + parts[1]))
	signed, _ := base64.RawURLEncoding.DecodeString(parts[2])
	raw, _ := base64.RawURLEncoding.DecodeString(parts[1])
	var claims struct {
		Iat, Exp int64
		Iss      string
	}
	json.Unmarshal(raw, &claims)
	return rsa.VerifyPKCS1v15(h.key, crypto.SHA256, sum[:], signed) == nil && claims.Iss == "app" && claims.Exp-claims.Iat <= 600
}

// folders are all folders of a repository with their sums, as git makes them. The first one is called "".
func (r *repo) folders() map[string]string {
	in := map[string]map[string]string{"": {}}
	for name, text := range r.files {
		mode := "100644"
		if link, isLink := strings.CutPrefix(name, "@"); isLink {
			name, mode = link, "120000"
		}
		folder, last := path.Split(name)
		for at := folder; in[at] == nil; at, _ = path.Split(strings.TrimSuffix(at, "/")) {
			in[at] = map[string]string{}
		}
		in[folder][last] = mode + " " + last + "\x00" + sumOf(text)
	}
	sums := map[string]string{}
	// The longest first: what is in a folder comes before it.
	for _, folder := range slices.SortedFunc(maps.Keys(in), func(a, b string) int { return len(b) - len(a) }) {
		var all strings.Builder
		for _, key := range slices.Sorted(maps.Keys(in[folder])) {
			line := in[folder][key]
			sum, _ := hex.DecodeString(line[len(line)-40:])
			all.WriteString(line[:len(line)-40] + string(sum))
		}
		sums[folder] = sumOf(fmt.Sprintf("tree %d\x00%s", all.Len(), all.String()))
		if folder != "" {
			before, last := path.Split(strings.TrimSuffix(folder, "/"))
			in[before][last+"/"] = "40000 " + last + "\x00" + sums[folder]
		}
	}
	return sums
}

// list is one folder of a repository: only what lies directly in it, or all, as far as one list holds it.
func (r *repo) list(under string, folders map[string]string, all bool) map[string]any {
	list := []map[string]any{}
	add := func(name string, more map[string]any) {
		if rest, ok := strings.CutPrefix(name, under); ok && rest != "" && (all || !strings.Contains(rest, "/")) {
			more["path"] = rest
			list = append(list, more)
		}
	}
	for folder, sum := range folders {
		add(strings.TrimSuffix(folder, "/"), map[string]any{"mode": "040000", "type": "tree", "sha": sum})
	}
	for name, text := range r.files {
		mode := "100644"
		if link, isLink := strings.CutPrefix(name, "@"); isLink {
			name, mode = link, "120000"
		}
		add(name, map[string]any{"mode": mode, "type": "blob", "sha": sumOf(text), "size": len(text), "url": "https://api.github.com/"})
	}
	slices.SortFunc(list, func(a, b map[string]any) int { return strings.Compare(a["path"].(string), b["path"].(string)) })
	cut := r.truncated || r.most > 0 && len(list) > r.most
	if cut {
		list = list[:min(len(list), r.most)]
	}
	// Nobody promises an order.
	slices.Reverse(list)
	return map[string]any{"sha": folders[under], "url": "https://api.github.com/", "tree": list, "truncated": cut}
}

func (h *hub) serve(w http.ResponseWriter, r *http.Request) {
	if strings.Contains(r.URL.Path, "/git/trees/") && h.slow.Add(-1) == -1 {
		h.slow.Store(0)
		<-r.Context().Done()
		return
	}
	if h.seen != nil {
		h.seen(r.URL.Path)
	}
	h.mu.Lock()
	defer h.mu.Unlock()
	path := strings.TrimPrefix(r.URL.Path, "/api/v3")
	h.asked = append(h.asked, r.Method+" "+path)
	for part, code := range h.broken {
		if strings.Contains(path, part) {
			if code == 429 {
				w.Header().Set("Retry-After", "1200")
			}
			w.WriteHeader(code)
			return
		}
	}
	if strings.HasPrefix(path, "/app") {
		if !h.isApp(r.Header.Get("Authorization")) {
			w.WriteHeader(http.StatusUnauthorized)
			return
		}
		switch {
		case path == "/app":
			fmt.Fprint(w, `{"html_url":"https://github.com/apps/gal"}`)
		case path == "/app/installations":
			json.NewEncoder(w).Encode(h.teams)
		case r.Method == "DELETE":
			h.teams = slices.DeleteFunc(h.teams, func(one map[string]any) bool { return path == fmt.Sprintf("/app/installations/%v", one["id"]) })
			w.WriteHeader(http.StatusNoContent)
		case !slices.ContainsFunc(h.teams, func(one map[string]any) bool {
			return strings.HasPrefix(path, fmt.Sprintf("/app/installations/%v/", one["id"]))
		}):
			w.WriteHeader(http.StatusNotFound)
		default:
			var may struct{ Permissions map[string]string }
			json.NewDecoder(r.Body).Decode(&may)
			if len(may.Permissions) != 2 || may.Permissions["contents"] != "read" || may.Permissions["metadata"] != "read" {
				w.WriteHeader(http.StatusUnprocessableEntity)
				return
			}
			w.WriteHeader(http.StatusCreated)
			fmt.Fprint(w, `{"token":"an hour"}`)
		}
		return
	}
	if r.Header.Get("Authorization") != "Bearer an hour" {
		w.WriteHeader(http.StatusUnauthorized)
		return
	}
	if path == "/installation/repositories" {
		all := []map[string]any{}
		for _, one := range h.repos {
			all = append(all, map[string]any{"id": one.id, "name": one.name, "full_name": "acme/" + one.name, "default_branch": cmp.Or(one.branch, "main"), "pushed_at": one.pushed, "archived": one.archived})
		}
		json.NewEncoder(w).Encode(map[string]any{"total_count": len(all), "repositories": all})
		return
	}
	for _, one := range h.repos {
		rest, ok := strings.CutPrefix(path, "/repos/acme/"+one.name+"/git/")
		if !ok {
			continue
		}
		if what, ok := strings.CutPrefix(rest, "trees/"); ok {
			if one.files == nil {
				w.WriteHeader(http.StatusConflict)
				return
			}
			folders := one.folders()
			// As GitHub does, the list of a branch has the sum of its commit, and that also leads to the list.
			commit := sumOf("commit " + folders[""])
			for folder, sum := range folders {
				if what == sum || folder == "" && (what == commit || what == cmp.Or(one.branch, "main")) {
					list := one.list(folder, folders, r.URL.RawQuery != "")
					if what != sum {
						list["sha"] = commit
					}
					json.NewEncoder(w).Encode(list)
					return
				}
			}
		}
		for _, text := range one.files {
			if rest == "blobs/"+sumOf(text) && strings.Contains(r.Header.Get("Accept"), "raw") {
				io.WriteString(w, text)
				return
			}
		}
	}
	w.WriteHeader(http.StatusNotFound)
}

// service is one of the other services: it remembers what it got.
type service struct {
	*httptest.Server
	mu   sync.Mutex
	got  []string
	kept map[string]string
	down bool
	// full takes no new report, and still takes one away.
	full bool
	// takes is how long an answer takes.
	takes time.Duration
}

func (s *service) take() []string {
	s.mu.Lock()
	defer s.mu.Unlock()
	out := s.got
	s.got = nil
	slices.Sort(out)
	return out
}

func behind(t *testing.T) *service {
	s := &service{kept: map[string]string{}}
	s.Server = httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		time.Sleep(s.takes)
		s.mu.Lock()
		defer s.mu.Unlock()
		if r.Header.Get("Authorization") != "Bearer between us" || r.Header.Get(api.From) != api.AtGitHub || s.down || s.full && r.Method == "PUT" {
			w.WriteHeader(http.StatusInternalServerError)
			return
		}
		body, _ := io.ReadAll(r.Body)
		s.got = append(s.got, r.Method+" "+r.Header.Get(api.Team)+" "+r.URL.Path)
		if s.kept[r.URL.Path] = string(body); r.Method == "DELETE" {
			delete(s.kept, r.URL.Path)
		}
		w.WriteHeader(http.StatusNoContent)
	}))
	t.Cleanup(s.Close)
	return s
}

type here struct {
	t          *testing.T
	hub        *hub
	l          Looker
	reports    *service
	decisions  *service
	now        *time.Time
	next       map[string]time.Time
	theInvited api.Invited
}

const rules = "[[control]]\non = { effect = \"read\", target = \"secrets/*\" }\ndecide = \"deny\"\nowner = \"Dana\"\n\n[end]\n"

func start(t *testing.T) here {
	program := os.Getenv("GAL_BIN")
	if program == "" {
		var err error
		if program, err = filepath.Abs("../../cli/target/release/gal"); err != nil {
			t.Fatal(err)
		}
	}
	if _, err := exec.LookPath(program); err != nil {
		t.Skip("gal isn't built: make build, or name it in GAL_BIN")
	}
	key, err := rsa.GenerateKey(rand.Reader, 2048)
	if err != nil {
		t.Fatal(err)
	}
	h := &hub{key: &key.PublicKey, broken: map[string]int{}, teams: []map[string]any{{"id": 5, "account": map[string]any{"id": 42, "login": "Acme", "type": "Organization"}}}}
	h.Server = httptest.NewServer(http.HandlerFunc(h.serve))
	t.Cleanup(h.Close)
	h.slow.Store(-1)
	now := time.Date(2026, 12, 24, 12, 0, 0, 0, time.UTC)
	reports, decisions := behind(t), behind(t)
	work := t.TempDir()
	if err := os.Mkdir(filepath.Join(work, "home"), 0o700); err != nil {
		t.Fatal(err)
	}
	l := Looker{
		app:     App{github.Site{Address: h.URL, Client: h.Client()}, "app", key, func() time.Time { return now }},
		program: program, work: work, token: "between us", by: "this", client: http.DefaultClient, store: Store{api.Folder(t.TempDir())}, turn: time.Minute, long: time.Minute, now: &atomic.Pointer[reads]{},
	}
	l.configurations, _ = url.Parse(reports.URL)
	l.governance, _ = url.Parse(decisions.URL)
	return here{t, h, l, reports, decisions, &now, map[string]time.Time{}, api.Invited{List: []string{"acme"}}}
}

// later is the next look that is due.
func (h here) later() error {
	*h.now = h.now.Add(time.Hour)
	return h.l.round(context.Background(), h.theInvited, h.next)
}

func (h here) must() {
	h.t.Helper()
	if err := h.later(); err != nil {
		h.t.Fatal(err)
	}
}

func (h here) state() State {
	h.t.Helper()
	state, err := h.l.store.For("o42").read()
	if err != nil {
		h.t.Fatal(err)
	}
	return state
}

func same(t *testing.T, what string, got []string, want ...string) {
	t.Helper()
	if !slices.Equal(got, want) {
		t.Errorf("%s:\n got %q\nwant %q", what, got, want)
	}
}

func TestEachRepositoryIsAProjectOfItsTeam(t *testing.T) {
	h := start(t)
	h.hub.repos = []*repo{
		{id: 1, name: "shop", pushed: "1", files: map[string]string{"CLAUDE.md": "Use pnpm.\n@docs/a.md\n", "docs/a.md": "x\n", "docs/plans.md": "our secret plans", "src/main.rs": "fn main() {}", ".agents/rules.gal": rules}},
		{id: 2, name: "site", pushed: "1", files: map[string]string{"index.html": "x"}},
		{id: 3, name: "new", pushed: "1"},
		{id: 4, name: "old", pushed: "1", archived: true, files: map[string]string{"AGENTS.md": "x"}},
		{id: 5, name: ".github", pushed: "1", files: map[string]string{"AGENTS.md": "x\n"}},
	}
	h.must()
	same(t, "reports", h.reports.take(), "PUT o42 /v1/projects/_github", "PUT o42 /v1/projects/shop")
	same(t, "decisions", h.decisions.take(), "DELETE o42 /v1/decisions/_github", "PUT o42 /v1/decisions/shop")
	if got := h.decisions.kept["/v1/decisions/shop"]; !strings.Contains(got, `"owner":"Dana"`) || !strings.Contains(got, `"computer":"GitHub"`) {
		t.Error(got)
	}
	// Only the texts that gal needs were fetched, and none of them left.
	asked := strings.Join(h.hub.take(), "\n")
	for text, want := range map[string]bool{"our secret plans": false, "fn main() {}": false, "Use pnpm.\n@docs/a.md\n": true, "x\n": true, rules: true} {
		if strings.Contains(asked, sumOf(text)) != want {
			t.Errorf("fetched %q: %v", text, !want)
		}
	}
	for _, body := range h.reports.kept {
		if strings.Contains(body, "pnpm") || strings.Contains(body, h.l.work) {
			t.Error(body)
		}
	}
	// It is what gal says on a computer that has all files.
	folder := filepath.Join(t.TempDir(), "shop")
	for name, text := range h.hub.repos[0].files {
		os.MkdirAll(filepath.Dir(filepath.Join(folder, name)), 0o700)
		os.WriteFile(filepath.Join(folder, name), []byte(text), 0o600)
	}
	raw, err := h.l.gal(context.Background(), "send", "--show", folder)
	line, _, _ := strings.Cut(string(raw), "\n")
	if err != nil || !strings.Contains(line, h.reports.kept["/v1/projects/shop"]) {
		t.Errorf("%v\n%s\n%s", err, line, h.reports.kept["/v1/projects/shop"])
	}
	if left, _ := os.ReadDir(h.l.work); len(left) != 1 {
		t.Errorf("%d things are left in the work folder", len(left))
	}

	// Nothing has changed, so nothing is read or sent again.
	h.must()
	if asked := h.hub.take(); slices.ContainsFunc(asked, func(a string) bool { return strings.Contains(a, "/git/") }) || len(h.reports.take())+len(h.decisions.take()) > 0 {
		t.Errorf("%q", asked)
	}
	// A push to another branch: the files are the same.
	h.hub.repos[0].pushed = "2"
	h.must()
	if asked := strings.Join(h.hub.take(), "\n"); strings.Count(asked, "/git/trees/") != 1 || strings.Contains(asked, "/blobs/") || len(h.reports.take()) > 0 {
		t.Error(asked)
	}
	// Another main branch, and another version of gal. Neither is a push.
	h.hub.repos[0].branch = "next"
	h.must()
	if asked := strings.Join(h.hub.take(), "\n"); !strings.Contains(asked, "/git/trees/next") {
		t.Error(asked)
	}
	state := h.state()
	for id, known := range state.All {
		known.Gal = "gal 0.1.0"
		state.All[id] = known
	}
	h.l.store.For("o42").write(state)
	h.must()
	same(t, "reports", h.reports.take(), "PUT o42 /v1/projects/_github", "PUT o42 /v1/projects/shop")
	h.decisions.take()
	// Its rules are gone: the record must show that.
	h.hub.repos[0].pushed = "3"
	delete(h.hub.repos[0].files, ".agents/rules.gal")
	h.must()
	same(t, "decisions", h.decisions.take(), "DELETE o42 /v1/decisions/shop")
	h.reports.take()

	// Another name, and out of sight.
	h.hub.repos[0].name = "store"
	h.must()
	same(t, "reports", h.reports.take(), "DELETE o42 /v1/projects/shop", "PUT o42 /v1/projects/store")
	h.hub.repos = h.hub.repos[1:]
	h.must()
	same(t, "reports", h.reports.take(), "DELETE o42 /v1/projects/store")
}

// Whoever may push to a repository can't make its project go: not without the files, and not with too many.
func TestAProjectStaysAsLongAsItsRepository(t *testing.T) {
	h := start(t)
	shop := &repo{id: 1, name: "shop", pushed: "1", files: map[string]string{"AGENTS.md": "x\n", ".agents/rules.gal": rules}}
	h.hub.repos = []*repo{shop}
	h.must()
	first := h.reports.kept["/v1/projects/shop"]
	h.reports.take()
	h.decisions.take()

	files := shop.files
	shop.pushed, shop.truncated, shop.files = "2", true, map[string]string{"x": "y"}
	h.must()
	if known := h.state().All["1"]; known.Project != "shop" || known.Problem != errTooMany.Error() || len(h.reports.take())+len(h.decisions.take()) > 0 {
		t.Errorf("%+v", known)
	}
	shop.pushed, shop.truncated = "3", false
	h.must()
	same(t, "reports", h.reports.take(), "PUT o42 /v1/projects/shop")
	same(t, "decisions", h.decisions.take(), "DELETE o42 /v1/decisions/shop")
	if now := h.reports.kept["/v1/projects/shop"]; strings.Contains(now, "AGENTS.md\"") || !strings.Contains(first, "AGENTS.md\"") {
		t.Error(now)
	}
	shop.pushed, shop.files = "4", files
	h.must()
	same(t, "decisions", h.decisions.take(), "PUT o42 /v1/decisions/shop")
	if h.reports.kept["/v1/projects/shop"] != first {
		t.Error("it isn't as it was")
	}
}

// Two repositories never share a project (one_holder in formal/Reports.lean).
func TestANameBelongsToOneRepository(t *testing.T) {
	h := start(t)
	one := func(id int, name, text string) *repo {
		return &repo{id: id, name: name, pushed: "1", files: map[string]string{text: "x\n"}}
	}
	h.hub.repos = []*repo{one(1, ".github", "AGENTS.md")}
	h.must()
	first := h.reports.kept["/v1/projects/_github"]
	h.reports.take()

	// Somebody makes another one, whose name is the same in the other services.
	h.hub.repos = append(h.hub.repos, one(2, "_github", "GEMINI.md"))
	h.must()
	if state := h.state(); state.All["2"].Problem != errTaken.Error() || state.All["2"].Project != "" || h.reports.kept["/v1/projects/_github"] != first || len(h.reports.take()) > 0 {
		t.Errorf("%+v", state)
	}
	// It doesn't take the first one along when it goes, and gets the name when the first one goes.
	second := h.hub.repos[1]
	h.hub.repos = h.hub.repos[:1]
	h.must()
	if len(h.reports.take()) > 0 {
		t.Error("the project of another repository was taken away")
	}
	h.hub.repos = append(h.hub.repos, second)
	h.must()
	if h.state().All["2"].Problem != errTaken.Error() {
		t.Error("it has the name of another one")
	}
	h.hub.repos = []*repo{second}
	h.must()
	same(t, "reports", h.reports.take(), "DELETE o42 /v1/projects/_github", "PUT o42 /v1/projects/_github")
	if state := h.state(); state.All["2"].Problem != "" || state.All["2"].Project != "_github" {
		t.Errorf("%+v", state)
	}

	// Both are new, and are read at the same time.
	both := start(t)
	both.hub.repos = []*repo{one(1, ".github", "AGENTS.md"), one(2, "_github", "GEMINI.md")}
	both.reports.takes = 200 * time.Millisecond
	both.must()
	same(t, "reports", both.reports.take(), "PUT o42 /v1/projects/_github")

	// Two change their names with each other.
	h.hub.repos = []*repo{one(3, "a", "AGENTS.md"), one(4, "b", "GEMINI.md")}
	h.must()
	a, b := h.reports.kept["/v1/projects/a"], h.reports.kept["/v1/projects/b"]
	for range 20 {
		h.hub.repos[0].name, h.hub.repos[1].name = h.hub.repos[1].name, h.hub.repos[0].name
		h.must()
		if state := h.state(); state.All["3"].Project != h.hub.repos[0].name || state.All["4"].Project != h.hub.repos[1].name || h.reports.kept["/v1/projects/a"] == "" || h.reports.kept["/v1/projects/b"] == "" {
			t.Fatalf("%+v", state)
		}
	}
	if h.reports.kept["/v1/projects/a"] != a || h.reports.kept["/v1/projects/b"] != b {
		t.Error("a report stands under the wrong name")
	}
	// The old name can't be taken away yet: nothing is mixed up, and the next look tries it again.
	h.hub.repos[0].name = "c"
	h.reports.down = true
	h.must()
	if known := h.state().All["3"]; known.Name != "a" || known.Project != "a" {
		t.Errorf("%+v", known)
	}
	h.reports.down = false
	h.must()
	if known := h.state().All["3"]; known.Project != "c" || h.reports.kept["/v1/projects/a"] != "" {
		t.Errorf("%+v", known)
	}
	// It has left its old name, and its report doesn't arrive under the new one. The next look sends it, though nobody has pushed since.
	h.hub.repos[0].name = "d"
	h.reports.full = true
	h.must()
	if h.state().Waiting != 1 {
		t.Error("a report that didn't arrive counts")
	}
	h.reports.full = false
	h.must()
	if h.reports.kept["/v1/projects/c"] != "" || h.reports.kept["/v1/projects/d"] == "" || h.state().Waiting != 0 {
		t.Error("nobody sent its report again")
	}
}

// A repository can't ask what else is on the computer that reads it.
func TestARepositoryLearnsNothingAboutThisComputer(t *testing.T) {
	h := start(t)
	if err := os.WriteFile(filepath.Join(h.l.work, "there.md"), []byte("x"), 0o600); err != nil {
		t.Fatal(err)
	}
	for n, name := range []string{"there.md", "gone.md"} {
		hook := `{"hooks":{"Stop":[{"hooks":[{"type":"command","command":"./../../` + name + `"}]}]}}`
		h.hub.repos = append(h.hub.repos, &repo{id: n + 1, name: name, pushed: "1", files: map[string]string{"CLAUDE.md": "Use pnpm.\n@../../" + name + "\n", ".claude/settings.json": hook}})
	}
	h.must()
	there, gone := h.reports.kept["/v1/projects/there.md"], h.reports.kept["/v1/projects/gone.md"]
	if strings.Count(there, "lies outside the project") != 2 || strings.ReplaceAll(there, "there.md", "gone.md") != gone {
		t.Errorf("%s\n%s", there, gone)
	}
}

func TestOnlyWhatIsInTheRepositoryCounts(t *testing.T) {
	h := start(t)
	// Beside the folder in which a repository is laid out: ../../outside.md.
	outside := filepath.Join(h.l.work, "outside.md")
	if err := os.WriteFile(outside, []byte("x"), 0o600); err != nil {
		t.Fatal(err)
	}
	h.hub.repos = []*repo{
		{id: 1, name: "links", pushed: "1", files: map[string]string{"AGENTS.md": "Run the tests.\n", "@CLAUDE.md": "AGENTS.md", "skills/a/SKILL.md": "x", "@.claude/skills": "../skills", "@GEMINI.md": "docs/real.md", "docs/real.md": "real\n"}},
		{id: 2, name: "bad", pushed: "1", files: map[string]string{"AGENTS.md": "x\n", "@CLAUDE.md": outside, "@GEMINI.md": "../../outside.md", "../up.md": "x", "/etc/top.md": "x", "node_modules/a/CLAUDE.md": "x\n", "a/b/c/d/e/f/g/h/i/CLAUDE.md": "x\n"}},
	}
	// As text it stays inside, but the folder that it goes through is a link, from which .. leads out.
	h.hub.repos = append(h.hub.repos, &repo{id: 3, name: "through", pushed: "1", files: map[string]string{"AGENTS.md": "x\n", "a/f": "x", "@x/y/z/s": "../../../a", "x/y/CLAUDE.md": "inside\n", "@CLAUDE.md": "x/y/z/s/../../CLAUDE.md"}})
	h.must()
	if got := h.reports.kept["/v1/projects/through"]; !strings.Contains(got, `"name":"CLAUDE.md"`) {
		t.Error("the link doesn't stand for the file that is in the repository", got)
	}
	// One file with two names is one: Claude Code gets it.
	if got := h.reports.kept["/v1/projects/links"]; strings.Contains(got, "Claude Code doesn't get") || !strings.Contains(got, "GEMINI.md") {
		t.Error(got)
	}
	if !strings.Contains(strings.Join(h.hub.take(), "\n"), sumOf("real\n")) {
		t.Error("the file behind a link wasn't fetched")
	}
	if got := h.reports.kept["/v1/projects/bad"]; strings.Contains(got, `"name":"GEMINI.md"`) || strings.Contains(got, "CLAUDE.md\"") || !strings.Contains(got, `"name":"AGENTS.md"`) {
		t.Error(got)
	}
	if _, err := os.Stat(filepath.Join(h.l.work, "up.md")); err == nil {
		t.Error("a file was made outside")
	}
}

func TestNoLinkLeadsOut(t *testing.T) {
	t.Run("in one list", func(t *testing.T) { noLinkLeadsOut(t, 0) })
	t.Run("in many lists", func(t *testing.T) { noLinkLeadsOut(t, 12) })
}

func noLinkLeadsOut(t *testing.T, inOneList int) {
	h := start(t)
	if err := os.WriteFile(filepath.Join(h.l.work, "outside.md"), []byte("x"), 0o600); err != nil {
		t.Fatal(err)
	}
	h.hub.repos = []*repo{{id: 1, name: "r", most: inOneList, files: map[string]string{
		"a/f": "x", "x/y/outside.md": "x", "x/y/z/f": "x", "@up": "../outside.md", "@far": "../../../../../../../../../../etc/hostname", "@top": "/etc/hostname", "@s": "nowhere",
		// The folder a stands one step from the top, x/y/z/s three: .. through that link leads further out than it looks.
		"@x/y/z/s": "../../../a", "@through": "x/y/z/s/../../outside.md", "@good": "a/f", "@folder": "x/y",
		// The folder at the start of this path is a link itself.
		"@over": "folder/outside.md",
		// To a link, and to a place on this computer that has the name of a file here.
		"@twice": "good", "@x/place": "/y/z/f",
	}}}
	folder := filepath.Join(h.l.work, "r")
	if err := os.Mkdir(folder, 0o700); err != nil {
		t.Fatal(err)
	}
	root, err := os.OpenRoot(folder)
	if err != nil {
		t.Fatal(err)
	}
	defer root.Close()
	one := Repository{ID: 1, Name: "r", Full: "acme/r", Branch: "main"}
	tree, err := h.l.app.tree(context.Background(), "an hour", one)
	if err != nil {
		t.Fatal(err)
	}
	laid, err := h.l.layOut(context.Background(), "an hour", one, root, tree)
	if err != nil {
		t.Fatal(err)
	}
	if tree.Truncated != (inOneList > 0) || len(laid.later) > 0 != tree.Truncated {
		t.Errorf("%d links wait", len(laid.later))
	}
	for _, name := range slices.Sorted(maps.Keys(laid.later)) {
		if name == "up" || name == "far" || name == "top" {
			t.Errorf("GitHub would be asked where %s leads", name)
		}
		if err := laid.now(context.Background(), name); err != nil {
			t.Fatal(err)
		}
	}
	var links []string
	filepath.WalkDir(folder, func(path string, entry os.DirEntry, err error) error {
		if err == nil && entry.Type()&os.ModeSymlink != 0 {
			name, _ := filepath.Rel(folder, path)
			real, err := filepath.EvalSymlinks(path)
			to, _ := filepath.Rel(folder, real)
			if err != nil || !filepath.IsLocal(to) {
				t.Errorf("%s leads to %s: %v", name, real, err)
			}
			links = append(links, name+" -> "+to)
		}
		return err
	})
	same(t, "links", links, "folder -> x/y", "good -> a/f", "through -> x/y/outside.md", "x/y/z/s -> a")
}

func TestFilesComeInTheOrderOfTheScan(t *testing.T) {
	want := []string{"A.md", "a", "a/B", "a/b", "a/b/c", "a b", "a-b/c", "a.md", "ab", "é", "\u4e00", "\U0001f600", "\U0001f600/a", "\ue000", "\uffee"}
	got := slices.Clone(want)
	slices.Reverse(got)
	slices.SortFunc(got, inOrder)
	if !slices.Equal(got, want) {
		t.Errorf("%q", got)
	}
}

func TestALargeRepositorySaysTheSameAsItsFolder(t *testing.T) {
	t.Run("in one list", func(t *testing.T) { sameAsItsFolder(t, 0) })
	t.Run("in many lists", func(t *testing.T) { sameAsItsFolder(t, 1000) })
	t.Run("in a long list of one folder", func(t *testing.T) { sameAsItsFolder(t, mostFiles+500) })
}

func sameAsItsFolder(t *testing.T, inOneList int) {
	h := start(t)
	files := map[string]string{"AGENTS.md": "Use tabs.\n", "@CLAUDE.md": "z/far/last.md", "z/far/last.md": "Use spaces.\n", "d/node_modules/m/CLAUDE.md": "no\n", "z/GEMINI.md": "too late\n", ".claude/rules/a.md": "---\npaths: d/x9*\n---\nx\n"}
	// Names that sort in another way by their bytes than by their folders, or than in JavaScript.
	for _, name := range []string{"d.md", "d-e/f", "d/a", "d/é", "d/\uffee", "d/\U0001f600"} {
		files[name] = "x"
	}
	for n := range mostFiles + 300 {
		files[fmt.Sprintf("d/x%d/f%d", n%60, n)] = "x"
	}
	for n := range 300 {
		files[fmt.Sprintf("z/more/%d", n)] = "x"
	}
	h.hub.repos = []*repo{{id: 1, name: "large", pushed: "1", files: files, most: inOneList}}
	most := 0
	h.hub.seen = func(path string) {
		if strings.Contains(path, "/git/blobs/") {
			n := 0
			filepath.WalkDir(h.l.work, func(_ string, entry os.DirEntry, _ error) error {
				if entry != nil && entry.Type().IsRegular() {
					n++
				}
				return nil
			})
			most = max(most, n)
		}
	}
	h.must()
	if most < mostFiles || most > mostFiles+2 {
		t.Errorf("%d files were made", most)
	}
	asked := strings.Join(h.hub.take(), "\n")
	if lists := strings.Count(asked, "/git/trees/"); inOneList == 0 && lists != 1 || lists > 60 || strings.Contains(asked, h.hub.repos[0].folders()["d/node_modules/"]) {
		t.Errorf("GitHub was asked for %d lists", lists)
	}
	tree, err := h.l.app.tree(context.Background(), "an hour", Repository{Full: "acme/large", Branch: "main"})
	for _, file := range tree.Files {
		if files[file.Path]+files["@"+file.Path] == "" {
			t.Fatalf("there is no %s in it", file.Path)
		}
	}
	if err != nil {
		t.Fatal(err)
	}
	// It holds the files that the scan comes to first, and one more.
	var first, kept []string
	for name := range files {
		if name[0] != '@' && counts(File{Type: "blob", Path: name}) {
			first = append(first, name)
		}
	}
	slices.SortFunc(first, inOrder)
	for _, file := range inScan(tree.Files) {
		if !file.link() {
			kept = append(kept, file.Path)
		}
	}
	if inOneList > 0 && len(kept) != mostFiles+1 || !slices.Equal(kept[:mostFiles+1], first[:mostFiles+1]) {
		t.Errorf("%d files are kept, or not the first", len(kept))
	}
	for range 2 {
		if inOneList == 0 {
			break
		}
		if file, err := tree.rest.find(context.Background(), "z/far/last.md"); err != nil || file.Path != "z/far/last.md" || file.Sum != sumOf("Use spaces.\n") {
			t.Errorf("found %+v: %v", file, err)
		}
		if file, err := tree.rest.find(context.Background(), "z/far/nothing"); err != nil || file.Path != "" {
			t.Errorf("found %+v: %v", file, err)
		}
	}
	// gal scan looks at ten times as many files. So the folder gets those that this service looks at, and what the link leads to.
	left := first[mostFiles:]
	slices.Sort(left)
	whole := filepath.Join(t.TempDir(), "large")
	for name, text := range files {
		if _, isLeft := slices.BinarySearch(left, name); isLeft && name != "z/far/last.md" {
			continue
		}
		name, isLink := strings.CutPrefix(name, "@")
		at := filepath.Join(whole, name)
		err := os.MkdirAll(filepath.Dir(at), 0o700)
		if isLink {
			err = errors.Join(err, os.Symlink(text, at))
		} else {
			err = errors.Join(err, os.WriteFile(at, []byte(text), 0o600))
		}
		if err != nil {
			t.Fatal(err)
		}
	}
	if err := os.Mkdir(filepath.Join(whole, ".git"), 0o700); err != nil {
		t.Fatal(err)
	}
	raw, err := h.l.gal(context.Background(), "send", "--show", whole)
	if err != nil {
		t.Fatal(err)
	}
	var want Said
	if err := json.NewDecoder(strings.NewReader(string(raw))).Decode(&want); err != nil {
		t.Fatal(err)
	}
	got := h.reports.kept[want.Path]
	if plain(t, got) != plain(t, string(want.Body)) {
		t.Errorf("read from GitHub:\n%s\nread from the folder:\n%s", got, want.Body)
	}
	if !strings.Contains(got, `"name":"CLAUDE.md"`) || strings.Contains(got, `"name":"GEMINI.md"`) {
		t.Error(got)
	}
}

// plain is the same report without the time in it.
func plain(t *testing.T, raw string) string {
	var all map[string]any
	if err := json.Unmarshal([]byte(raw), &all); err != nil {
		t.Fatal(err, raw)
	}
	delete(all, "at")
	out, _ := json.Marshal(all)
	return string(out)
}

func TestALargeRepositoryNeedsFewQuestions(t *testing.T) {
	h := start(t)
	files := map[string]string{"AGENTS.md": "x\n"}
	for n := range 3000 {
		files[fmt.Sprintf("d%d/a", n)], files[fmt.Sprintf("d%d/b", n)] = "x", fmt.Sprint(n)
	}
	// Git has these in another order than their names alone.
	for _, name := range []string{"q.md", "q/r", "q-s"} {
		files["d10/"+name] = "x"
	}
	h.hub.repos = []*repo{{id: 1, name: "large", pushed: "1", files: files, most: 8000}}
	h.must()
	if lists := strings.Count(strings.Join(h.hub.take(), "\n"), "/git/trees/"); lists != 2 || h.state().All["1"].Project != "large" {
		t.Errorf("GitHub was asked for %d lists: %+v", lists, h.state())
	}
}

func TestALinkIsFollowedWhenItIsNeeded(t *testing.T) {
	for _, most := range []int{0, mostLinks} {
		h := start(t)
		files := map[string]string{"@CLAUDE.md": "z/last.md", "z/last.md": "Use spaces.\n", "@GEMINI.md": "z/nothing.md", "@AGENTS.md": "z"}
		for n := range mostLinks + 50 {
			files[fmt.Sprintf("@.a%d/l", n%7)+strconv.Itoa(n)] = "../z/n" + strconv.Itoa(n)
		}
		h.hub.repos = []*repo{{id: 1, name: "links", pushed: "1", files: files, most: most}}
		h.must()
		got := h.reports.kept["/v1/projects/links"]
		if !strings.Contains(got, `"name":"CLAUDE.md"`) || strings.Contains(got, `"name":"GEMINI.md"`) || strings.Contains(got, `"name":"AGENTS.md"`) {
			t.Errorf("%d in one list: %s %+v", most, got, h.state().All)
		}
		if lists := strings.Count(strings.Join(h.hub.take(), "\n"), "/git/trees/"); lists > 20 {
			t.Errorf("GitHub was asked for %d lists", lists)
		}
	}
}

func TestLinksWithoutEndArentKept(t *testing.T) {
	for _, most := range []int{0, 1000} {
		h := start(t)
		files := map[string]string{"AGENTS.md": "x\n"}
		for n := range mostFiles + 10 {
			files[fmt.Sprintf("@d%d/%d", n%50, n)] = "../AGENTS.md"
		}
		h.hub.repos = []*repo{{id: 1, name: "links", pushed: "1", files: files, most: most}}
		h.must()
		if problem := h.state().All["1"].Problem; problem != errTooMany.Error() {
			t.Errorf("%d in one list: %q", most, problem)
		}
		if tree, _ := h.l.app.tree(context.Background(), "an hour", Repository{Full: "acme/links", Branch: "main"}); most > 0 && len(tree.Files) > mostFiles+1 {
			t.Errorf("%d links are kept", len(tree.Files))
		}
	}
}

func TestNoRepositoryTakesTheTurnOfTheOthers(t *testing.T) {
	wide, wordy := map[string]string{}, map[string]string{}
	for n := range 200 {
		wide[fmt.Sprintf("d%d/a", n)], wide[fmt.Sprintf("d%d/b", n)] = "x", fmt.Sprint(n)
		wordy[fmt.Sprintf("d%d/CLAUDE.md", n)] = fmt.Sprintf("Rule %d.\n", n)
	}
	for what, slow := range map[string]*repo{"/git/trees/": {files: wide, most: 250}, "/git/blobs/": {files: wordy}} {
		h := start(t)
		slow.id, slow.name, slow.pushed = 1, "slow", "1"
		h.hub.repos = []*repo{slow, {id: 2, name: "shop", pushed: "1", files: map[string]string{"AGENTS.md": "x\n"}}}
		var takes atomic.Int64
		takes.Store(int64(50 * time.Millisecond))
		h.hub.seen = func(path string) {
			if strings.Contains(path, "/slow"+what) {
				time.Sleep(time.Duration(takes.Load()))
			}
		}
		h.l.long = 2 * time.Second
		h.must()
		if state := h.state(); state.Waiting != 0 || state.All["1"].Problem != errSlow.Error() || state.All["2"].Project != "shop" {
			t.Errorf("%s %+v", what, state)
		}
		// The last question may still be on its way.
		time.Sleep(4 * time.Duration(takes.Load()))
		h.hub.take()
		*h.now = h.now.Add(-30 * time.Minute)
		h.must()
		if asked := strings.Join(h.hub.take(), "\n"); strings.Contains(asked, "/slow/") {
			t.Errorf("%s: it is tried again after half an hour", what)
		}
		// GitHub is fast again, and nobody has pushed.
		takes.Store(0)
		h.l.long = time.Minute
		h.must()
		if one := h.state().All["1"]; one.Problem != "" || !one.Again.IsZero() {
			t.Errorf("%s %+v", what, one)
		}
	}
}

func TestAGalThatHangsIsGivenUp(t *testing.T) {
	h := start(t)
	h.l.program = filepath.Join(t.TempDir(), "gal")
	if err := os.WriteFile(h.l.program, []byte("#!/bin/sh\n[ \"$1\" = --version ] && echo gal || exec /bin/sleep 60\n"), 0o700); err != nil {
		t.Fatal(err)
	}
	h.hub.repos = []*repo{{id: 1, name: "shop", pushed: "1", files: map[string]string{"AGENTS.md": "x\n"}}}
	h.l.long = time.Second
	h.must()
	if state := h.state(); state.Waiting != 0 || state.All["1"].Problem != errSlow.Error() {
		t.Errorf("%+v", state)
	}
}

func TestAProblemOfAnOlderVersionIsTriedAgain(t *testing.T) {
	h := start(t)
	h.hub.repos = []*repo{{id: 1, name: "shop", pushed: "1", files: map[string]string{"AGENTS.md": "x\n"}}}
	h.must()
	store := h.l.store.For("o42")
	state, err := store.read()
	one := state.All["1"]
	one.Problem, one.By, one.Tree, one.Project = errTooMany.Error(), "an older one", "", ""
	state.All["1"] = one
	if err := errors.Join(err, store.write(state)); err != nil {
		t.Fatal(err)
	}
	h.must()
	if one := h.state().All["1"]; one.Problem != "" || one.Project != "shop" {
		t.Errorf("%+v", one)
	}
}

// Somebody can make this with a few hundred bytes: a folder in it stands for more folders than anybody can visit.
func TestAFolderInItselfHasAnEnd(t *testing.T) {
	var in []File
	sums := map[string][]File{}
	for level := range deepest {
		in = nil
		for n := range 100 {
			in = append(in, File{Path: fmt.Sprintf("%02d", n), Type: "tree", Mode: "040000", Sum: strconv.Itoa(level)})
		}
		sums[strconv.Itoa(level+1)] = in
	}
	sums["0"] = nil
	p := part{known: sums, looks: mostLooks}
	done := make(chan error)
	go func() { done <- p.walk(context.Background(), in, "") }()
	select {
	case err := <-done:
		if !errors.Is(err, errTooMany) {
			t.Error(err)
		}
	case <-time.After(10 * time.Second):
		t.Fatal("it doesn't end")
	}
}

func TestWhatIsRememberedHasAnEnd(t *testing.T) {
	tree := Tree{Sum: "x"}
	for n := range mostHeld / 2 {
		tree.Files = append(tree.Files, File{Path: fmt.Sprint(n), Type: "blob", Mode: "100644", Sum: sumOf("x")})
	}
	raw, _ := json.Marshal(tree)
	all := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, _ *http.Request) { w.Write(raw) }))
	defer all.Close()
	p := part{app: App{Site: github.Site{Address: all.URL, Client: all.Client()}}, asks: 100}
	for list := range 6 {
		sum := fmt.Sprint(list)
		var err error
		if list%2 == 0 {
			_, err = p.only(context.Background(), sum)
		} else {
			_, err = p.names(context.Background(), sum)
		}
		held := 0
		for _, files := range p.known {
			held += len(files)
		}
		if err != nil || held > mostHeld || len(p.known[sum]) != mostHeld/2 {
			t.Fatalf("after %d lists there are %d names: %v", list+1, held, err)
		}
	}
}

func TestNoRepositoryUsesUpTheQuestions(t *testing.T) {
	h := start(t)
	files := map[string]string{}
	for n := range 2 * mostLists {
		files[fmt.Sprintf("d%d/a", n)], files[fmt.Sprintf("d%d/b", n)] = "x", fmt.Sprint(n)
	}
	h.hub.repos = []*repo{{id: 1, name: "wide", pushed: "1", files: files, most: 2 * mostLists}}
	h.must()
	if problem := h.state().All["1"].Problem; problem != errTooMany.Error() {
		t.Errorf("%q", problem)
	}
	if n := strings.Count(strings.Join(h.hub.take(), "\n"), "/git/trees/"); n != mostLists+1 {
		t.Errorf("GitHub was asked %d times", n)
	}
	h.must()
	if asked := strings.Join(h.hub.take(), "\n"); strings.Contains(asked, "/git/trees/") {
		t.Error("it is asked again, and nobody has changed anything")
	}
}

func TestWhatFailsIsTriedAgain(t *testing.T) {
	h := start(t)
	files := map[string]string{"AGENTS.md": "x\n"}
	h.hub.repos = []*repo{{id: 1, name: "a", pushed: "1", files: files}, {id: 2, name: "b", pushed: "1", files: files}, {id: 3, name: "large", pushed: "1", files: files, truncated: true}}
	h.hub.broken["/repos/acme/b/"] = 500
	h.must()
	if state := h.state(); state.Waiting != 1 || len(state.All) != 2 || state.All["3"].Problem != errTooMany.Error() {
		t.Errorf("%+v", state)
	}
	same(t, "reports", h.reports.take(), "PUT o42 /v1/projects/a")
	clear(h.hub.broken)
	h.reports.down = true
	h.must()
	if state := h.state(); state.Waiting != 1 {
		t.Errorf("a report that didn't arrive counts: %+v", state)
	}
	h.reports.down = false
	h.hub.take()
	h.must()
	same(t, "reports", h.reports.take(), "PUT o42 /v1/projects/b")
	if asked := strings.Join(h.hub.take(), "\n"); strings.Contains(asked, "/large/") {
		t.Error("what can't be read was asked for again, and nobody has changed it")
	}

	// GitHub wants no more questions: the others wait too, as long as it says.
	for i := range 40 {
		h.hub.repos = append(h.hub.repos, &repo{id: 10 + i, name: fmt.Sprintf("r%d", i), pushed: "1", files: files})
	}
	h.hub.broken["/git/trees/"] = 429
	h.must()
	if n := strings.Count(strings.Join(h.hub.take(), "\n"), "/git/trees/"); n > 3*atOnce {
		t.Errorf("asked %d times", n)
	}
	if wait := h.next["o42"].Sub(*h.now); wait != 20*time.Minute {
		t.Errorf("waits %v", wait)
	}
	clear(h.hub.broken)
	*h.now = h.now.Add(19 * time.Minute)
	h.l.round(context.Background(), h.theInvited, h.next)
	if slices.ContainsFunc(h.hub.take(), func(a string) bool { return strings.Contains(a, "/repos/") }) {
		t.Error("it didn't wait")
	}
	h.must()
	if state := h.state(); state.Waiting != 0 || len(state.All) != 43 {
		t.Errorf("%d waiting, %d known", state.Waiting, len(state.All))
	}
}

func TestALargeTeamDoesntKeepTheOthersWaiting(t *testing.T) {
	h := start(t)
	for i := range 30 {
		h.hub.repos = append(h.hub.repos, &repo{id: 10 + i, name: fmt.Sprintf("r%d", i), pushed: "1", files: map[string]string{"AGENTS.md": "x\n"}})
	}
	h.l.turn = time.Second
	h.hub.slow.Store(10)
	h.must()
	if state := h.state(); state.Waiting != 30-len(state.All) || len(state.All) == 0 || state.Waiting == 0 || h.next["o42"].After(*h.now) {
		t.Fatalf("%d waiting, %d known, next look in %v", state.Waiting, len(state.All), h.next["o42"].Sub(*h.now))
	}
	// What was read stays, and the rest comes after it.
	h.l.turn = time.Minute
	h.hub.slow.Store(-1)
	h.must()
	if state := h.state(); state.Waiting != 0 || len(state.All) != 30 {
		t.Errorf("%d waiting, %d known", state.Waiting, len(state.All))
	}
}

func TestATeamThatTakesTheAppAwayIsForgotten(t *testing.T) {
	h := start(t)
	h.hub.repos = []*repo{{id: 1, name: "shop", pushed: "1", files: map[string]string{"AGENTS.md": "x\n", ".agents/rules.gal": rules}}}
	h.must()
	h.reports.take()
	h.decisions.take()
	teams := h.hub.teams

	// An error isn't an empty list, and another app knows nothing about it.
	h.hub.broken["/app/installations"] = 500
	if h.later() == nil || len(h.reports.take()) > 0 {
		t.Error("an error took a team away")
	}
	clear(h.hub.broken)
	h.hub.teams = []map[string]any{}
	kept := h.l.app.ID
	state := h.state()
	state.App = "another"
	h.l.store.For("o42").write(state)
	h.must()
	if len(h.reports.take()) > 0 {
		t.Error("another app took a team away")
	}
	state.App = kept
	h.l.store.For("o42").write(state)

	// Who stops the app for a while keeps what is there, and nothing new is read.
	h.hub.teams = []map[string]any{{"id": 5, "suspended_at": "2026-12-24T12:00:00Z", "account": teams[0]["account"]}}
	h.hub.take()
	h.must()
	if asked := h.hub.take(); len(asked) != 1 || len(h.reports.take()) > 0 {
		t.Errorf("%q", asked)
	}
	h.hub.teams = []map[string]any{}
	h.reports.down = true
	h.must()
	if len(h.state().All) != 1 {
		t.Error("it was forgotten before its reports were gone")
	}
	h.reports.down = false
	h.decisions.take()
	h.must()
	same(t, "reports", h.reports.take(), "DELETE o42 /v1/projects/shop")
	same(t, "decisions", h.decisions.take(), "DELETE o42 /v1/decisions/shop")
	if h.state().App != "" {
		t.Error("something is left")
	}
}

func TestOnlyInvitedTeamsAreRead(t *testing.T) {
	h := start(t)
	h.hub.repos = []*repo{{id: 1, name: "shop", pushed: "1", files: map[string]string{"AGENTS.md": "x\n"}}}
	for _, invited := range []api.Invited{{}, {List: []string{"other"}, Open: true}} {
		h.theInvited = invited
		h.must()
	}
	if asked := h.hub.take(); slices.ContainsFunc(asked, func(a string) bool { return strings.Contains(a, "access_tokens") }) || len(h.reports.take()) > 0 {
		t.Errorf("%q", asked)
	}
	h.theInvited = api.Invited{Open: true}
	h.must()
	same(t, "reports", h.reports.take(), "PUT o42 /v1/projects/shop")
	for kind, team := range map[string]string{"Organization": "o7", "User": "u7", "Enterprise": ""} {
		var one Installation
		one.Account.ID, one.Account.Type = 7, kind
		if one.team() != team {
			t.Errorf("%s: %s", kind, one.team())
		}
	}
}

func TestATeamSeesOnlyItsOwn(t *testing.T) {
	h := start(t)
	h.hub.repos = []*repo{{id: 1, name: "shop", pushed: "1", files: map[string]string{"AGENTS.md": "x\n"}}, {id: 2, name: "site", pushed: "1", files: map[string]string{"x": "y"}}, {id: 3, name: "large", pushed: "1", truncated: true, files: map[string]string{"x": "y"}}}
	h.must()
	page, err := h.l.app.connect(context.Background())
	if err != nil || page != "https://github.com/apps/gal/installations/new" {
		t.Errorf("%s %v", page, err)
	}
	var connect atomic.Value
	connect.Store(page)
	handler := newHandler(h.l, &connect)
	ask := func(team, word string) (Answer, int) {
		r := httptest.NewRequest("GET", "/v1/repositories", nil)
		r.Header.Set("Authorization", "Bearer "+word)
		r.Header.Set(api.Team, team)
		w := httptest.NewRecorder()
		handler.ServeHTTP(w, r)
		var a Answer
		json.Unmarshal(w.Body.Bytes(), &a)
		return a, w.Code
	}
	if a, code := ask("o42", "between us"); code != 200 || !a.Connected || a.Account != "Acme" || a.Found != 3 || a.WithFiles != 1 || a.Waiting != 0 || a.ReadAt.IsZero() || len(a.Problems) != 1 || a.Problems[0].Name != "large" || a.Connect != page {
		t.Errorf("%d %+v", code, a)
	}
	if a, code := ask("o43", "between us"); code != 200 || a.Connected || a.Account != "" || a.Found != 0 || len(a.Problems) != 0 {
		t.Errorf("%d %+v", code, a)
	}
	if _, code := ask("o42", "x"); code != 401 {
		t.Error(code)
	}
}

func TestTheKeyIsRead(t *testing.T) {
	key, _ := rsa.GenerateKey(rand.Reader, 2048)
	second, _ := x509.MarshalPKCS8PrivateKey(key)
	for kind, raw := range map[string][]byte{"RSA PRIVATE KEY": x509.MarshalPKCS1PrivateKey(key), "PRIVATE KEY": second} {
		if got, err := readKey(pem.EncodeToMemory(&pem.Block{Type: kind, Bytes: raw})); err != nil || !got.Equal(key) {
			t.Errorf("%s: %v", kind, err)
		}
	}
	for _, bad := range []string{"", "x", string(pem.EncodeToMemory(&pem.Block{Type: "RSA PRIVATE KEY", Bytes: []byte("x")}))} {
		if _, err := readKey([]byte(bad)); err == nil {
			t.Errorf("%q is a key", bad)
		}
	}
	file := filepath.Join(t.TempDir(), "key.pem")
	os.WriteFile(file, pem.EncodeToMemory(&pem.Block{Type: "PRIVATE KEY", Bytes: second}), 0o600)
	all := map[string]string{"GITHUB_CLIENT_ID": "app", "GITHUB_PRIVATE_KEY_FILE": file, "GAL_TOKEN": "x", "GAL_DATA": t.TempDir()}
	for without := range all {
		_, _, _, err := settings(func(name string) string {
			if name == without {
				return ""
			}
			return all[name]
		})
		if without == "GAL_DATA" {
			continue
		}
		if err == nil || !strings.Contains(err.Error(), without) {
			t.Errorf("without %s: %v", without, err)
		}
	}
	if l, address, _, err := settings(func(name string) string { return all[name] }); err != nil || address != "127.0.0.1:8415" || l.app.Address != "https://github.com" || l.program != "gal" {
		t.Errorf("%s %v", address, err)
	}
}

// Whoever leaves in the middle of a reading isn't brought back by the end of it.
func TestATeamThatLeavesStaysGone(t *testing.T) {
	h := start(t)
	for i := range 20 {
		h.hub.repos = append(h.hub.repos, &repo{id: 10 + i, name: fmt.Sprintf("r%d", i), pushed: "1", files: map[string]string{"AGENTS.md": "x\n"}})
	}
	begun := make(chan struct{})
	var once sync.Once
	h.hub.seen = func(path string) {
		if strings.Contains(path, "/r5/") {
			once.Do(func() { close(begun) })
		}
	}
	handler := newHandler(h.l, &atomic.Value{})
	leave := func() int {
		r := httptest.NewRequest("DELETE", "/v1/everything", nil)
		r.Header.Set("Authorization", "Bearer between us")
		r.Header.Set(api.Team, "o42")
		w := httptest.NewRecorder()
		handler.ServeHTTP(w, r)
		return w.Code
	}
	// GitHub refuses: then nothing is said to be gone.
	h.hub.mu.Lock()
	h.hub.broken["/app/installations/5"] = 500
	h.hub.mu.Unlock()
	if code := leave(); code != 500 {
		t.Error(code)
	}
	h.hub.mu.Lock()
	clear(h.hub.broken)
	h.hub.mu.Unlock()
	h.reports.takes = 20 * time.Millisecond
	over := make(chan error)
	go func() { over <- h.later() }()
	<-begun
	if code := leave(); code != 204 {
		t.Error(code)
	}
	h.reports.take()
	if err := <-over; err != nil {
		t.Error(err)
	}
	h.must()
	if left := h.reports.take(); len(left) > 0 || h.state().App != "" || len(h.hub.teams) > 0 {
		t.Errorf("it came back: %q, %q, %v", left, h.state().App, h.hub.teams)
	}
	// Once more, and for a team that never was here, it is the same.
	if code := leave(); code != 204 {
		t.Error(code)
	}
}

// What the scan says has no room. The rules are gone all the same, and the record has to say so, or they look as if they counted.
func TestWhatOneServiceRefusesTheOtherStillGets(t *testing.T) {
	h := start(t)
	h.hub.repos = []*repo{{id: 1, name: "a", pushed: "1", files: map[string]string{"AGENTS.md": "x\n", ".agents/rules.gal": rules}}}
	h.must()
	h.decisions.take()
	h.reports.full = true
	h.hub.repos[0].pushed, h.hub.repos[0].files = "2", map[string]string{"AGENTS.md": "x\n"}
	h.must()
	same(t, "decisions", h.decisions.take(), "DELETE o42 /v1/decisions/a")
	if h.state().Waiting != 1 {
		t.Error("a report that didn't arrive counts")
	}
}
