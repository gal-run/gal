package main

import (
	"crypto/sha256"
	"encoding/base64"
	"encoding/json"
	"errors"
	"io"
	"io/fs"
	"net/http"
	"net/http/httptest"
	"net/url"
	"os"
	"path/filepath"
	"strings"
	"sync"
	"testing"
	"time"

	"github.com/gal-run/gal/products/gal/services/internal/api"
	"github.com/gal-run/gal/products/gal/services/internal/github"
)

const webApp = "https://gal.example.com"

// site stands in for GitHub: people, the organizations they are in, and the tokens that count now.
type site struct {
	*httptest.Server
	mu sync.Mutex
	// who signs in next, and what GitHub says about them
	who     account
	in      []map[string]any
	codes   map[string]string
	tokens  map[string]bool
	refuses string
}

func gitHub(t *testing.T) *site {
	s := &site{codes: map[string]string{}, tokens: map[string]bool{}}
	mux := http.NewServeMux()
	mux.HandleFunc("POST /login/oauth/access_token", func(w http.ResponseWriter, r *http.Request) {
		s.mu.Lock()
		defer s.mu.Unlock()
		sum := sha256.Sum256([]byte(r.FormValue("code_verifier")))
		want, ok := s.codes[r.FormValue("code")]
		delete(s.codes, r.FormValue("code"))
		// GitHub also answers a refusal with 200.
		if !ok || want != base64.RawURLEncoding.EncodeToString(sum[:]) || r.FormValue("client_secret") != "the secret" {
			io.WriteString(w, `{"error":"bad_verification_code"}`)
			return
		}
		s.tokens["t1"] = true
		io.WriteString(w, `{"access_token":"t1"}`)
	})
	mux.HandleFunc("DELETE /api/v3/applications/app/token", func(w http.ResponseWriter, r *http.Request) {
		s.mu.Lock()
		defer s.mu.Unlock()
		if id, secret, _ := r.BasicAuth(); id == "app" && secret == "the secret" {
			clear(s.tokens)
			w.WriteHeader(204)
		}
	})
	says := func(what func(r *http.Request) any) http.HandlerFunc {
		return func(w http.ResponseWriter, r *http.Request) {
			s.mu.Lock()
			defer s.mu.Unlock()
			token, _ := strings.CutPrefix(r.Header.Get("Authorization"), "Bearer ")
			if !s.tokens[token] || s.refuses != "" && strings.HasSuffix(r.URL.Path, s.refuses) {
				w.WriteHeader(403)
				return
			}
			json.NewEncoder(w).Encode(what(r))
		}
	}
	mux.HandleFunc("GET /api/v3/user", says(func(*http.Request) any { return s.who }))
	mux.HandleFunc("GET /api/v3/user/memberships/orgs", says(func(r *http.Request) any {
		if r.FormValue("page") != "1" {
			return []any{}
		}
		return s.in
	}))
	s.Server = httptest.NewServer(mux)
	t.Cleanup(s.Close)
	return s
}

func in(id int64, name, role, state string) map[string]any {
	return map[string]any{"state": state, "role": role, "organization": map[string]any{"id": id, "login": name}}
}

// behind stands in for each of the other services and says what came to it.
func behind(t *testing.T) *url.URL {
	s := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		body, _ := io.ReadAll(r.Body)
		json.NewEncoder(w).Encode(map[string]any{"asked": r.Method + " " + r.URL.String(), "team": r.Header[api.Team], "word": r.Header.Get("Authorization"), "cookie": r.Header.Get("Cookie"), "body": string(body)})
	}))
	t.Cleanup(s.Close)
	at, _ := url.Parse(s.URL)
	return at
}

type here struct {
	t       *testing.T
	a       accounts
	github  *site
	handler http.Handler
	now     *time.Time
}

func start(t *testing.T, invited api.Invited) here {
	site, now := gitHub(t), time.Date(2026, 12, 24, 12, 0, 0, 0, time.UTC)
	folder := api.Folder(t.TempDir())
	a := accounts{
		github:  GitHub{github.Site{Address: site.URL, Client: site.Client()}, "app", "the secret", webApp + "/auth/github/callback"},
		people:  People{api.Folder(folder.Path("sessions")), api.Folder(folder.Path("keys")), 8 * time.Hour, func() time.Time { return now }, &sync.Mutex{}},
		invited: invited, web: webApp, token: "between us", lanes: &api.Lanes{},
	}
	a.configurations, a.enforcements, a.governance, a.compliance, a.repositories = behind(t), behind(t), behind(t), behind(t), behind(t)
	handler, err := newHandler(a)
	if err != nil {
		t.Fatal(err)
	}
	return here{t, a, site, handler, &now}
}

