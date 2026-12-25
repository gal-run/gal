// Command compliance-api carries what holds back to where the risks are decided. A decision in a register of risks becomes a rule with `gal suggest --from`, and
// the rule keeps its number. This service finds the rules of each number, asks what the tries saw of them, and gives that as evidence: as assessment results of
// OSCAL, and, if it is told where, into CISO Assistant.
//
// It follows chapters 14 to 16 of the paper on governance. What was seen to hold, what was seen not to hold and what nobody knows stay three things: a report
// never takes the third for the first. It keeps no copy of the other registers, and it changes no decision.
package main

import (
	"cmp"
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"io/fs"
	"log"
	"net/http"
	"net/url"
	"os"
	"slices"
	"strings"
	"time"

	"github.com/gal-run/gal/products/gal/services/internal/api"
)

// Decision is what the governance API says about one rule.
type Decision struct {
	Rule  string `json:"rule"`
	Owner string `json:"owner"`
	Until string `json:"until"`
	Ref   string `json:"ref"`
	State string `json:"state"`
}

// State is what the enforcements API says about one rule on one computer in one agent.
type State struct {
	Computer string    `json:"computer"`
	Agent    string    `json:"agent"`
	State    string    `json:"state"`
	Why      string    `json:"why"`
	TriedAt  time.Time `json:"tried_at"`
}

// Guard says whether an agent on one computer asks gal at all.
type Guard struct {
	Computer string     `json:"computer"`
	Agent    string     `json:"agent"`
	Asks     string     `json:"asks"`
	Why      string     `json:"why"`
	AskedAt  *time.Time `json:"asked_at"`
	Refusals int        `json:"refusals"`
	SentAt   time.Time  `json:"sent_at"`
}

// Seen is one rule and where it was tried.
type Seen struct {
	Rule   string  `json:"name"`
	States []State `json:"states"`
}

// The three answers to whether a decision holds.
const (
	holds   = "holds"
	open    = "doesn't hold"
	unknown = "not known"
)

// Finding is one decision of the register with what is known about it.
type Finding struct {
	Ref, State string
	// Why is empty if it holds.
	Why  []string
	Seen []Seen
}

// Evidence is everything about one project.
type Evidence struct {
	ID, Name string
	Days     int
	Findings []Finding
	// Rest are the rules without a number.
	Rest   []Seen
	Guards []Guard
}

// about is what a rule is about, without what it says: the governance API names a rule so, and a try puts the answer before it. A number at the end tells
// two rules with the same words apart, and each side counts for itself. So the number goes, and rules with the same words count together: all of them have to
// hold, and all of them have to be tried.
func about(tried string) string {
	if i := strings.IndexAny(tried, " ,"); i >= 0 {
		return plain(strings.TrimLeft(tried[i+1:], " "))
	}
	return "everything"
}

func plain(rule string) string {
	if i := strings.LastIndex(rule, " ("); i > 0 && strings.HasSuffix(rule, ")") && strings.Trim(rule[i+2:len(rule)-1], "0123456789") == "" {
		return rule[:i]
	}
	return rule
}

// gather puts the two registers together.
func gather(id, name string, days int, decisions []Decision, rules []Seen, guards []Guard) Evidence {
	out := Evidence{ID: id, Name: name, Days: days, Guards: guards}
	taken, alike := map[string]bool{}, map[string]int{}
	for _, d := range decisions {
		alike[plain(d.Rule)]++
	}
	for _, rule := range rules {
		if len(rule.States) > 0 {
			alike[about(rule.Rule)]--
		}
	}
	for _, d := range decisions {
		if d.Ref == "" {
			continue
		}
		i := slices.IndexFunc(out.Findings, func(f Finding) bool { return f.Ref == d.Ref })
		if i < 0 {
			out.Findings = append(out.Findings, Finding{Ref: d.Ref, State: holds})
			i = len(out.Findings) - 1
		}
		f := &out.Findings[i]
		for _, rule := range rules {
			if about(rule.Rule) == plain(d.Rule) && len(rule.States) > 0 {
				if !slices.ContainsFunc(f.Seen, func(s Seen) bool { return s.Rule == rule.Rule }) {
					f.Seen = append(f.Seen, rule)
				}
				taken[rule.Rule] = true
			}
		}
		switch {
		case d.State == "ended":
			f.is(open, d.Rule+": the decision ended on "+d.Until+", so a person is asked")
		case alike[plain(d.Rule)] > 0:
			f.is(unknown, d.Rule+": nobody has tried it")
		}
	}
	for i := range out.Findings {
		f := &out.Findings[i]
		for _, rule := range f.Seen {
			for _, s := range rule.States {
				if s.State != holds {
					// Partly, and every word that this service doesn't know, isn't enough.
					state := open
					if s.State == unknown {
						state = unknown
					}
					f.is(state, cut(rule.Rule+" in "+s.Agent+" on "+s.Computer+": "+cmp.Or(s.Why, s.State)))
				}
			}
		}
	}
	// An agent that works on a computer without a try there says nothing about this rule. One that doesn't ask holds nothing, whatever a try saw before.
	for _, g := range guards {
		for i := range out.Findings {
			f := &out.Findings[i]
			for _, rule := range f.Seen {
				at := slices.IndexFunc(rule.States, func(s State) bool { return s.Computer == g.Computer && s.Agent == g.Agent })
				where := rule.Rule + " in " + g.Agent + " on " + g.Computer + ": "
				switch {
				case g.Asks != unknown && at < 0:
					f.is(unknown, where+"it works there, and nobody has tried the rule")
				case g.Asks == "no" && rule.States[at].State == holds:
					f.is(unknown, where+"it worked without asking gal")
				}
			}
		}
	}
	slices.SortStableFunc(out.Findings, func(a, b Finding) int { return strings.Compare(a.Ref, b.Ref) })
	for _, rule := range rules {
		if !taken[rule.Rule] {
			out.Rest = append(out.Rest, rule)
		}
	}
	return out
}

