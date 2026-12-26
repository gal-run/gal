// Command enforcements-api is the register of what holds. `gal send` brings what the last `gal try` saw on one computer, and the register says for each rule,
// computer and agent whether it was seen to hold.
//
// A rule counts as holding only if a try saw it hold, not longer ago than the register allows, and with the rules as they are now (Theorems 3 and
// 4 of the paper on governance). That a file is in its place says nothing about it (Theorem 5), so only tries come in. A report that is missing counts as not known.
//
// A guard that is switched off can't say so (Theorem 2). So a report also has when each agent last asked gal, and when it worked without asking, which gal reads
// from the agent's own list. What an agent that doesn't ask was seen to follow isn't known any more.
package main

import (
	"cmp"
	"encoding/json"
	"errors"
	"fmt"
	"io/fs"
	"log"
	"net/http"
	"os"
	"slices"
	"strings"
	"time"

	"github.com/gal-run/gal/products/gal/services/internal/api"
)

// Proof is what one computer says about the last try in one project: names and answers, never the text of a file.
type Proof struct {
	Schema  int    `json:"schema"`
	Project string `json:"project"`
	// Computer is what the computer calls itself. Its address in a request is an id of its own.
	Computer string `json:"computer"`
	// Rules is a short sum of the rules as they are on that computer now, and Tried of those that were tried.
	Rules  string    `json:"rules"`
	Tried  string    `json:"tried"`
	Agents []Tried   `json:"agents"`
	Rows   []api.Row `json:"rows"`
	Watch  []Watched `json:"watch,omitempty"`
}

// Watched is when an agent last asked gal, was refused something, and worked without asking, in seconds since 1970.
type Watched struct {
	ID    string `json:"id"`
	Name  string `json:"name"`
	Asked *int64 `json:"asked"`
	// Refusals is how often gal refused something in the last days, and Refused when it last did.
	Refused  *int64 `json:"refused"`
	Refusals int    `json:"refusals"`
	Alone    *int64 `json:"alone"`
	// Which are the last refusals, each with the rules that refused.
	Which []Refusal `json:"which,omitempty"`
}

// Refusal is one time that gal refused something, in seconds since 1970, and by which rules. Never what was refused.
type Refusal struct {
	At    int64    `json:"at"`
	Rules []string `json:"rules"`
}

// Tried is an agent, and when it was tried, in seconds since 1970.
type Tried struct {
	ID   string `json:"id"`
	Name string `json:"name"`
	At   int64  `json:"at"`
}

type kept struct {
	SentAt time.Time `json:"sent_at"`
	Proof  Proof     `json:"proof"`
}

func (p Proof) check(now time.Time) error {
	if p.Schema != 1 {
		return errors.New("this service reads schema 1: bring gal and the service to the same version")
	}
	agents := []api.AgentName{}
	for _, a := range p.Agents {
		if a.At <= 0 || a.At > now.Add(time.Hour).Unix() {
			return errors.New("a try has a time, and it isn't in the future")
		}
		agents = append(agents, api.AgentName{ID: a.ID, Name: a.Name})
	}
	var texts []string
	// Before the first try there is nothing about the rules yet, but the agents may have asked.
	if len(p.Watch) == 0 || len(agents) > 0 || len(p.Rows) > 0 {
		var err error
		if texts, err = api.CheckRows(agents, p.Rows); err != nil {
			return err
		}
	}
	if len(p.Watch) > 50 {
		return errors.New("a report has at most 50 agents")
	}
	for _, w := range p.Watch {
		for _, at := range []*int64{w.Asked, w.Refused, w.Alone} {
			if at != nil && (*at <= 0 || *at > now.Add(time.Hour).Unix()) {
				return errors.New("a time isn't in the future")
			}
		}
		if w.Refusals < 0 {
			return errors.New("a number of refusals isn't below 0")
		}
		if len(w.Which) > 20 {
			return errors.New("a report names at most 20 refusals of an agent")
		}
		for _, r := range w.Which {
			if r.At <= 0 || r.At > now.Add(time.Hour).Unix() {
				return errors.New("a time isn't in the future")
			}
			// Without a rule it would say nothing, and the page that lists it couldn't be shown.
			if len(r.Rules) == 0 || len(r.Rules) > 100 {
				return errors.New("a refusal names 1 to 100 rules")
			}
			texts = append(texts, r.Rules...)
		}
		texts = append(texts, w.ID, w.Name)
	}
	return api.Short(append(texts, p.Project, p.Computer, p.Rules, p.Tried)...)
}