// ask is one request of a browser. with is its cookies, headers, or both.
func (h here) ask(method, path, body string, with ...any) *httptest.ResponseRecorder {
	r := httptest.NewRequest(method, path, strings.NewReader(body))
	for _, one := range with {
		switch one := one.(type) {
		case []*http.Cookie:
			for _, c := range one {
				if c.MaxAge >= 0 {
					r.AddCookie(c)
				}
			}
		case [2]string:
			r.Header.Set(one[0], one[1])
		}
	}
	w := httptest.NewRecorder()
	h.handler.ServeHTTP(w, r)
	return w
}

// yes is the person who says yes at GitHub: it gives the way back.
func (h here) yes(w *httptest.ResponseRecorder) string {
	h.t.Helper()
	at, err := url.Parse(w.Header().Get("Location"))
	if err != nil || !strings.HasPrefix(at.String(), h.github.URL+"/login/oauth/authorize?") {
		h.t.Fatalf("not at GitHub: %d %s", w.Code, w.Header().Get("Location"))
	}
	h.github.mu.Lock()
	h.github.codes["c1"] = at.Query().Get("code_challenge")
	h.github.mu.Unlock()
	return "/auth/github/callback?code=c1&state=" + at.Query().Get("state")
}

// enter signs somebody in and gives their cookies and where they are then.
func (h here) enter(who account, orgs ...map[string]any) ([]*http.Cookie, string) {
	h.t.Helper()
	h.github.who, h.github.in = who, orgs
	first := h.ask("GET", "/auth/github?redirect=/projects/shop", "")
	last := h.ask("GET", h.yes(first), "", first.Result().Cookies())
	return last.Result().Cookies(), last.Header().Get("Location")
}

// plain gives the sign-in under the name that services use between them.
func plain(cookies []*http.Cookie) (out []*http.Cookie) {
	for _, c := range cookies {
		if c.Name == "__Host-"+signedIn {
			out = append(out, &http.Cookie{Name: signedIn, Value: c.Value})
		}
	}
	return out
}

func (h here) status(cookies []*http.Cookie) (user struct {
	User *struct {
		ID    string
		Login string
		Team  Team
		Teams []Team
		// Waiting is said to the web app.
		Waiting bool
	}
}) {
	if err := json.Unmarshal(h.ask("GET", "/auth/status", "", cookies).Body.Bytes(), &user); err != nil {
		h.t.Fatal(err)
	}
	return user
}

var (
	open = api.Invited{Open: true}
	dana = account{7, "Dana"}
	acme = in(42, "Acme", "admin", "active")
)

func TestAPersonSignsInAndIsInTheirOrganizations(t *testing.T) {
	h := start(t, open)
	cookies, where := h.enter(dana, acme, in(43, "Shop", "member", "active"), in(44, "Bills", "billing_manager", "active"), in(45, "Soon", "admin", "pending"))
	if where != webApp+"/projects/shop" {
		t.Errorf("went to %s", where)
	}
	user := h.status(cookies).User
	if user == nil || user.Login != "Dana" || len(user.Teams) != 3 || user.Team != (Team{"o42", "Acme", "admin"}) || user.Teams[1] != (Team{"o43", "Shop", "member"}) || user.Teams[2] != (Team{"u7", "Dana", "admin"}) {
		t.Errorf("%+v", user)
	}
	// Another app of the company has a cookie of the same name for all its addresses, and a browser sends that one first. It changes nothing here.
	old := []*http.Cookie{{Name: signedIn, Value: "old"}}
	if both := h.status(append(old, cookies...)).User; both == nil || both.ID != user.ID {
		t.Errorf("with the cookie of another app: %+v", both)
	}
	if one := h.status(plain(cookies)).User; one != nil {
		t.Errorf("a cookie that any address of the company can set signs somebody in: %+v", one)
	}
	// Another service asks who somebody is, and for which team. These numbers stay the same.
	if me := h.ask("GET", "/auth/me", "", plain(cookies)); me.Code != 200 || strings.TrimSpace(me.Body.String()) != `{"team":{"id":"o42","name":"Acme","role":"admin"},"user":{"id":"github:7","login":"Dana"}}` || h.ask("GET", "/auth/me", "", nil).Code != 401 {
		t.Errorf("%d %s", me.Code, me.Body)
	}
	// Dana takes another name at GitHub, and is still the same person.
	again, _ := h.enter(account{7, "Dana-Lee"}, acme)
	if now := h.status(again).User; user.ID != "github:7" || now.ID != user.ID || now.Login != "Dana-Lee" {
		t.Errorf("%+v is now %+v", user, now)
	}
	if len(h.github.tokens) != 0 {
		t.Error("the token of GitHub still counts")
	}
	for _, c := range cookies {
		if !strings.HasPrefix(c.Name, "__Host-") || c.Path != "/" || !c.HttpOnly || !c.Secure || c.SameSite != http.SameSiteLaxMode || c.Domain != "" {
			t.Errorf("%s: %+v", c.Name, c)
		}
	}
	// Neither the word nor the token of GitHub lies in a file.
	filepath.Walk(filepath.Dir(string(h.a.people.sessions)), func(path string, info os.FileInfo, _ error) error {
		if info.Mode().IsRegular() {
			raw, _ := os.ReadFile(path)
			for _, c := range cookies {
				if c.Value != "" && strings.Contains(path+string(raw), c.Value) || strings.Contains(string(raw), "t1") {
					t.Errorf("%s: %s", path, raw)
				}
			}
		}
		return nil
	})
}

