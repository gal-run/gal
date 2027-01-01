// Command accounts-api signs people in with GitHub and stands in front of the other three services. A person sees what their teams have sent, and a computer
// with a key of a team can send for it. A team is an organization of GitHub, so nobody adds people here: who is in it there is in it here.
//
// It is only for a team that wants a sign-in. Without it the other services and the web app work as before, with one word for everybody (GAL_TOKEN).
package main

import (
	"cmp"
	"context"
	"crypto/sha256"
	"crypto/subtle"
	"encoding/base64"
	"errors"
	"io/fs"
	"log"
	"net/http"
	"net/http/httputil"
	"net/url"
	"os"
	"path/filepath"
	"slices"
	"strconv"
	"strings"
	"sync"
	"time"

	"github.com/gal-run/gal/products/gal/services/internal/api"
	"github.com/gal-run/gal/products/gal/services/internal/github"
)

const (
	signedIn  = "gal_session"
	signingIn = "gal_sign_in"
	// A person has this long to say yes at GitHub.
	patience = 10 * time.Minute
	mostKeys = 100
)

// alone is the team of one person: what they send for themselves.
func alone(who account) Team {
	return Team{"u" + strconv.FormatInt(who.ID, 10), who.Login, admin}
}

// only gives the teams that are invited.
func only(i api.Invited, teams []Team) []Team {
	return slices.DeleteFunc(slices.Clone(teams), func(t Team) bool { return !i.Has(t.Name) })
}

type accounts struct {
	github  GitHub
	people  People
	invited api.Invited
	// web is the address of the web app, and services are those of the other three.
	web                                                                string
	configurations, enforcements, governance, compliance, repositories *url.URL
	// token is the word between this service and the other three.
	token string
	// mayLack is the folder of the repositories service, if nobody has said where that service is. Then it may not be there at all.
	mayLack string
	// What is on its way has to arrive before all of a team is deleted.
	lanes *api.Lanes
}

// named is the name of a cookie in the browser. With HTTPS it says that only this address may set it, so a cookie of the same name from another address of the
// same company can't take its place.
func (a accounts) named(name string) string {
	if strings.HasPrefix(a.web, "https:") {
		return "__Host-" + name
	}
	return name
}

func (a accounts) cookie(name, value string, most time.Duration) *http.Cookie {
	named := a.named(name)
	c := &http.Cookie{Name: named, Value: value, Path: "/", HttpOnly: true, Secure: named != name, SameSite: http.SameSiteLaxMode, MaxAge: int(most.Seconds())}
	if value == "" {
		c.MaxAge = -1
	}
	return c
}

// back is where the person wanted to go. It is always a page of the web app.
func back(raw string) string {
	at, err := url.Parse(raw)
	odd := func(r rune) bool { return r == '\\' || r < ' ' || r == 0x7f }
	if err != nil || !strings.HasPrefix(raw, "/") || strings.HasPrefix(raw, "//") || at.Host != "" || strings.ContainsFunc(raw, odd) || strings.HasPrefix(at.Path, "//") {
		return "/"
	}
	if first, _, _ := strings.Cut(strings.TrimPrefix(at.Path, "/"), "/"); slices.Contains([]string{"auth", "v1", "login"}, strings.ToLower(first)) {
		return "/"
	}
	return raw
}

func challenge(verifier string) string {
	all := sha256.Sum256([]byte(verifier))
	return base64.RawURLEncoding.EncodeToString(all[:])
}

// begin sends a person to GitHub. What it has to know afterwards stays in their browser, so nobody can finish the sign-in of somebody else.
func (a accounts) begin(w http.ResponseWriter, r *http.Request) {
	if a.invited.Mode() == "closed" {
		a.wrong(w, r, "closed", "")
		return
	}
	state, verifier := secret(), secret()
	kept := strings.Join([]string{state, verifier, base64.RawURLEncoding.EncodeToString([]byte(back(r.URL.Query().Get("redirect"))))}, ".")
	http.SetCookie(w, a.cookie(signingIn, kept, patience))
	http.Redirect(w, r, a.github.address(state, challenge(verifier), r.URL.Query().Get("force_select") == "true"), http.StatusFound)
}

