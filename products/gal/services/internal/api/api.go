// Package api is what the services of GAL share: who may ask, how they are answered, and the folder that things are kept in. No service has a database,
// and those that keep what is sent make no requests of their own.
package api

import (
	"cmp"
	"context"
	"crypto/sha256"
	"crypto/subtle"
	"encoding/json"
	"errors"
	"fmt"
	"io/fs"
	"log"
	"net"
	"net/http"
	"os"
	"os/signal"
	"path/filepath"
	"regexp"
	"slices"
	"strconv"
	"strings"
	"syscall"
	"time"
)

const (
	// Largest is the most that one report may be.
	Largest = 1 << 20
	// Longest is the most that a name or an answer in it may be.
	Longest = 500
	// A name can't start with a dot, so nothing that is kept is ever taken for a file that is half written.
	unfinished = ".new-*"
)

// ValidID is what a project or a computer may be called in an address and as a file.
var ValidID = regexp.MustCompile(`^[A-Za-z0-9_-][A-Za-z0-9._-]{0,99}$`)

// Team is the header in which the accounts API says whose request this is. Only who has the token can set it.
const Team = "X-Gal-Team"

// From is the header in which the repositories API says that it has read a report at GitHub. Only its own reports can be taken away again, so a report that a
// computer has sent stays. The accounts API lets nobody else set it.
const From = "X-Gal-From"

// AtGitHub is what stands in From. Without it a computer has sent the report.
const AtGitHub = "github"

// Source reads From.
func Source(r *http.Request) string {
	if r.Header.Get(From) == AtGitHub {
		return AtGitHub
	}
	return ""
}

// ValidTeam is an organization or a person of GitHub, by number: names can change, and somebody else can take an old one.
var ValidTeam = regexp.MustCompile(`^[ou][0-9]{1,20}$`)

// AgentName is an agent, by the id of the studies and by its name.
type AgentName struct {
	ID   string `json:"id"`
	Name string `json:"name"`
}

// Cell is yes, partly, no or not known, and why.
type Cell struct {
	Answer string `json:"answer"`
	Why    string `json:"why,omitempty"`
}

// Row is one thing that somebody wrote, and the answer for each agent.
type Row struct {
	Name   string          `json:"name"`
	Files  int             `json:"files"`
	Agents map[string]Cell `json:"agents"`
}

// CheckRows refuses a table that lacks an answer, or has one that isn't an answer. It returns every text in it.
func CheckRows(agents []AgentName, rows []Row) ([]string, error) {
	if len(agents) == 0 || len(agents) > 50 || len(rows) > 1000 {
		return nil, errors.New("a report has 1 to 50 agents and at most 1000 lines")
	}
	var texts []string
	for _, agent := range agents {
		texts = append(texts, agent.ID, agent.Name)
	}
	for _, row := range rows {
		texts = append(texts, row.Name)
		for _, agent := range agents {
			if _, ok := row.Agents[agent.ID]; !ok {
				return nil, errors.New(row.Name + " has no answer for " + agent.ID)
			}
		}
		for id, cell := range row.Agents {
			if !slices.Contains([]string{"yes", "partly", "no", "not known"}, cell.Answer) {
				return nil, errors.New("an answer is yes, partly, no or not known")
			}
			texts = append(texts, id, cell.Why)
		}
	}
	return texts, nil
}

// Short refuses a text that is too long to be a name or an answer: only those come in, never the text of a file.
func Short(texts ...string) error {
	if slices.ContainsFunc(texts, func(t string) bool { return len(t) > Longest }) {
		return errors.New("a line is too long for a name or an answer")
	}
	return nil
}

// Problem is what a refusal says.
type Problem struct {
	Error string `json:"error"`
}

// Send answers with a value.
func Send(w http.ResponseWriter, code int, value any) {
	body, err := json.Marshal(value)
	if err != nil {
		Fail(w, err)
		return
	}
	w.Header().Set("Content-Type", "application/json")
	w.Header().Set("X-Content-Type-Options", "nosniff")
	w.WriteHeader(code)
	w.Write(body)
}

// Fail tells the log what happened, and the caller only that it did. Whoever keeps too much hears that.
func Fail(w http.ResponseWriter, err error) {
	var full Full
	if errors.As(err, &full) {
		Send(w, http.StatusRequestEntityTooLarge, Problem{full.Error()})
		return
	}
	log.Print(err)
	http.Error(w, "the service can't do this now", http.StatusInternalServerError)
}

// Read takes a report out of a request. A field that isn't known is refused, so nothing else can come in.
func Read(w http.ResponseWriter, r *http.Request, into any) error {
	reader := json.NewDecoder(http.MaxBytesReader(w, r.Body, Largest))
	reader.DisallowUnknownFields()
	return reader.Decode(into)
}

// Kept is what a service keeps. For gives the part of one team, and all of it without a team.
type Kept[K any] interface{ For(team string) K }