func TestASignInCountsOnlyInTheBrowserThatBeganIt(t *testing.T) {
	h := start(t, open)
	h.github.who = dana
	first := h.ask("GET", "/auth/github", "")
	other := h.ask("GET", "/auth/github", "")
	way := h.yes(first)
	connected := h.ask("GET", "/auth/github/callback?code=c1&installation_id=5&setup_action=install", "")
	if connected.Header().Get("Location") != webApp+"/projects" || strings.Contains(strings.Join(connected.Header()["Set-Cookie"], " "), signedIn+"=") {
		t.Errorf("after connecting repositories: %d %v", connected.Code, connected.Header())
	}
	for name, w := range map[string]*httptest.ResponseRecorder{
		"without a cookie":     h.ask("GET", way, ""),
		"another browser":      h.ask("GET", way, "", other.Result().Cookies()),
		"another state":        h.ask("GET", way+"x", "", first.Result().Cookies()),
		"no state":             h.ask("GET", "/auth/github/callback?code=c1", "", first.Result().Cookies()),
		"no code":              h.ask("GET", strings.Replace(way, "code=c1&", "", 1), "", first.Result().Cookies()),
		"a code of nobody":     h.ask("GET", strings.Replace(way, "c1", "c2", 1), "", first.Result().Cookies()),
		"the person said no":   h.ask("GET", way+"&error=access_denied", "", first.Result().Cookies()),
		"GitHub is in trouble": h.ask("GET", way+"&error=server_error", "", first.Result().Cookies()),
	} {
		want := map[string]string{"no state": "missing_state", "no code": "missing_code", "a code of nobody": "authentication_failed", "the person said no": "access_denied", "GitHub is in trouble": "authentication_failed"}[name]
		if want == "" {
			want = "invalid_state"
		}
		if w.Header().Get("Location") != webApp+"/auth/error?error="+want || strings.Contains(strings.Join(w.Header()["Set-Cookie"], " "), signedIn+"=") {
			t.Errorf("%s: %d %v", name, w.Code, w.Header())
		}
	}
	if w := h.ask("GET", way, "", first.Result().Cookies()); w.Header().Get("Location") != webApp+"/" {
		t.Errorf("the right one: %v", w.Header())
	}
	// Whoever can't be asked about is not signed in.
	for _, path := range []string{"/user", "/orgs"} {
		h.github.refuses = path
		if _, where := h.enter(dana, acme); where != webApp+"/auth/error?error=authentication_failed" {
			t.Errorf("GitHub refuses %s: %s", path, where)
		}
	}
}