func (a accounts) wrong(w http.ResponseWriter, r *http.Request, why, login string) {
	q := url.Values{"error": {why}}
	if login != "" {
		q.Set("login", login)
	}
	http.Redirect(w, r, a.web+"/auth/error?"+q.Encode(), http.StatusFound)
}

func (a accounts) finish(w http.ResponseWriter, r *http.Request) {
	http.SetCookie(w, a.cookie(signingIn, "", 0))
	q := r.URL.Query()
	switch code := q.Get("error"); {
	case code == "access_denied":
		a.wrong(w, r, code, "")
		return
	case code != "":
		log.Printf("GitHub didn't sign somebody in: %.80q", code)
		a.wrong(w, r, "authentication_failed", "")
		return
	case q.Get("state") == "" && q.Get("installation_id") != "":
		// Not a sign-in: somebody has connected repositories, and the app at GitHub asks for an authorization with that. Its code isn't used.
		http.Redirect(w, r, a.web+"/projects", http.StatusFound)
		return
	case q.Get("state") == "":
		a.wrong(w, r, "missing_state", "")
		return
	case q.Get("code") == "":
		a.wrong(w, r, "missing_code", "")
		return
	}
	kept, err := r.Cookie(a.named(signingIn))
	if err != nil {
		a.wrong(w, r, "invalid_state", "")
		return
	}
	parts := strings.Split(kept.Value, ".")
	if len(parts) != 3 || subtle.ConstantTimeCompare([]byte(parts[0]), []byte(q.Get("state"))) != 1 {
		a.wrong(w, r, "invalid_state", "")
		return
	}
	ctx, cancel := context.WithTimeout(r.Context(), 8*time.Second)
	defer cancel()
	who, in, err := a.github.person(ctx, q.Get("code"), parts[1])
	if err != nil {
		log.Print(err)
		a.wrong(w, r, "authentication_failed", "")
		return
	}
	teams := only(a.invited, append(in, alone(who)))
	if len(teams) == 0 {
		a.wrong(w, r, "invite_only", who.Login)
		return
	}
	word, err := a.people.Begin(who, teams)
	if err != nil {
		log.Print(err)
		a.wrong(w, r, "authentication_failed", "")
		return
	}
	http.SetCookie(w, a.cookie(signedIn, word, a.people.For))
	where, _ := base64.RawURLEncoding.DecodeString(parts[2])
	http.Redirect(w, r, a.web+back(string(where)), http.StatusFound)
}

// signed is the person whose browser asks, with the teams that are still invited.
func (a accounts) signed(r *http.Request) (word string, session Session, ok bool) {
	return a.holds(r, a.named(signedIn))
}

func (a accounts) holds(r *http.Request, cookie string) (word string, session Session, ok bool) {
	c, err := r.Cookie(cookie)
	if err != nil {
		return "", Session{}, false
	}
	session, ok = a.people.Who(c.Value)
	if session.Teams = only(a.invited, session.Teams); !ok || len(session.Teams) == 0 {
		return "", Session{}, false
	}
	if session.team().ID == "" {
		session.Team = session.Teams[0].ID
	}
	return c.Value, session, true
}

// person answers only somebody who is signed in.
func (a accounts) person(next func(w http.ResponseWriter, r *http.Request, word string, session Session)) http.HandlerFunc {
	return func(w http.ResponseWriter, r *http.Request) {
		word, session, ok := a.signed(r)
		if !ok {
			api.Send(w, http.StatusUnauthorized, api.Problem{Error: "sign in first"})
			return
		}
		next(w, r, word, session)
	}
}

func (a accounts) status(w http.ResponseWriter, r *http.Request) {
	type user struct {
		ID    string `json:"id"`
		Login string `json:"login"`
		Team  Team   `json:"team"`
		Teams []Team `json:"teams"`
		// Waiting is true while nobody has let the team in.
		Waiting bool `json:"waiting"`
	}
	out := struct {
		Mode string `json:"signInMode"`
		// Web is also where computers send to.
		Web  string `json:"web"`
		User *user  `json:"user"`
	}{a.invited.Mode(), a.web, nil}
	if _, session, ok := a.signed(r); ok {
		team := session.team()
		out.User = &user{session.ID, session.Login, team, session.Teams, !a.invited.Uses(team.ID, team.Name)}
	}
	w.Header().Set("Cache-Control", "private, no-store")
	api.Send(w, http.StatusOK, out)
}

