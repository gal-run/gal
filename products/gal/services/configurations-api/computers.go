package main

import (
	"encoding/json"
	"errors"
	"fmt"
	"log"
	"net/http"
	"os"
	"slices"
	"strings"
	"time"

	"github.com/gal-run/gal/products/gal/services/internal/api"
)

// Set is what a computer says about the signed rules of its company: which ones are there, and what is wrong with them. Never the rules themselves.
type Set struct {
	Schema   int    `json:"schema"`
	Computer string `json:"computer"`
	// Name, Number and Until are the first line of the signed file. They are empty when it can't be read.
	Name   string `json:"name"`
	Number uint64 `json:"number"`
	Until  string `json:"until"`
	// Problem is why no action goes through by these rules now.
	Problem string `json:"problem,omitempty"`
	// Agents ask for these rules before each action. Without are those on the same computer that don't.
	Agents  []string `json:"agents"`
	Without []string `json:"without"`
}

type keptSet struct {
	SentAt time.Time `json:"sent_at"`
	Set    Set       `json:"set"`
}

// Computer is one line of the list, with an answer to: does the newest set count there?
type Computer struct {
	ID     string    `json:"id"`
	SentAt time.Time `json:"sent_at"`
	Set
	Answer string `json:"answer"`
	Why    string `json:"why,omitempty"`
}

func (s Set) check() error {
	if s.Schema != 1 {
		return errors.New("this service reads schema 1: bring gal and the service to the same version")
	}
	if _, err := time.Parse(time.DateOnly, s.Until); err != nil && s.Problem == "" {
		return errors.New("a set has a last day, such as 2027-03-01")
	}
	if s.Computer == "" || s.Problem == "" && (s.Name == "" || s.Number == 0) {
		return errors.New("a computer has a name, and a set has a name and a number")
	}
	if len(s.Agents)+len(s.Without) > 100 {
		return errors.New("a computer has at most 100 agents")
	}
	return api.Short(slices.Concat([]string{s.Computer, s.Name, s.Until, s.Problem}, s.Agents, s.Without)...)
}

// judge says whether the newest set that any computer has counts on this one. What nobody heard of for some days isn't known, whatever it said then.
func judge(k keptSet, newest uint64, days int, now time.Time) (answer, why string) {
	old := int(now.Sub(k.SentAt).Hours() / 24)
	switch s := k.Set; {
	case old >= days:
		return "not known", fmt.Sprintf("last heard of %d days ago", old)
	case s.Problem != "":
		return "no", "every action waits for a person: " + s.Problem
	case s.Until < now.UTC().Format(time.DateOnly):
		return "no", "every action waits for a person: the last day is over"
	case s.Number < newest:
		return "no", fmt.Sprintf("number %d is out", newest)
	case len(s.Agents) == 0:
		return "no", "no agent asks for them"
	case len(s.Without) > 0:
		return "partly", "not in " + strings.Join(s.Without, ", ")
	}
	return "yes", ""
}

// Computers keeps one small file for each computer.
type Computers struct {
	folder api.Folder
	days   int
	now    func() time.Time
}

// For is what one team keeps.
func (c Computers) For(team string) Computers { return Computers{c.folder.For(team), c.days, c.now} }

func (c Computers) list(w http.ResponseWriter, _ *http.Request) {
	files, err := c.folder.Entries()
	if err != nil {
		api.Fail(w, err)
		return
	}
	all, newest := map[string]keptSet{}, map[string]uint64{}
	for _, file := range files {
		id, ok := strings.CutSuffix(file.Name(), ".json")
		if !ok || !api.ValidID.MatchString(id) {
			continue
		}
		raw, err := os.ReadFile(c.folder.Path(file.Name()))
		var one keptSet
		if err = errors.Join(err, json.Unmarshal(raw, &one)); err != nil {
			// One bad file must not hide the others.
			log.Printf("%s: %v", file.Name(), err)
			continue
		}
		all[id] = one
		newest[one.Set.Name] = max(newest[one.Set.Name], one.Set.Number)
	}
	out := []Computer{}
	for id, one := range all {
		answer, why := judge(one, newest[one.Set.Name], c.days, c.now())
		out = append(out, Computer{ID: id, SentAt: one.SentAt, Set: one.Set, Answer: answer, Why: why})
	}
	// What needs somebody comes first.
	order := []string{"no", "partly", "not known", "yes"}
	slices.SortFunc(out, func(a, b Computer) int {
		if by := slices.Index(order, a.Answer) - slices.Index(order, b.Answer); by != 0 {
			return by
		}
		return strings.Compare(a.Set.Computer+a.ID, b.Set.Computer+b.ID)
	})
	api.Send(w, http.StatusOK, out)
}

func (c Computers) put(w http.ResponseWriter, r *http.Request) {
	id := r.PathValue("id")
	if !api.ValidID.MatchString(id) {
		api.Send(w, http.StatusBadRequest, api.Problem{Error: "a computer's id has letters, digits, - _ and ."})
		return
	}
	one := keptSet{SentAt: c.now().UTC().Truncate(time.Second)}
	if err := api.Read(w, r, &one.Set); err != nil {
		api.Send(w, http.StatusBadRequest, api.Problem{Error: "this isn't what gal send says about a computer: " + err.Error()})
		return
	}
	if err := one.Set.check(); err != nil {
		api.Send(w, http.StatusBadRequest, api.Problem{Error: err.Error()})
		return
	}
	raw, err := json.Marshal(one)
	if err = errors.Join(err, c.folder.Write(c.folder.Path(id+".json"), raw)); err != nil {
		api.Fail(w, err)
		return
	}
	w.WriteHeader(http.StatusNoContent)
}