func TestOnlyWhoIsInvitedComesIn(t *testing.T) {
	for _, c := range []struct {
		env   map[string]string
		mode  string
		teams string
	}{
		{map[string]string{}, "closed", ""},
		{map[string]string{"GAL_SIGNIN_OPEN": "TRUE"}, "closed", ""},
		{map[string]string{"GAL_SIGNIN_OPEN": "true"}, "open", "Acme Shop Dana"},
		{map[string]string{"GAL_SIGNIN_ALLOWLIST": " , "}, "closed", ""},
		{map[string]string{"GAL_SIGNIN_ALLOWLIST": "noa", "GAL_SIGNIN_OPEN": "true"}, "allowlist", ""},
		{map[string]string{"GAL_SIGNIN_ALLOWLIST": "noa, ACME"}, "allowlist", "Acme"},
		{map[string]string{"GAL_SIGNIN_ALLOWLIST": "dana"}, "allowlist", "Dana"},
	} {
		env := map[string]string{"GAL_DATA": t.TempDir(), "GITHUB_CLIENT_ID": "app", "GITHUB_CLIENT_SECRET": "s", "GAL_TOKEN": "x", "GAL_WEB": webApp}
		for k, v := range c.env {
			env[k] = v
		}
		a, _, _, err := settings(func(k string) string { return env[k] })
		if err != nil {
			t.Fatal(err)
		}
		h := start(t, a.invited)
		if h.a.invited.Mode() != c.mode {
			t.Errorf("%v: %s", c.env, h.a.invited.Mode())
		}
		if c.mode == "closed" {
			if w := h.ask("GET", "/auth/github", ""); w.Header().Get("Location") != webApp+"/auth/error?error=closed" {
				t.Errorf("%v: %v", c.env, w.Header())
			}
			continue
		}
		cookies, where := h.enter(dana, acme, in(43, "Shop", "member", "active"))
		if c.teams == "" {
			if where != webApp+"/auth/error?error=invite_only&login=Dana" || h.status(cookies).User != nil {
				t.Errorf("%v: %s", c.env, where)
			}
			continue
		}
		var names []string
		for _, team := range h.status(cookies).User.Teams {
			names = append(names, team.Name)
		}
		if strings.Join(names, " ") != c.teams {
			t.Errorf("%v: %v", c.env, names)
		}
		// Who is taken off the list is out at once, also with a sign-in from before.
		h.a.invited = api.Invited{List: []string{"noa"}}
		h.handler, _ = newHandler(h.a)
		if h.status(cookies).User != nil || h.ask("GET", "/v1/projects", "", cookies).Code != 401 {
			t.Errorf("%v: still in", c.env)
		}
	}
}

func TestASignInEnds(t *testing.T) {
	h := start(t, open)
	cookies, _ := h.enter(dana, acme)
	*h.now = h.now.Add(8*time.Hour - time.Second)
	if h.status(cookies).User == nil {
		t.Error("it ended too early")
	}
	*h.now = h.now.Add(time.Second)
	if h.status(cookies).User != nil {
		t.Error("it counts after eight hours")
	}
	again, _ := h.enter(dana, acme)
	h.a.people.sweep()
	if files, _ := os.ReadDir(string(h.a.people.sessions)); len(files) != 1 || h.status(again).User == nil {
		t.Errorf("%d files", len(files))
	}
	if w := h.ask("POST", "/auth/logout", "", again); w.Code != 204 || h.status(again).User != nil {
		t.Errorf("signed out: %d", w.Code)
	}
	// Who changes the team just while somebody signs out doesn't bring the sign-in back.
	word, session := "gone", Session{Login: "Dana", Team: "o42", Teams: []Team{{"o42", "Acme", admin}}, Until: h.now.Add(time.Hour)}
	if err := h.a.people.Look(word, session, "o42"); !errors.Is(err, fs.ErrNotExist) {
		t.Errorf("a sign-in that is over was written: %v", err)
	}
	if _, ok := h.a.people.Who(word); ok {
		t.Error("it counts again")
	}
	// A page of another site can't sign anybody out, or make a key.
	again, _ = h.enter(dana, acme)
	for _, path := range []string{"/auth/logout", "/auth/keys", "/auth/team"} {
		if w := h.ask("POST", path, `{"name":"x"}`, again, [2]string{"Sec-Fetch-Site", "cross-site"}); w.Code != 403 {
			t.Errorf("%s: %d", path, w.Code)
		}
		if w := h.ask("POST", path, `{"name":"x"}`, again, [2]string{"Origin", "https://evil.example"}); w.Code != 403 {
			t.Errorf("%s: %d", path, w.Code)
		}
	}
	if h.ask("POST", "/auth/logout", "", again, [2]string{"Origin", webApp}).Code != 204 {
		t.Error("the web app itself is refused")
	}
}

