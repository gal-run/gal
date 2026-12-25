package main

import (
	"bufio"
	"bytes"
	"encoding/json"
	"errors"
	"io/fs"
	"log"
	"net/http"
	"os"
	"slices"
	"strings"
	"time"

	"github.com/gal-run/gal/products/gal/services/internal/api"
)

// Report is what `gal scan --json` prints: names and answers, never the text of a file. A field that isn't here is refused, so nothing else can come in.
type Report struct {
	Schema            int         `json:"schema"`
	Project           string      `json:"project"`
	Agents            []AgentName `json:"agents"`
	AgentsFound       bool        `json:"agents_found"`
	Arrives           []Row       `json:"arrives"`
	Fixes             []Fix       `json:"fixes"`
	DocumentationRead string      `json:"documentation_read"`
}

// AgentName is an agent, by the id of the studies and by its name.
type AgentName = api.AgentName

// Row is one thing that somebody wrote, and the answer for each agent.
type Row = api.Row

// Cell is yes, partly, no or not known, and why.
type Cell = api.Cell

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
	// From is github when the repositories API has read it there, and empty when a computer has sent it.
	From   string `json:"from"`
	Report Report `json:"report"`
}

// Summary is one line of the list.
type Summary struct {
	ID     string    `json:"id"`
	Name   string    `json:"name"`
	SentAt time.Time `json:"sent_at"`
	Agents []string  `json:"agents"`
	ToFix  int       `json:"to_fix"`
}

// check refuses a report that the web app couldn't show, or that holds more than names and answers.
func (r Report) check() error {
	if r.Schema != 2 {
		return errors.New("this service reads schema 2: bring gal and the service to the same version")
	}
	if len(r.Fixes) > 1000 {
		return errors.New("a report has at most 1000 things to fix")
	}
	texts, err := api.CheckRows(r.Agents, r.Arrives)
	if err != nil {
		return err
	}
	texts = append(texts, r.Project, r.DocumentationRead)
	for _, fix := range r.Fixes {
		texts = append(texts, fix.What, fix.Do)
	}
	return api.Short(texts...)
}

// Store keeps one file for each project. Its first line is the project's line in the list, and the second the whole project, so the list reads only a few
// hundred bytes of each file. Question 016 measured why: with whole files, 16 people who opened the list of 1,000 projects at once waited 373 ms.
type Store struct {
	folder api.Folder
	// lanes let one change of a team wait for another, so that a report which has just come isn't taken for the one before.
	lanes *api.Lanes
}

// open makes the folder, and takes away what a stop in the middle of a write left there.
func open(folder string) (Store, error) {
	kept, err := api.Open(folder)
	return Store{kept, &api.Lanes{}}, err
}

// For is what one team keeps.
func (s Store) For(team string) Store { return Store{s.folder.For(team), s.lanes} }

func (s Store) path(id string) string { return s.folder.Path(id + ".json") }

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
	files, err := s.folder.Entries()
	if err != nil {
		api.Fail(w, err)
		return
	}
	all := []Summary{}
	for _, file := range files {
		id, ok := strings.CutSuffix(file.Name(), ".json")
		if !ok || !api.ValidID.MatchString(id) {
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
	api.Send(w, http.StatusOK, all)
}

func (s Store) get(w http.ResponseWriter, r *http.Request) {
	id := r.PathValue("id")
	if !api.ValidID.MatchString(id) {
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
		api.Fail(w, err)
		return
	}
	api.Send(w, http.StatusOK, p)
}

func (s Store) put(w http.ResponseWriter, r *http.Request) {
	id := r.PathValue("id")
	if !api.ValidID.MatchString(id) {
		api.Send(w, http.StatusBadRequest, api.Problem{Error: "a project's name has letters, digits, - _ and ."})
		return
	}
	p := Project{ID: id, SentAt: time.Now().UTC().Truncate(time.Second), From: api.Source(r)}
	if err := api.Read(w, r, &p.Report); err != nil {
		api.Send(w, http.StatusBadRequest, api.Problem{Error: "this isn't a report of gal scan: " + err.Error()})
		return
	}
	if err := p.Report.check(); err != nil {
		api.Send(w, http.StatusBadRequest, api.Problem{Error: err.Error()})
		return
	}
	lane := s.lanes.Of(string(s.folder))
	lane.Lock()
	defer lane.Unlock()
	if err := s.keep(p); err != nil {
		api.Fail(w, err)
		return
	}
	w.WriteHeader(http.StatusNoContent)
}

// remove takes a report away that was read at GitHub. One that a computer has sent since then stays.
func (s Store) remove(w http.ResponseWriter, r *http.Request) {
	id := r.PathValue("id")
	if api.Source(r) == "" {
		http.Error(w, "only what was read at GitHub can be taken away, by the service that read it", http.StatusMethodNotAllowed)
		return
	}
	if !api.ValidID.MatchString(id) {
		http.NotFound(w, r)
		return
	}
	lane := s.lanes.Of(string(s.folder))
	lane.Lock()
	defer lane.Unlock()
	var p Project
	err := s.line(id, true, &p)
	if err == nil && p.From == api.Source(r) {
		err = os.Remove(s.path(id))
	}
	if err != nil && !errors.Is(err, fs.ErrNotExist) {
		api.Fail(w, err)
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
	return s.folder.Keep(s.path(p.ID), raw.Bytes())
}