// me says to another service who the person is whose sign-in it was given, and for which team they are here. A service always calls it by its plain name.
func (a accounts) me(w http.ResponseWriter, r *http.Request) {
	_, session, ok := a.holds(r, signedIn)
	if !ok {
		api.Send(w, http.StatusUnauthorized, api.Problem{Error: "sign in first"})
		return
	}
	api.Send(w, http.StatusOK, map[string]any{"user": map[string]string{"id": session.ID, "login": session.Login}, "team": session.team()})
}

func (a accounts) logout(w http.ResponseWriter, r *http.Request) {
	if c, err := r.Cookie(a.named(signedIn)); err == nil {
		if err := a.people.End(c.Value); err != nil {
			log.Print(err)
			api.Send(w, http.StatusServiceUnavailable, api.Problem{Error: "the sign-in couldn't be ended: try again"})
			return
		}
	}
	http.SetCookie(w, a.cookie(signedIn, "", 0))
	w.WriteHeader(http.StatusNoContent)
}

func (a accounts) look(w http.ResponseWriter, r *http.Request, word string, session Session) {
	var want struct {
		Team string `json:"team"`
	}
	if err := api.Read(w, r, &want); err != nil {
		api.Send(w, http.StatusBadRequest, api.Problem{Error: "say which team"})
		return
	}
	a.done(w, a.people.Look(word, session, want.Team), "you aren't in this team")
}

func (a accounts) done(w http.ResponseWriter, err error, missing string) {
	switch {
	case errors.Is(err, fs.ErrNotExist):
		api.Send(w, http.StatusNotFound, api.Problem{Error: missing})
	case err != nil:
		api.Fail(w, err)
	default:
		w.WriteHeader(http.StatusNoContent)
	}
}

func (a accounts) keys(w http.ResponseWriter, _ *http.Request, _ string, session Session) {
	all, err := a.people.Keys(session.Team)
	if err != nil {
		api.Fail(w, err)
		return
	}
	api.Send(w, http.StatusOK, all)
}

// owns lets only an owner of the organization change the keys.
func owns(w http.ResponseWriter, session Session) bool {
	if session.team().Role != admin {
		api.Send(w, http.StatusForbidden, api.Problem{Error: "only an owner of " + session.team().Name + " can do this"})
		return false
	}
	return true
}

func (a accounts) newKey(w http.ResponseWriter, r *http.Request, _ string, session Session) {
	if !owns(w, session) {
		return
	}
	var want struct {
		Name string `json:"name"`
	}
	if err := api.Read(w, r, &want); err != nil || strings.TrimSpace(want.Name) == "" || len(want.Name) > 100 {
		api.Send(w, http.StatusBadRequest, api.Problem{Error: "a key has a name of at most 100 letters, such as the computer that will use it"})
		return
	}
	if !a.uses(w, session.team()) {
		return
	}
	if all, err := a.people.Keys(session.Team); err != nil || len(all) >= mostKeys {
		api.Send(w, http.StatusConflict, api.Problem{Error: "a team has at most 100 keys: take one away first"})
		return
	}
	word, key, err := a.people.NewKey(session.team(), strings.TrimSpace(want.Name), session.Login)
	if err != nil {
		api.Fail(w, err)
		return
	}
	w.Header().Set("Cache-Control", "private, no-store")
	api.Send(w, http.StatusCreated, struct {
		Key
		Word string `json:"key"`
	}{key, word})
}

func (a accounts) forget(w http.ResponseWriter, r *http.Request, _ string, session Session) {
	if owns(w, session) {
		a.done(w, a.people.Forget(session.Team, r.PathValue("id")), "there is no such key")
	}
}