func TestEachTeamHasItsOwn(t *testing.T) {
	h := start(t, open)
	cookies, _ := h.enter(dana, acme, in(43, "Shop", "member", "active"))
	noa, _ := h.enter(account{8, "Noa"}, in(43, "Shop", "admin", "active"))
	type got struct {
		Asked, Word, Cookie, Body string
		Team                      []string
	}
	see := func(w *httptest.ResponseRecorder) (g got) {
		if w.Code != 200 {
			t.Fatalf("%d %s", w.Code, w.Body)
		}
		json.Unmarshal(w.Body.Bytes(), &g)
		return g
	}
	// Whatever a browser says about the team, only the sign-in counts.
	for _, path := range []string{"/v1/projects", "/v1/projects/shop", "/v1/computers", "/v1/proofs/shop", "/v1/decisions", "/v1/evidence/shop", "/v1/repositories"} {
		g := see(h.ask("GET", path+"?team=o43", "", cookies, [2]string{api.Team, "o43"}, [2]string{"Authorization", "Bearer x"}))
		if g.Asked != "GET "+path || strings.Join(g.Team, " ") != "o42" || g.Word != "Bearer between us" || g.Cookie != "" {
			t.Errorf("%s: %+v", path, g)
		}
	}
	if w := h.ask("POST", "/auth/team", `{"team":"o43"}`, cookies); w.Code != 204 {
		t.Fatalf("%d %s", w.Code, w.Body)
	}
	if g := see(h.ask("GET", "/v1/projects", "", cookies)); strings.Join(g.Team, " ") != "o43" {
		t.Errorf("%+v", g)
	}
	// Only a team that they are in.
	for _, team := range []string{"o42", "u7", "", "../o42"} {
		if w := h.ask("POST", "/auth/team", `{"team":"`+team+`"}`, noa); w.Code != 404 {
			t.Errorf("%s: %d", team, w.Code)
		}
	}
	// What the studies know is for everybody, and goes without the word between the services.
	if g := see(h.ask("GET", "/v1/agents", "")); g.Word != "" || g.Team != nil {
		t.Errorf("%+v", g)
	}
	for _, path := range []string{"/v1/projects", "/v1/proofs/shop", "/v1/evidence/shop", "/v1/repositories", "/auth/keys"} {
		if w := h.ask("GET", path, ""); w.Code != 401 {
			t.Errorf("%s without a sign-in: %d", path, w.Code)
		}
	}
	// A person reads. Only computers send.
	if w := h.ask("PUT", "/v1/projects/shop", "{}", cookies); w.Code != 401 {
		t.Errorf("a person sent: %d", w.Code)
	}
}

