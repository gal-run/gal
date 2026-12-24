// Command repositories-api finds the repositories that a team lets a GitHub App see, and reads their files for agents again whenever somebody pushes. What gal
// says about them goes to the other services, as if gal send had sent it from each repository. It never fetches any other file.
package main

import (
	"cmp"
	"context"
	"crypto/sha256"
	"encoding/json"
	"errors"
	"fmt"
	"io/fs"
	"log"
	"net/http"
	"os"
	"slices"
	"strings"
	"sync/atomic"
	"time"

	"github.com/gal-run/gal/products/gal/services/internal/api"
	"github.com/gal-run/gal/products/gal/services/internal/github"
)

// Store keeps one file for each team.
type Store struct{ folder api.Folder }

// For is what one team keeps.
func (s Store) For(team string) Store { return Store{s.folder.For(team)} }

func (s Store) path() string { return s.folder.Path("repositories.json") }

// read gives an empty state for a team that isn't known yet.
func (s Store) read() (state State, err error) {
	raw, err := os.ReadFile(s.path())
	if errors.Is(err, fs.ErrNotExist) {
		return state, nil
	}
	if err == nil {
		err = json.Unmarshal(raw, &state)
	}
	return state, err
}

func (s Store) write(state State) error {
	raw, err := json.Marshal(state)
	if err != nil {
		return err
	}
	return s.folder.Write(s.path(), raw)
}

func (s Store) remove() error { return os.Remove(s.path()) }

// teams are those that something is known of.
func (s Store) teams() (all []string, err error) {
	entries, err := s.folder.Entries()
	for _, entry := range entries {
		team, ok := strings.CutPrefix(entry.Name(), "@")
		if !ok || !api.ValidTeam.MatchString(team) {
			continue
		}
		if _, bad := os.Stat(s.For(team).path()); bad == nil {
			all = append(all, team)
		}
	}
	return all, err
}

// Problem is a repository that can't be read, and why.
type Problem struct {
	Name string `json:"name"`
	Why  string `json:"why"`
}

// Answer is what a team sees.
type Answer struct {
	// Connect is where somebody lets the app see repositories, or changes which.
	Connect   string    `json:"connect"`
	Connected bool      `json:"connected"`
	Account   string    `json:"account"`
	Found     int       `json:"found"`
	WithFiles int       `json:"with_files"`
	Waiting   int       `json:"waiting"`
	ReadAt    time.Time `json:"read_at"`
	Problems  []Problem `json:"problems"`
}

func newHandler(l Looker, connect *atomic.Value) http.Handler {
	token, store := l.token, l.store
	mux := http.NewServeMux()
	mux.HandleFunc("GET /healthz", func(w http.ResponseWriter, _ *http.Request) {
		api.Send(w, http.StatusOK, map[string]string{"status": "ok"})
	})
	mux.Handle("GET /v1/repositories", api.Allowed(token, store, func(s Store, w http.ResponseWriter, _ *http.Request) {
		state, err := s.read()
		if err != nil {
			api.Fail(w, err)
			return
		}
		out := Answer{Connected: state.App != "", Account: state.Account, Found: len(state.All), Waiting: state.Waiting, ReadAt: state.At, Problems: []Problem{}}
		out.Connect, _ = connect.Load().(string)
		for _, known := range state.All {
			if known.Project != "" {
				out.WithFiles++
			}
			if known.Problem != "" {
				out.Problems = append(out.Problems, Problem{known.Name, known.Problem})
			}
		}
		slices.SortFunc(out.Problems, func(a, b Problem) int { return strings.Compare(a.Name, b.Name) })
		api.Send(w, http.StatusOK, out)
	}))
	api.Everything(mux, token, api.Shelves{"repositories": store.folder}, func(r *http.Request, clear func() error) error {
		if err := l.goes(r.Context(), r.Header.Get(api.Team)); err != nil {
			return err
		}
		return clear()
	})
	return mux
}

// settings reads all of them, and says which one is missing.
func settings(env func(string) string) (l Looker, address, folder string, err error) {
	address, folder, token, err := api.Settings(env, "127.0.0.1:8415", "repositories")
	if err != nil {
		return l, "", "", err
	}
	for _, name := range []string{"GITHUB_CLIENT_ID", "GITHUB_PRIVATE_KEY_FILE", "GAL_TOKEN"} {
		if env(name) == "" {
			return l, "", "", errors.New(name + " is missing: see docs/team.md")
		}
	}
	raw, err := os.ReadFile(env("GITHUB_PRIVATE_KEY_FILE"))
	if err != nil {
		return l, "", "", err
	}
	key, err := readKey(raw)
	if err != nil {
		return l, "", "", err
	}
	site, err := api.Origin(cmp.Or(env("GITHUB_URL"), "https://github.com"))
	if err != nil {
		return l, "", "", errors.New("GITHUB_URL: " + err.Error())
	}
	if l.configurations, err = api.Origin(cmp.Or(env("GAL_CONFIGURATIONS_URL"), "http://127.0.0.1:8411")); err != nil {
		return l, "", "", errors.New("GAL_CONFIGURATIONS_URL: " + err.Error())
	}
	if l.governance, err = api.Origin(cmp.Or(env("GAL_GOVERNANCE_URL"), "http://127.0.0.1:8413")); err != nil {
		return l, "", "", errors.New("GAL_GOVERNANCE_URL: " + err.Error())
	}
	l.app = App{github.Site{Address: site.String(), Client: &http.Client{Timeout: 30 * time.Second}}, env("GITHUB_CLIENT_ID"), key, time.Now}
	l.program, l.token, l.client, l.turn, l.long = cmp.Or(env("GAL_BIN"), "gal"), token, &http.Client{Timeout: 10 * time.Second}, 3*time.Minute, 2*time.Minute
	// Its own sum is its version: nobody has to remember to count one up.
	self, err := os.Executable()
	if err != nil {
		return l, "", "", err
	}
	program, err := os.ReadFile(self)
	if err != nil {
		return l, "", "", err
	}
	l.by = fmt.Sprintf("%.6x", sha256.Sum256(program))
	// What a stop left there is of no use.
	l.work = folder + "-work"
	if err := errors.Join(os.RemoveAll(l.work), os.MkdirAll(l.work+"/home", 0o700)); err != nil {
		return l, "", "", err
	}
	kept, err := api.Open(folder)
	l.store, l.now = Store{kept}, &atomic.Pointer[reads]{}
	return l, address, folder, err
}

func main() {
	l, address, folder, err := settings(os.Getenv)
	if err != nil {
		log.Fatal(err)
	}
	invited := api.Guests(os.Getenv)
	if invited.Mode() == "closed" {
		log.Print("no team can connect yet: name people or organizations in GAL_SIGNIN_ALLOWLIST, or set GAL_SIGNIN_OPEN to true")
	}
	var connect atomic.Value
	go func() {
		for next := map[string]time.Time{}; ; time.Sleep(time.Minute) {
			if connect.Load() == nil {
				if page, err := l.app.connect(context.Background()); err != nil {
					log.Print(err)
				} else {
					connect.Store(page)
				}
			}
			if err := l.round(context.Background(), invited, next); err != nil {
				log.Print(err)
			}
		}
	}()
	if err := api.Serve("repositories API", address, folder, newHandler(l, &connect)); err != nil {
		log.Fatal(err)
	}
}
