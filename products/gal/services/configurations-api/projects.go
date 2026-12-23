package main

import (
	"bufio"
	"bytes"
	"crypto/sha256"
	"crypto/subtle"
	"encoding/json"
	"errors"
	"io/fs"
	"log"
	"net/http"
	"os"
	"path/filepath"
	"regexp"
	"slices"
	"strings"
	"time"
)

// Report is what `gal scan --json` prints: names and answers, never the text of a file. A field that isn't here is refused, so nothing else can come in.
type Report struct {
	Schema            int         `json:"schema"`
	Project           string      `json:"project"`
	Agents            []AgentName `json:"agents"`
	AgentsFound       bool        `json:"agents_found"`
	Arrives           []Row       `json:"arrives"`
	Holds             []Row       `json:"holds"`
	Fixes             []Fix       `json:"fixes"`
	DocumentationRead string      `json:"documentation_read"`
}

// AgentName is an agent, by the id of the studies and by its name.
type AgentName struct {
	ID   string `json:"id"`
	Name string `json:"name"`
}

// Row is one thing that somebody wrote, and the answer for each agent.
type Row struct {
	Name   string          `json:"name"`
	Files  int             `json:"files"`
	Agents map[string]Cell `json:"agents"`
}

// Cell is yes, partly, no or not known, and why.
type Cell struct {
	Answer string `json:"answer"`
	Why    string `json:"why,omitempty"`
}

// Fix is something to do: a command to type, or a sentence.
type Fix struct {
	What      string `json:"what"`
	Do        string `json:"do"`
	IsCommand bool   `json:"is_command"`
}

// Project is a report with when it came.
type Project struct {
	ID     string    `json:"id"`
	SentAt time.Time `json:"sent_at"`
	Report Report    `json:"report"`
}

// Summary is one line of the list.
type Summary struct {
	ID     string    `json:"id"`
	Name   string    `json:"name"`
	SentAt time.Time `json:"sent_at"`
	Agents []string  `json:"agents"`
	ToFix  int       `json:"to_fix"`
}

const (
	largest = 1 << 20
	longest = 500
	// A project's name can't start with a dot, so no project's file is ever taken for one of these.
	unfinished = ".new-*"
)

var validID = regexp.MustCompile(`^[A-Za-z0-9_-][A-Za-z0-9._-]{0,99}$`)

// check refuses a report that the web app couldn't show, or that holds more than names and answers.
func (r Report) check() error {
	if r.Schema != 2 {
		return errors.New("this service reads schema 2: bring gal and the service to the same version")
	}
	if len(r.Agents) == 0 || len(r.Agents) > 50 || len(r.Arrives)+len(r.Holds) > 1000 || len(r.Fixes) > 1000 {
		return errors.New("a report has 1 to 50 agents and at most 1000 lines")
	}
	texts := []string{r.Project, r.DocumentationRead}
	for _, agent := range r.Agents {
		texts = append(texts, agent.ID, agent.Name)
	}
	for _, row := range slices.Concat(r.Arrives, r.Holds) {
		texts = append(texts, row.Name)
		for _, agent := range r.Agents {
			if _, ok := row.Agents[agent.ID]; !ok {
				return errors.New(row.Name + " has no answer for " + agent.ID)
			}
		}
		for id, cell := range row.Agents {
			if !slices.Contains([]string{"yes", "partly", "no", "not known"}, cell.Answer) {
				return errors.New("an answer is yes, partly, no or not known")
			}
			texts = append(texts, id, cell.Why)
		}
	}
	for _, fix := range r.Fixes {
		texts = append(texts, fix.What, fix.Do)
	}
	for _, text := range texts {
		if len(text) > longest {
			return errors.New("a line is too long for a name or an answer")
		}
	}
	return nil
}

// Store keeps one file for each project. Its first line is the project's line in the list, and the second the whole project, so the list reads only a few
// hundred bytes of each file. Question 016 measured why: with whole files, 16 people who opened the list of 1,000 projects at once waited 373 ms.
type Store struct{ folder string }

// open makes the folder, and takes away what a stop in the middle of a write left there.
func open(folder string) (Store, error) {
	if err := os.MkdirAll(folder, 0o700); err != nil {
		return Store{}, err
	}
	half, err := filepath.Glob(filepath.Join(folder, unfinished))
	for _, file := range half {
		err = errors.Join(err, os.Remove(file))
	}
	return Store{folder}, err
}

func (s Store) path(id string) string { return filepath.Join(s.folder, id+".json") }

// line reads one line of a project's file, the first or the second, into v.
func (s Store) line(id string, second bool, v any) error {
	file, err := os.Open(s.path(id))
	if err != nil {
		return err
	}
	defer file.Close()
	reader := bufio.NewReaderSize(file, 1024)
	raw, err := reader.ReadBytes('\n')
	if second && err == nil {
		raw, err = reader.ReadBytes('\n')
	}
	if err != nil {
		return err
	}
	return json.Unmarshal(raw, v)
}