func TestAComputerSendsWithAKeyOfItsTeam(t *testing.T) {
	h := start(t, open)
	cookies, _ := h.enter(dana, acme, in(43, "Shop", "member", "active"))
	w := h.ask("POST", "/auth/keys", `{"name":" Laptop "}`, cookies)
	var key struct{ ID, Name, By, Key string }
	json.Unmarshal(w.Body.Bytes(), &key)
	if w.Code != 201 || !strings.HasPrefix(key.Key, "gal_o42_") || key.Name != "Laptop" || key.By != "Dana" {
		t.Fatalf("%d %s", w.Code, w.Body)
	}
	with := func(word string) [2]string { return [2]string{"Authorization", "Bearer " + word} }
	sent := h.ask("PUT", "/v1/proofs/shop/tower", `{"a":1}`, with(key.Key), [2]string{api.Team, "o43"})
	if !strings.Contains(sent.Body.String(), `"team":["o42"]`) || !strings.Contains(sent.Body.String(), `"body":"{\"a\":1}"`) || !strings.Contains(sent.Body.String(), "PUT /v1/proofs/shop/tower") {
		t.Errorf("%d %s", sent.Code, sent.Body)
	}
	for name, word := range map[string]string{"none": "", "the word between the services": "between us", "of another team": strings.Replace(key.Key, "o42", "o43", 1), "one letter more": key.Key + "x", "its sum": "gal_o42_" + key.ID, "a way out": "gal_../o42_x"} {
		if w := h.ask("PUT", "/v1/projects/shop", "{}", with(word)); w.Code != 401 {
			t.Errorf("%s: %d", name, w.Code)
		}
	}
	// When its team is no longer invited, it stops. (Teams.lean: send_only_with_its_key)
	for name, invited := range map[string]api.Invited{"another team": {List: []string{"shop"}}, "nobody": {}} {
		now := h
		now.a.invited = invited
		now.handler, _ = newHandler(now.a)
		if w := now.ask("PUT", "/v1/projects/shop", "{}", with(key.Key)); w.Code != 401 {
			t.Errorf("only %s is invited: %d", name, w.Code)
		}
	}
	// It can't read, and it opens no page. (Teams.lean: a_key_never_reads)
	for _, path := range []string{"/v1/projects", "/v1/projects/shop", "/auth/keys"} {
		if w := h.ask("GET", path, "", with(key.Key)); w.Code != 401 {
			t.Errorf("%s with a key: %d", path, w.Code)
		}
	}
	// The list doesn't show the key again, and no file holds it.
	if list := h.ask("GET", "/auth/keys", "", cookies).Body.String(); !strings.Contains(list, "Laptop") || strings.Contains(list, key.Key) {
		t.Error(list)
	}
	raw, _ := os.ReadFile(h.a.people.keys.For("o42").Path(key.ID + ".json"))
	if len(raw) == 0 || strings.Contains(string(raw), key.Key) {
		t.Errorf("%s", raw)
	}
	// Who works in this team next time sees it first.
	if user := h.status(func() []*http.Cookie { c, _ := h.enter(dana, in(41, "Abc", "admin", "active"), acme); return c }()).User; user.Team.ID != "o42" {
		t.Errorf("%+v", user.Team)
	}
	// In Shop, Dana is no owner.
	h.ask("POST", "/auth/team", `{"team":"o43"}`, cookies)
	if w := h.ask("POST", "/auth/keys", `{"name":"x"}`, cookies); w.Code != 403 {
		t.Errorf("a member made a key: %d", w.Code)
	}
	if w := h.ask("DELETE", "/auth/keys/"+key.ID, "", cookies); w.Code != 403 {
		t.Errorf("a member took a key away: %d", w.Code)
	}
	// The owner of another team can't take it away either.
	noa, _ := h.enter(account{8, "Noa"}, in(43, "Shop", "admin", "active"))
	for _, id := range []string{key.ID, "../@o42/" + key.ID, "x"} {
		if w := h.ask("DELETE", "/auth/keys/"+url.PathEscape(id), "", noa); w.Code != 404 {
			t.Errorf("%s: %d", id, w.Code)
		}
	}
	h.ask("POST", "/auth/team", `{"team":"o42"}`, cookies)
	for _, body := range []string{`{}`, `{"name":" "}`, `{"name":"` + strings.Repeat("x", 101) + `"}`, `{"name":"x","team":"o43"}`} {
		if w := h.ask("POST", "/auth/keys", body, cookies); w.Code != 400 {
			t.Errorf("%.40s: %d", body, w.Code)
		}
	}
	if w := h.ask("DELETE", "/auth/keys/"+key.ID, "", cookies); w.Code != 204 {
		t.Errorf("%d", w.Code)
	}
	if w := h.ask("PUT", "/v1/projects/shop", "{}", with(key.Key)); w.Code != 401 {
		t.Errorf("it counts after it was taken away: %d", w.Code)
	}
}

func TestThePersonComesBackOnlyToThisWebApp(t *testing.T) {
	for raw, want := range map[string]string{"/projects/shop?a=1#b": "/projects/shop?a=1#b", "": "/", "projects": "/", "//evil.example": "/", "/\\evil.example": "/", "https://evil.example/": "/", "/a\nb": "/", "/auth/logout": "/", "/AUTH/github": "/", "/login": "/", "/v1/projects": "/", "/%2F/evil.example": "/", "/%zz": "/"} {
		if got := back(raw); got != want {
			t.Errorf("%q: %q, want %q", raw, got, want)
		}
	}
}

func TestWhatIsMissingIsNamed(t *testing.T) {
	good := map[string]string{"GAL_DATA": t.TempDir(), "GITHUB_CLIENT_ID": "app", "GITHUB_CLIENT_SECRET": "s", "GAL_TOKEN": "x", "GAL_WEB": webApp}
	for _, c := range [][3]string{{"", "", ""}, {"GITHUB_CLIENT_ID", "", "GITHUB_CLIENT_ID"}, {"GITHUB_CLIENT_SECRET", "", "GITHUB_CLIENT_SECRET"}, {"GAL_TOKEN", "", "GAL_TOKEN"}, {"GAL_WEB", "", "GAL_WEB"},
		{"GAL_WEB", "http://gal.example.com", "https"}, {"GAL_WEB", "http://127.0.0.1:3000", ""}, {"GAL_WEB", "https://gal.example.com/x", "GAL_WEB"}, {"GAL_GOVERNANCE_URL", "nowhere", "GAL_GOVERNANCE_URL"}, {"GITHUB_URL", "ftp://x", "GITHUB_URL"}} {
		_, _, _, err := settings(func(k string) string {
			if k == c[0] {
				return c[1]
			}
			return good[k]
		})
		if (err == nil) != (c[2] == "") || err != nil && !strings.Contains(err.Error(), c[2]) {
			t.Errorf("%v: %v", c, err)
		}
	}
}