// Allowed asks for the token when there is one. Without one the service is only for this computer, and a page that gives this computer another name is
// refused too. A page of another site can't write through somebody's browser. next gets only what belongs to the team of the request, so it can't show
// anything of another one.
func Allowed[K Kept[K]](token string, all K, next func(K, http.ResponseWriter, *http.Request)) http.Handler {
	want := sha256.Sum256([]byte("Bearer " + token))
	return http.NewCrossOriginProtection().Handler(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		got := sha256.Sum256([]byte(r.Header.Get("Authorization")))
		if token != "" && subtle.ConstantTimeCompare(got[:], want[:]) != 1 {
			Send(w, http.StatusUnauthorized, Problem{"a token is needed"})
			return
		}
		if token == "" && !isThisComputer(r.Host) {
			Send(w, http.StatusForbidden, Problem{"without a token this service answers only as localhost"})
			return
		}
		team := r.Header.Get(Team)
		if _, named := r.Header[Team]; named && !ValidTeam.MatchString(team) {
			Send(w, http.StatusBadRequest, Problem{"this isn't a team"})
			return
		}
		leave := enter(r.Context(), team)
		if leave == nil {
			w.Header().Set("Retry-After", "1")
			Send(w, http.StatusTooManyRequests, Problem{fmt.Sprintf("your team asks for more than %d things at once: try again", together)})
			return
		}
		defer leave()
		next(all.For(team), w, r)
	}))
}

func isThisComputer(host string) bool {
	name, _, err := net.SplitHostPort(host)
	if err != nil {
		name = strings.Trim(host, "[]")
	}
	return name == "localhost" || name == "127.0.0.1" || name == "::1"
}

// Settings reads where the service answers, the folder for what it keeps, and the token. part is the service's own folder inside GAL_DATA.
func Settings(env func(string) string, usual, part string) (address, folder, token string, err error) {
	address, token = cmp.Or(env("GAL_ADDR"), usual), env("GAL_TOKEN")
	host, _, err := net.SplitHostPort(address)
	if err != nil {
		return "", "", "", fmt.Errorf("GAL_ADDR: %w", err)
	}
	ip := net.ParseIP(host)
	if local := host == "localhost" || ip != nil && ip.IsLoopback(); !local && token == "" {
		return "", "", "", errors.New("others can reach " + address + ": set GAL_TOKEN, which gal send and the web app then need too")
	}
	folder = filepath.Join(cmp.Or(env("GAL_DATA"), filepath.Join(env("HOME"), ".local", "share", "gal")), part)
	return address, folder, token, nil
}

// Days is for how many days something that a computer said counts. After that nobody knows.
func Days(env func(string) string) (int, error) {
	set := env("GAL_DAYS")
	if set == "" {
		return 7, nil
	}
	days, err := strconv.Atoi(set)
	if err != nil || days < 1 {
		return 0, errors.New("GAL_DAYS is a number of days, 1 or more")
	}
	return days, nil
}

// Serve answers until somebody stops it, and lets what has begun end.
func Serve(name, address, folder string, handler http.Handler) error {
	server := &http.Server{
		Addr:              address,
		Handler:           handler,
		ReadTimeout:       10 * time.Second,
		ReadHeaderTimeout: 5 * time.Second,
		WriteTimeout:      10 * time.Second,
		IdleTimeout:       time.Minute,
	}
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()
	done := make(chan struct{})
	go func() {
		defer close(done)
		<-ctx.Done()
		limit, cancel := context.WithTimeout(context.Background(), 10*time.Second)
		defer cancel()
		if err := server.Shutdown(limit); err != nil {
			log.Print(err)
		}
	}()
	log.Printf("%s on http://%s, kept in %s", name, address, folder)
	if err := server.ListenAndServe(); !errors.Is(err, http.ErrServerClosed) {
		return err
	}
	<-done
	return nil
}

// Folder is where one service keeps its files.
type Folder string

// Open makes the folder, and takes away what a stop in the middle of a write left there.
func Open(folder string) (Folder, error) {
	if err := os.MkdirAll(folder, 0o700); err != nil {
		return "", err
	}
	var half []string
	err := filepath.WalkDir(folder, func(path string, entry os.DirEntry, err error) error {
		if match, _ := filepath.Match(unfinished, entry.Name()); err == nil && match {
			half = append(half, path)
		}
		return err
	})
	for _, file := range half {
		err = errors.Join(err, os.Remove(file))
	}
	return Folder(folder), err
}

// For is the folder of one team, or the whole folder without one. No project can have such a name, see ValidID.
func (f Folder) For(team string) Folder {
	if team == "" {
		return f
	}
	return Folder(f.Path("@" + team))
}

// Entries are what lies in the folder: nothing, if nobody has sent anything yet.
func (f Folder) Entries() ([]os.DirEntry, error) {
	all, err := os.ReadDir(string(f))
	if errors.Is(err, fs.ErrNotExist) {
		return nil, nil
	}
	return all, err
}

// Path is where a file lies. The parts have passed ValidID.
func (f Folder) Path(parts ...string) string {
	return filepath.Join(append([]string{string(f)}, parts...)...)
}

// Write writes the whole file and then puts it in place, so that a reader never sees half of it. What a team sends goes through Keep.
func (f Folder) Write(path string, raw []byte) error {
	if err := os.MkdirAll(filepath.Dir(path), 0o700); err != nil {
		return err
	}
	file, err := os.CreateTemp(filepath.Dir(path), unfinished)
	if err != nil {
		return err
	}
	defer os.Remove(file.Name())
	_, err = file.Write(raw)
	// Sync: after a power cut the new name must not stand for an empty file.
	if err = errors.Join(err, file.Sync(), file.Close()); err != nil {
		return err
	}
	return os.Rename(file.Name(), path)
}