// is makes the answer worse, and never better.
func (f *Finding) is(state, why string) {
	if f.State != open {
		f.State = state
	}
	f.Why = append(f.Why, why)
}

func cut(text string) string {
	return strings.Join(strings.Fields(text), " ")
}

var errNothing = errors.New("nothing is known about this project")

// sources are the two services that it asks.
type sources struct {
	governance, enforcements *url.URL
	token                    string
	client                   *http.Client
}

// read asks one of them. What isn't there leaves into as it is.
func (s sources) read(ctx context.Context, from *url.URL, path, team string, into any) error {
	request, err := http.NewRequestWithContext(ctx, http.MethodGet, from.JoinPath(path).String(), nil)
	if err != nil {
		return err
	}
	if s.token != "" {
		request.Header.Set("Authorization", "Bearer "+s.token)
	}
	if team != "" {
		request.Header.Set(api.Team, team)
	}
	answer, err := s.client.Do(request)
	if err != nil {
		return err
	}
	defer answer.Body.Close()
	switch answer.StatusCode {
	case http.StatusOK:
		return json.NewDecoder(io.LimitReader(answer.Body, 16*api.Largest)).Decode(into)
	case http.StatusNotFound:
		return nil
	}
	return fmt.Errorf("%s answers %d", from.Host, answer.StatusCode)
}

func (s sources) evidence(ctx context.Context, team, id string) (Evidence, error) {
	var decided struct {
		Name      string     `json:"name"`
		Decisions []Decision `json:"decisions"`
		MissedAt  *time.Time `json:"missed_at"`
	}
	var tried struct {
		Name   string  `json:"name"`
		Days   int     `json:"days"`
		Rules  []Seen  `json:"rules"`
		Guards []Guard `json:"guards"`
	}
	if err := s.read(ctx, s.governance, "/v1/decisions/"+id, team, &decided); err != nil {
		return Evidence{}, err
	}
	if err := s.read(ctx, s.enforcements, "/v1/proofs/"+id, team, &tried); err != nil {
		return Evidence{}, err
	}
	if decided.Name == "" && tried.Name == "" {
		return Evidence{}, errNothing
	}
	out := gather(id, cmp.Or(decided.Name, tried.Name), tried.Days, decided.Decisions, tried.Rules, tried.Guards)
	if at := decided.MissedAt; at != nil {
		for i := range out.Findings {
			out.Findings[i].is(unknown, "a newer report of "+at.Format(time.DateOnly)+" had no room, so nobody knows whether this decision still counts")
		}
	}
	return out, nil
}

type service struct {
	sources
	team string
	now  func() time.Time
}

// For is what one team sees.
func (s service) For(team string) service {
	s.team = team
	return s
}

func (s service) get(w http.ResponseWriter, r *http.Request) {
	id := r.PathValue("id")
	if !api.ValidID.MatchString(id) {
		http.NotFound(w, r)
		return
	}
	evidence, err := s.evidence(r.Context(), s.team, id)
	switch {
	case errors.Is(err, errNothing):
		http.NotFound(w, r)
	case err != nil:
		log.Print(err)
		api.Send(w, http.StatusBadGateway, api.Problem{Error: "a service behind this one isn't answering"})
	default:
		api.Send(w, http.StatusOK, results(evidence, s.now()))
	}
}

func newHandler(s service) http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /healthz", func(w http.ResponseWriter, _ *http.Request) {
		api.Send(w, http.StatusOK, map[string]string{"status": "ok"})
	})
	mux.Handle("GET /v1/evidence/{id}", api.Allowed(s.token, s, service.get))
	return mux
}

func main() {
	address, folder, token, err := api.Settings(os.Getenv, "127.0.0.1:8416", "compliance")
	if err != nil {
		log.Fatal(err)
	}
	from := sources{token: token, client: &http.Client{Timeout: 5 * time.Second, CheckRedirect: stay}}
	for name, to := range map[string]struct {
		into  **url.URL
		usual string
	}{"GAL_GOVERNANCE_URL": {&from.governance, "http://127.0.0.1:8413"}, "GAL_ENFORCEMENTS_URL": {&from.enforcements, "http://127.0.0.1:8412"}} {
		if *to.into, err = api.Origin(cmp.Or(os.Getenv(name), to.usual)); err != nil {
			log.Fatalf("%s: %v", name, err)
		}
	}
	kept, err := api.Open(folder)
	if err != nil {
		log.Fatal(err)
	}
	to, err := ciso(os.Getenv)
	if err != nil {
		log.Fatal(err)
	}
	if to != nil {
		go to.keep(context.Background(), from, kept)
	}
	if err := api.Serve("compliance API", address, folder, newHandler(service{from, "", time.Now})); err != nil {
		log.Fatal(err)
	}
}

// stay follows no redirect: a key goes only where somebody has said.
func stay(*http.Request, []*http.Request) error { return http.ErrUseLastResponse }

// known reads what was sent before. Without it, everything is sent once more.
func known(folder api.Folder, name string) map[string]Sent {
	all := map[string]Sent{}
	raw, err := os.ReadFile(folder.Path(name))
	if err == nil {
		err = json.Unmarshal(raw, &all)
	}
	if err != nil && !errors.Is(err, fs.ErrNotExist) {
		log.Printf("%s: %v", name, err)
	}
	return all
}