// The states of one rule on one computer in one agent.
const (
	holds   = "holds"
	partly  = "partly"
	open    = "doesn't hold"
	unknown = "not known"
)

// State is what the register knows about one rule on one computer in one agent.
type State struct {
	Computer string    `json:"computer"`
	Agent    string    `json:"agent"`
	State    string    `json:"state"`
	Why      string    `json:"why,omitempty"`
	TriedAt  time.Time `json:"tried_at"`
}

// Rule is one rule with its states.
type Rule struct {
	Name   string  `json:"name"`
	States []State `json:"states"`
}

// Guard says whether an agent on one computer asks gal before it does something: yes, no or not known.
type Guard struct {
	Computer string `json:"computer"`
	Agent    string `json:"agent"`
	Asks     string `json:"asks"`
	Why      string `json:"why,omitempty"`
	// The times are missing where it never did.
	AskedAt   *time.Time `json:"asked_at,omitempty"`
	RefusedAt *time.Time `json:"refused_at,omitempty"`
	Refusals  int        `json:"refusals"`
	SentAt    time.Time  `json:"sent_at"`
}

// Project is what the register says about one project.
type Project struct {
	ID     string    `json:"id"`
	Name   string    `json:"name"`
	SentAt time.Time `json:"sent_at"`
	// Days is how long a try counts.
	Days   int     `json:"days"`
	Rules  []Rule  `json:"rules"`
	Guards []Guard `json:"guards"`
	// Refused is what gal refused in the last days, the newest first.
	Refused []Refused `json:"refused"`
}

// Line is a project in the list.
type Line struct {
	ID        string    `json:"id"`
	Name      string    `json:"name"`
	SentAt    time.Time `json:"sent_at"`
	Computers int       `json:"computers"`
	Holds     int       `json:"holds"`
	Open      int       `json:"open"`
	Unknown   int       `json:"unknown"`
	// Quiet is how many agents worked without asking gal.
	Quiet int `json:"quiet"`
}

func ago(now, then time.Time) int {
	return int(now.Sub(then).Hours() / 24)
}

func moment(at *int64) *time.Time {
	if at == nil {
		return nil
	}
	t := time.Unix(*at, 0).UTC()
	return &t
}

// guard says what one computer's report is worth now about one agent.
func guard(k kept, w Watched, days int, now time.Time) Guard {
	g := Guard{k.Proof.Computer, w.Name, "yes", "", moment(w.Asked), moment(w.Refused), w.Refusals, k.SentAt}
	switch {
	case ago(now, k.SentAt) >= days:
		g.Asks, g.Why = unknown, fmt.Sprintf("last heard of %d days ago", ago(now, k.SentAt))
	case w.Alone != nil:
		g.Asks, g.Why = "no", "it worked without asking on "+moment(w.Alone).Format("2 January at 15:04 UTC")
	case w.Asked == nil:
		g.Asks, g.Why = unknown, "it hasn't asked yet"
	case ago(now, *g.AskedAt) >= days:
		g.Asks, g.Why = unknown, fmt.Sprintf("last asked %d days ago", ago(now, *g.AskedAt))
	}
	return g
}