func (s Store) list(w http.ResponseWriter, _ *http.Request) {
	files, err := os.ReadDir(s.folder)
	if err != nil {
		fail(w, err)
		return
	}
	all := []Summary{}
	for _, file := range files {
		id, ok := strings.CutSuffix(file.Name(), ".json")
		if !ok || !validID.MatchString(id) {
			continue
		}
		var line Summary
		if err := s.line(id, false, &line); err != nil {
			// One bad file must not hide the others.
			log.Printf("%s: %v", file.Name(), err)
			continue
		}
		all = append(all, line)
	}
	// What needs somebody comes first.
	slices.SortStableFunc(all, func(a, b Summary) int { return b.ToFix - a.ToFix })
	send(w, http.StatusOK, all)
}

func (s Store) get(w http.ResponseWriter, r *http.Request) {
	id := r.PathValue("id")
	if !validID.MatchString(id) {
		http.NotFound(w, r)
		return
	}
	var p Project
	err := s.line(id, true, &p)
	if errors.Is(err, fs.ErrNotExist) {
		http.NotFound(w, r)
		return
	}
	if err != nil {
		fail(w, err)
		return
	}
	send(w, http.StatusOK, p)
}

func (s Store) put(w http.ResponseWriter, r *http.Request) {
	id := r.PathValue("id")
	if !validID.MatchString(id) {
		send(w, http.StatusBadRequest, problem{"a project's name has letters, digits, - _ and ."})
		return
	}
	reader := json.NewDecoder(http.MaxBytesReader(w, r.Body, largest))
	reader.DisallowUnknownFields()
	p := Project{ID: id, SentAt: time.Now().UTC().Truncate(time.Second)}
	if err := reader.Decode(&p.Report); err != nil {
		send(w, http.StatusBadRequest, problem{"this isn't a report of gal scan: " + err.Error()})
		return
	}
	if err := p.Report.check(); err != nil {
		send(w, http.StatusBadRequest, problem{err.Error()})
		return
	}
	if err := s.keep(p); err != nil {
		fail(w, err)
		return
	}
	w.WriteHeader(http.StatusNoContent)
}

// keep writes the whole file and then puts it in place, so that a reader never sees half of it.
func (s Store) keep(p Project) error {
	line := Summary{ID: p.ID, Name: p.Report.Project, SentAt: p.SentAt, Agents: []string{}, ToFix: len(p.Report.Fixes)}
	for _, agent := range p.Report.Agents {
		line.Agents = append(line.Agents, agent.Name)
	}
	var raw bytes.Buffer
	lines := json.NewEncoder(&raw) // ends each with a new line
	if err := errors.Join(lines.Encode(line), lines.Encode(p)); err != nil {
		return err
	}
	file, err := os.CreateTemp(s.folder, unfinished)
	if err != nil {
		return err
	}
	defer os.Remove(file.Name())
	_, err = file.Write(raw.Bytes())
	// Sync: after a power cut the new name must not stand for an empty file.
	if err = errors.Join(err, file.Sync(), file.Close()); err != nil {
		return err
	}
	return os.Rename(file.Name(), s.path(p.ID))
}

type problem struct {
	Error string `json:"error"`
}

func send(w http.ResponseWriter, code int, value any) {
	body, err := json.Marshal(value)
	if err != nil {
		fail(w, err)
		return
	}
	w.Header().Set("Content-Type", "application/json")
	w.Header().Set("X-Content-Type-Options", "nosniff")
	w.WriteHeader(code)
	w.Write(body)
}

func answer(w http.ResponseWriter, body []byte) { send(w, http.StatusOK, json.RawMessage(body)) }

// fail tells the log what happened, and the caller only that it did.
func fail(w http.ResponseWriter, err error) {
	log.Print(err)
	http.Error(w, "the service can't do this now", http.StatusInternalServerError)
}

// allowed asks for the token when there is one. Without one the service is only for this computer, and a page that gives this computer another name is
// refused too.
func allowed(token string, next http.HandlerFunc) http.Handler {
	want := sha256.Sum256([]byte("Bearer " + token))
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		got := sha256.Sum256([]byte(r.Header.Get("Authorization")))
		if token != "" && subtle.ConstantTimeCompare(got[:], want[:]) != 1 {
			send(w, http.StatusUnauthorized, problem{"a token is needed"})
			return
		}
		if token == "" && !isThisComputer(r.Host) {
			send(w, http.StatusForbidden, problem{"without a token this service answers only as localhost"})
			return
		}
		next(w, r)
	})
}

func isThisComputer(host string) bool {
	name := strings.Trim(strings.TrimSuffix(host, ":"+portOf(host)), "[]")
	return name == "localhost" || name == "127.0.0.1" || name == "::1"
}

func portOf(host string) string {
	if at := strings.LastIndex(host, ":"); at >= 0 && !strings.HasSuffix(host, "]") {
		return host[at+1:]
	}
	return ""
}