// lead sends a request on. Nothing of it goes along but its path, its kind and its text: whose it is, only this service says.
func (a accounts) lead(to *url.URL, team string) *httputil.ReverseProxy {
	return &httputil.ReverseProxy{
		Rewrite: func(p *httputil.ProxyRequest) {
			p.SetURL(to)
			p.Out.URL.RawQuery = ""
			kind := p.In.Header.Get("Content-Type")
			p.Out.Header = http.Header{}
			p.Out.Header.Set("Content-Type", cmp.Or(kind, "application/json"))
			if team != "" {
				p.Out.Header.Set("Authorization", "Bearer "+a.token)
				p.Out.Header.Set(api.Team, team)
			}
		},
		ErrorHandler: func(w http.ResponseWriter, _ *http.Request, err error) {
			log.Print(err)
			api.Send(w, http.StatusBadGateway, api.Problem{Error: "the service behind this one isn't answering"})
		},
	}
}

// uses refuses a team that nobody has let in yet.
func (a accounts) uses(w http.ResponseWriter, team Team) bool {
	if a.invited.Uses(team.ID, team.Name) {
		return true
	}
	api.Send(w, http.StatusForbidden, api.Problem{Error: team.Name + " can't use this yet: see the Team page"})
	return false
}

func (a accounts) reads(to *url.URL) http.HandlerFunc {
	return a.person(func(w http.ResponseWriter, r *http.Request, _ string, session Session) {
		if a.uses(w, session.team()) {
			a.lead(to, session.Team).ServeHTTP(w, r)
		}
	})
}

// sends takes the key of a team that is still invited. Such a key can't read anything.
func (a accounts) sends(to *url.URL) http.HandlerFunc {
	return func(w http.ResponseWriter, r *http.Request) {
		word, _ := strings.CutPrefix(r.Header.Get("Authorization"), "Bearer ")
		team, ok := a.people.TeamOf(word)
		if ok {
			lane := a.lanes.Of(team.ID)
			lane.RLock()
			defer lane.RUnlock()
			// Again, because the key can have gone while this waited.
			team, ok = a.people.TeamOf(word)
		}
		if !ok || !a.invited.Has(team.Name) {
			api.Send(w, http.StatusUnauthorized, api.Problem{Error: "a key of your team is needed: make one on the Team page"})
			return
		}
		if a.uses(w, team) {
			a.lead(to, team.ID).ServeHTTP(w, r)
		}
	}
}

func newHandler(a accounts) (http.Handler, error) {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /healthz", func(w http.ResponseWriter, _ *http.Request) {
		api.Send(w, http.StatusOK, map[string]string{"status": "ok"})
	})
	mux.HandleFunc("GET /auth/github", a.begin)
	mux.HandleFunc("GET /auth/github/callback", a.finish)
	mux.HandleFunc("GET /auth/status", a.status)
	mux.HandleFunc("GET /auth/me", a.me)
	mux.HandleFunc("POST /auth/logout", a.logout)
	mux.HandleFunc("POST /auth/team", a.person(a.look))
	mux.HandleFunc("GET /auth/hub", a.person(a.proposals))
	mux.HandleFunc("POST /auth/hub", a.person(a.proposals))
	mux.HandleFunc("GET /auth/keys", a.person(a.keys))
	mux.HandleFunc("POST /auth/keys", a.person(a.newKey))
	mux.HandleFunc("DELETE /auth/keys/{id}", a.person(a.forget))
	mux.HandleFunc("GET /auth/everything", a.person(a.everything))
	mux.HandleFunc("DELETE /auth/everything", a.person(a.remove))
	// What the studies know is for everybody.
	mux.Handle("GET /v1/agents", a.lead(a.configurations, ""))
	mux.Handle("GET /v1/studies/{table}", a.lead(a.configurations, ""))
	for path, to := range map[string]*url.URL{"projects": a.configurations, "computers": a.configurations, "proofs": a.enforcements, "decisions": a.governance} {
		mux.HandleFunc("GET /v1/"+path, a.reads(to))
		mux.HandleFunc("GET /v1/"+path+"/{id}", a.reads(to))
		mux.HandleFunc("PUT /v1/"+path+"/{id}", a.sends(to))
	}
	mux.HandleFunc("PUT /v1/proofs/{id}/{computer}", a.sends(a.enforcements))
	mux.HandleFunc("GET /v1/evidence/{id}", a.reads(a.compliance))
	mux.HandleFunc("GET /v1/repositories", a.reads(a.repositories))
	// A page of another site can't use somebody's browser here.
	own := http.NewCrossOriginProtection()
	return own.Handler(mux), own.AddTrustedOrigin(a.web)
}