// Teams.lean: read_only_own, send_only_with_its_key and closed_is_closed, with a list that another program keeps.
func TestOnlyATeamThatIsLetInUsesAnything(t *testing.T) {
	list := filepath.Join(t.TempDir(), "teams")
	h := start(t, api.Invited{List: []string{"noa"}, File: list})
	let := func(text string) {
		t.Helper()
		if err := os.WriteFile(list, []byte(text), 0o600); err != nil {
			t.Fatal(err)
		}
	}
	let("o42\n")
	cookies, _ := h.enter(dana, acme, in(43, "Shop", "admin", "active"))
	var key struct{ Key string }
	json.Unmarshal(h.ask("POST", "/auth/keys", `{"name":"x"}`, cookies).Body.Bytes(), &key)
	uses := func(cookies []*http.Cookie) [3]int {
		return [3]int{h.ask("GET", "/v1/projects", "", cookies).Code, h.ask("GET", "/v1/proofs/shop", "", cookies).Code, h.ask("PUT", "/v1/projects/shop", "{}", [2]string{"Authorization", "Bearer " + key.Key}).Code}
	}
	in, out := [3]int{200, 200, 200}, [3]int{403, 403, 403}
	// Each change counts at once. A number is a whole one, a name isn't a number, and without the file nobody of it is in.
	for text, want := range map[string][3]int{"o42": in, "o7\r\no42\r\n": in, "": out, "o420\no4\n": out, "Acme": out, "O42": out, "o42,o43": out} {
		let(text)
		if got := uses(cookies); got != want || h.status(cookies).User.Waiting != (want == out) {
			t.Errorf("%q: %v", text, got)
		}
	}
	if err := os.Remove(list); err != nil || uses(cookies) != out {
		t.Error("without the file somebody is in", err)
	}
	let("o42\n")
	// Another team of the same person isn't in with it, and can't get a key.
	h.ask("POST", "/auth/team", `{"team":"o43"}`, cookies)
	if h.ask("GET", "/v1/projects", "", cookies).Code != 403 || h.ask("POST", "/auth/keys", `{"name":"x"}`, cookies).Code != 403 || !h.status(cookies).User.Waiting {
		t.Error("Shop came in with Acme")
	}
	// What the studies know is for everybody, and who is on the list is in without the file.
	noa, _ := h.enter(account{8, "Noa"})
	if h.ask("GET", "/v1/agents", "", cookies).Code != 200 || h.ask("GET", "/v1/projects", "", noa).Code != 200 || h.status(noa).User.Waiting {
		t.Error("Noa is on the list")
	}
}