// judge says what one computer's report is worth now, for one rule in one agent. current is the sum of the newest rules that were heard of.
func judge(p Proof, agent Tried, rule, current string, days int, now time.Time) (state, why string) {
	if p.Tried != current || p.Rules != current {
		return unknown, "the rules have changed since it was tried"
	}
	if slices.ContainsFunc(p.Watch, func(w Watched) bool { return w.ID == agent.ID && w.Alone != nil }) {
		return unknown, "it worked without asking gal"
	}
	if old := ago(now, time.Unix(agent.At, 0)); old >= days {
		return unknown, fmt.Sprintf("last tried %d days ago", old)
	}
	i := slices.IndexFunc(p.Rows, func(r api.Row) bool { return r.Name == rule })
	if i < 0 {
		return unknown, "not tried"
	}
	cell := p.Rows[i].Agents[agent.ID]
	return map[string]string{"yes": holds, "partly": partly, "no": open, "not known": unknown}[cell.Answer], cell.Why
}

// Refused is one time that gal refused something on one computer.
type Refused struct {
	At       time.Time `json:"at"`
	Computer string    `json:"computer"`
	Agent    string    `json:"agent"`
	Rules    []string  `json:"rules"`
}

// register puts the reports of all computers together.
func register(id string, all []kept, days int, now time.Time) Project {
	// The newest report says which rules are the valid ones.
	slices.SortStableFunc(all, func(a, b kept) int { return b.SentAt.Compare(a.SentAt) })
	out := Project{ID: id, Name: all[0].Proof.Project, SentAt: all[0].SentAt, Days: days, Rules: []Rule{}, Guards: []Guard{}, Refused: []Refused{}}
	for _, k := range all {
		for _, w := range k.Proof.Watch {
			out.Guards = append(out.Guards, guard(k, w, days, now))
			for _, r := range w.Which {
				if at := time.Unix(r.At, 0).UTC(); ago(now, at) < days {
					out.Refused = append(out.Refused, Refused{at, k.Proof.Computer, w.Name, r.Rules})
				}
			}
		}
	}
	slices.SortStableFunc(out.Refused, func(a, b Refused) int { return b.At.Compare(a.At) })
	out.Refused = out.Refused[:min(len(out.Refused), 100)]
	current := all[0].Proof.Rules
	var names []string
	for _, k := range all {
		// What was tried with other rules names rules that may be gone.
		if k.Proof.Tried == current {
			for _, row := range k.Proof.Rows {
				if !slices.Contains(names, row.Name) {
					names = append(names, row.Name)
				}
			}
		}
	}
	if names == nil {
		for _, row := range all[0].Proof.Rows {
			names = append(names, row.Name)
		}
	}
	for _, name := range names {
		rule := Rule{Name: name, States: []State{}}
		for _, k := range all {
			for _, agent := range k.Proof.Agents {
				state, why := judge(k.Proof, agent, name, current, days, now)
				rule.States = append(rule.States, State{k.Proof.Computer, agent.Name, state, why, time.Unix(agent.At, 0).UTC()})
			}
		}
		out.Rules = append(out.Rules, rule)
	}
	return out
}

type service struct {
	folder api.Folder
	days   int
	now    func() time.Time
}

// For is what one team keeps.
func (s service) For(team string) service {
	s.folder = s.folder.For(team)
	return s
}

// reports reads what every computer sent for one project.
func (s service) reports(id string) ([]kept, error) {
	files, err := os.ReadDir(s.folder.Path(id))
	if err != nil {
		return nil, err
	}
	var all []kept
	for _, file := range files {
		if computer, ok := strings.CutSuffix(file.Name(), ".json"); ok && api.ValidID.MatchString(computer) {
			var k kept
			raw, err := os.ReadFile(s.folder.Path(id, file.Name()))
			if err == nil {
				err = json.Unmarshal(raw, &k)
			}
			if err != nil {
				// One bad file must not hide the others.
				log.Printf("%s/%s: %v", id, file.Name(), err)
				continue
			}
			all = append(all, k)
		}
	}
	if all == nil {
		return nil, fs.ErrNotExist
	}
	return all, nil
}