// settings reads all of them, and says which one is missing.
func settings(env func(string) string) (a accounts, address, folder string, err error) {
	address, folder, token, err := api.Settings(env, "127.0.0.1:8414", "accounts")
	if err != nil {
		return a, "", "", err
	}
	for _, name := range []string{"GITHUB_CLIENT_ID", "GITHUB_CLIENT_SECRET", "GAL_WEB", "GAL_TOKEN"} {
		if env(name) == "" {
			return a, "", "", errors.New(name + " is missing: see docs/team.md")
		}
	}
	for name, to := range map[string]struct {
		into  **url.URL
		usual string
	}{"GAL_CONFIGURATIONS_URL": {&a.configurations, "http://127.0.0.1:8411"}, "GAL_ENFORCEMENTS_URL": {&a.enforcements, "http://127.0.0.1:8412"}, "GAL_GOVERNANCE_URL": {&a.governance, "http://127.0.0.1:8413"}, "GAL_COMPLIANCE_URL": {&a.compliance, "http://127.0.0.1:8416"}, "GAL_REPOSITORIES_URL": {&a.repositories, "http://127.0.0.1:8415"}} {
		if *to.into, err = api.Origin(cmp.Or(env(name), to.usual)); err != nil {
			return a, "", "", errors.New(name + ": " + err.Error())
		}
	}
	web, err := api.Origin(env("GAL_WEB"))
	if err != nil {
		return a, "", "", errors.New("GAL_WEB: " + err.Error())
	}
	if host := web.Hostname(); web.Scheme != "https" && host != "localhost" && host != "127.0.0.1" {
		return a, "", "", errors.New("GAL_WEB starts with https, so that nobody on the way can take a sign-in")
	}
	site, err := api.Origin(cmp.Or(env("GITHUB_URL"), "https://github.com"))
	if err != nil {
		return a, "", "", errors.New("GITHUB_URL: " + err.Error())
	}
	a.web, a.token, a.lanes = web.String(), token, &api.Lanes{}
	if env("GAL_REPOSITORIES_URL") == "" {
		a.mayLack = filepath.Join(filepath.Dir(folder), "repositories")
	}
	a.github = GitHub{github.Site{Address: site.String(), Client: &http.Client{Timeout: 5 * time.Second}}, env("GITHUB_CLIENT_ID"), env("GITHUB_CLIENT_SECRET"), a.web + "/auth/github/callback"}
	a.invited = api.Guests(env)
	sessions, err := api.Open(api.Folder(folder).Path("sessions"))
	if err != nil {
		return a, "", "", err
	}
	keys, err := api.Open(api.Folder(folder).Path("keys"))
	a.people = People{sessions, keys, 8 * time.Hour, time.Now, &sync.Mutex{}}
	return a, address, folder, err
}

func main() {
	a, address, folder, err := settings(os.Getenv)
	if err != nil {
		log.Fatal(err)
	}
	handler, err := newHandler(a)
	if err != nil {
		log.Fatal(err)
	}
	if a.invited.Mode() == "closed" {
		log.Print("nobody can sign in yet: name people or organizations in GAL_SIGNIN_ALLOWLIST, or set GAL_SIGNIN_OPEN to true")
	}
	// Whoever signed in is promised that this isn't kept for longer, also when nobody comes after them.
	go func() {
		for ; ; time.Sleep(time.Minute) {
			a.people.sweep()
		}
	}()
	if err := api.Serve("accounts API", address, folder, handler); err != nil {
		log.Fatal(err)
	}
}