func TestATeamTakesEverythingAlongAndLeaves(t *testing.T) {
	list := filepath.Join(t.TempDir(), "teams")
	h := start(t, api.Invited{File: list})
	os.WriteFile(list, []byte("o42"), 0o600)
	// Each service remembers who asked what, and can be slow or down.
	var mu sync.Mutex
	var asked []string
	down, wait, came := "", make(chan struct{}), make(chan struct{}, 1)
	service := func(name string) *url.URL {
		s := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
			if r.Method == "PUT" {
				came <- struct{}{}
				<-wait
			}
			mu.Lock()
			defer mu.Unlock()
			asked = append(asked, r.Method+" "+name+" "+r.Header.Get(api.Team)+" "+r.Header.Get("Authorization"))
			if down == name {
				w.WriteHeader(500)
				return
			}
			io.WriteString(w, `{"a":"`+name+`"}`)
		}))
		t.Cleanup(s.Close)
		at, _ := url.Parse(s.URL)
		return at
	}
	h.a.repositories, h.a.configurations, h.a.enforcements, h.a.governance = service("repositories"), service("configurations"), service("enforcements"), service("governance")
	h.handler, _ = newHandler(h.a)
	take := func() (out []string) {
		mu.Lock()
		defer mu.Unlock()
		out, asked = asked, nil
		return out
	}
	cookies, _ := h.enter(dana, acme, in(43, "Shop", "member", "active"))
	var key struct{ ID, Key string }
	json.Unmarshal(h.ask("POST", "/auth/keys", `{"name":"Laptop"}`, cookies).Body.Bytes(), &key)
	// It stays theirs when the team is no longer let in.
	os.WriteFile(list, nil, 0o600)
	w := h.ask("GET", "/auth/everything", "", cookies)
	var all map[string]json.RawMessage
	if err := json.Unmarshal(w.Body.Bytes(), &all); err != nil || w.Code != 200 || string(all["governance"]) != `{"a":"governance"}` || len(all) != 7 || !strings.Contains(string(all["keys"]), "Laptop") || strings.Contains(w.Body.String(), key.Key) {
		t.Errorf("%v %d %s", err, w.Code, w.Body)
	}
	if got := take(); len(got) != 4 || got[0] != "GET repositories o42 Bearer between us" {
		t.Errorf("%q", got)
	}
	// A file that isn't whole doesn't come at all.
	down = "governance"
	if w := h.ask("GET", "/auth/everything", "", cookies); w.Code != 502 || strings.Contains(w.Body.String(), "configurations") {
		t.Errorf("%d %s", w.Code, w.Body)
	}
	take()
	// Only an owner takes it along or deletes it, and only with the name of the team.
	for _, body := range []string{"", "{}", `{"name":"acme"}`, `{"name":"Shop"}`} {
		if w := h.ask("DELETE", "/auth/everything", body, cookies); w.Code != 400 {
			t.Errorf("%q: %d", body, w.Code)
		}
	}
	h.ask("POST", "/auth/team", `{"team":"o43"}`, cookies)
	for _, method := range []string{"GET", "DELETE"} {
		if w := h.ask(method, "/auth/everything", `{"name":"Shop"}`, cookies); w.Code != 403 || len(take()) != 0 {
			t.Errorf("a member: %s %d", method, w.Code)
		}
	}
	h.ask("POST", "/auth/team", `{"team":"o42"}`, cookies)
	// If one doesn't answer, nobody hears that all is gone.
	if w := h.ask("DELETE", "/auth/everything", `{"name":"Acme"}`, cookies); w.Code != 502 {
		t.Error(w.Code)
	}
	down = ""
	os.WriteFile(list, []byte("o42"), 0o600)
	json.Unmarshal(h.ask("POST", "/auth/keys", `{"name":"Laptop"}`, cookies).Body.Bytes(), &key)
	take()
	// What is on its way arrives before the rest is deleted, and after that the key is worth nothing. (Leaving.lean: nothing_comes_back)
	with := [2]string{"Authorization", "Bearer " + key.Key}
	first, last := make(chan int, 1), make(chan int, 1)
	go func() { first <- h.ask("PUT", "/v1/projects/shop", "{}", with).Code }()
	<-came
	go func() { last <- h.ask("DELETE", "/auth/everything", `{"name":"Acme"}`, cookies).Code }()
	select {
	case code := <-last:
		t.Errorf("it didn't wait: %d", code)
		last <- code
	case <-time.After(100 * time.Millisecond):
	}
	close(wait)
	if a, b := <-first, <-last; a != 200 || b != 204 {
		t.Errorf("%d %d", a, b)
	}
	got := take()
	if want := "PUT configurations|DELETE repositories|DELETE configurations|DELETE enforcements|DELETE governance"; strings.ReplaceAll(strings.Join(got, "|"), " o42 Bearer between us", "") != want {
		t.Errorf("%q", got)
	}
	if w := h.ask("PUT", "/v1/projects/shop", "{}", with); w.Code != 401 {
		t.Errorf("the key still counts: %d", w.Code)
	}
	// A report that has shown its key and waits while everything is deleted finds that the key is gone.
	json.Unmarshal(h.ask("POST", "/auth/keys", `{"name":"Laptop"}`, cookies).Body.Bytes(), &key)
	lane := h.a.lanes.Of("o42")
	lane.Lock()
	go func() {
		first <- h.ask("PUT", "/v1/projects/shop", "{}", [2]string{"Authorization", "Bearer " + key.Key}).Code
	}()
	time.Sleep(100 * time.Millisecond)
	if err := h.a.people.ForgetAll("o42"); err != nil {
		t.Fatal(err)
	}
	lane.Unlock()
	if code := <-first; code != 401 {
		t.Errorf("it came in with a key that was gone: %d", code)
	}
	// Without the service that reads at GitHub, there is nothing of it to delete. If it should be there, or was there once, that it doesn't answer stops it.
	gone := httptest.NewServer(nil)
	h.a.repositories, _ = url.Parse(gone.URL)
	gone.Close()
	was := t.TempDir()
	for folder, want := range map[string]int{"": 502, was: 502, filepath.Join(was, "never"): 204} {
		h.a.mayLack = folder
		h.handler, _ = newHandler(h.a)
		if w := h.ask("DELETE", "/auth/everything", `{"name":"Acme"}`, cookies); w.Code != want {
			t.Errorf("%q: %d", folder, w.Code)
		}
	}
}