func (s service) list(w http.ResponseWriter, _ *http.Request) {
	folders, err := s.folder.Entries()
	if err != nil {
		api.Fail(w, err)
		return
	}
	lines := []Line{}
	for _, f := range folders {
		if !f.IsDir() || !api.ValidID.MatchString(f.Name()) {
			continue
		}
		all, err := s.reports(f.Name())
		if err != nil {
			log.Printf("%s: %v", f.Name(), err)
			continue
		}
		p := register(f.Name(), all, s.days, s.now())
		line := Line{ID: p.ID, Name: p.Name, SentAt: p.SentAt, Computers: len(all)}
		for _, g := range p.Guards {
			if g.Asks == "no" {
				line.Quiet++
			}
		}
		for _, rule := range p.Rules {
			for _, state := range rule.States {
				switch state.State {
				case holds:
					line.Holds++
				case unknown:
					line.Unknown++
				default:
					line.Open++
				}
			}
		}
		lines = append(lines, line)
	}
	// What needs somebody comes first.
	slices.SortStableFunc(lines, func(a, b Line) int {
		return cmp.Or(b.Quiet-a.Quiet, b.Open-a.Open, b.Unknown-a.Unknown)
	})
	api.Send(w, http.StatusOK, lines)
}

func (s service) get(w http.ResponseWriter, r *http.Request) {
	id := r.PathValue("id")
	if !api.ValidID.MatchString(id) {
		http.NotFound(w, r)
		return
	}
	all, err := s.reports(id)
	if errors.Is(err, fs.ErrNotExist) {
		http.NotFound(w, r)
		return
	}
	if err != nil {
		api.Fail(w, err)
		return
	}
	api.Send(w, http.StatusOK, register(id, all, s.days, s.now()))
}

func (s service) put(w http.ResponseWriter, r *http.Request) {
	id, computer := r.PathValue("id"), r.PathValue("computer")
	if !api.ValidID.MatchString(id) || !api.ValidID.MatchString(computer) {
		api.Send(w, http.StatusBadRequest, api.Problem{Error: "a name has letters, digits, - _ and ."})
		return
	}
	k := kept{SentAt: s.now().UTC().Truncate(time.Second)}
	if err := api.Read(w, r, &k.Proof); err != nil {
		api.Send(w, http.StatusBadRequest, api.Problem{Error: "this isn't a report of gal try: " + err.Error()})
		return
	}
	if err := k.Proof.check(s.now()); err != nil {
		api.Send(w, http.StatusBadRequest, api.Problem{Error: err.Error()})
		return
	}
	raw, err := json.Marshal(k)
	if err == nil {
		err = s.folder.Keep(s.folder.Path(id, computer+".json"), raw)
	}
	if err != nil {
		api.Fail(w, err)
		return
	}
	w.WriteHeader(http.StatusNoContent)
}

func newHandler(s service, token string) http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /healthz", func(w http.ResponseWriter, _ *http.Request) {
		api.Send(w, http.StatusOK, map[string]string{"status": "ok"})
	})
	mux.Handle("GET /v1/proofs", api.Allowed(token, s, service.list))
	mux.Handle("GET /v1/proofs/{id}", api.Allowed(token, s, service.get))
	mux.Handle("PUT /v1/proofs/{id}/{computer}", api.Allowed(token, s, service.put))
	api.Everything(mux, token, api.Shelves{"proofs": s.folder}, api.AtOnce)
	return mux
}

func main() {
	address, folder, token, err := api.Settings(os.Getenv, "127.0.0.1:8412", "proofs")
	if err != nil {
		log.Fatal(err)
	}
	days, err := api.Days(os.Getenv)
	if err != nil {
		log.Fatal(err)
	}
	kept, err := api.Open(folder)
	if err != nil {
		log.Fatal(err)
	}
	if err := api.Serve("enforcements API", address, folder, newHandler(service{kept, days, time.Now}, token)); err != nil {
		log.Fatal(err)
	}
}
