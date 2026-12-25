// Command governance-api keeps who decided what. `gal send` brings the decisions of a project's rules, and the service says for each one who owns it,
// until when it counts and what it answers today. Each change is written into a record in which every line seals the lines before it.
//
// What a decision answers follows the paper on governance: nothing is let through without an owner and a date that isn't over (Theorem 10),
// and a decision whose date is over asks a person.
package main

import (
	"cmp"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"errors"
	"io/fs"
	"log"
	"net/http"
	"os"
	"slices"
	"strings"
	"sync"
	"time"

	"github.com/gal-run/gal/products/gal/services/internal/api"
)

// Decision is one rule: what it covers, what it says, who owns it and until when.
type Decision struct {
	Rule    string `json:"rule"`
	Verdict string `json:"verdict"`
	Owner   string `json:"owner,omitempty"`
	Until   string `json:"until,omitempty"`
	// Ref is the number of the decision in the register of risks that it comes from.
	Ref string `json:"ref,omitempty"`
}

// Report is the decisions of one project as they are written on the computer that sends them.
type Report struct {
	Schema    int        `json:"schema"`
	Project   string     `json:"project"`
	Computer  string     `json:"computer"`
	Decisions []Decision `json:"decisions"`
}

// Entry is one change: a rule that came, changed or went. Seal covers this line and, through the seal before it, all earlier ones.
type Entry struct {
	At     time.Time `json:"at"`
	From   string    `json:"from"`
	Rule   string    `json:"rule"`
	Before *Decision `json:"before"`
	After  *Decision `json:"after"`
	Seal   string    `json:"seal"`
}

type kept struct {
	SentAt time.Time `json:"sent_at"`
	From   string    `json:"from"`
	Report Report    `json:"report"`
	Record []Entry   `json:"record"`
	// MissedAt is when a newer report first had no room here. Until one is kept again, nobody knows whether these decisions still count.
	MissedAt *time.Time `json:"missed_at,omitempty"`
}

const day = "2006-01-02"

func (r Report) check() error {
	if r.Schema != 1 {
		return errors.New("this service reads schema 1: bring gal and the service to the same version")
	}
	if len(r.Decisions) > 1000 {
		return errors.New("a report has at most 1000 decisions")
	}
	texts, seen := []string{r.Project, r.Computer}, map[string]bool{}
	for _, d := range r.Decisions {
		if d.Rule == "" || seen[d.Rule] {
			return errors.New("each rule is named, and named once")
		}
		seen[d.Rule] = true
		if !slices.Contains([]string{"deny", "ask", "allow", "program"}, d.Verdict) {
			return errors.New("a decision says deny, ask or allow, or that a program decides")
		}
		if _, err := time.Parse(day, d.Until); d.Until != "" && err != nil {
			return errors.New("a date is written as 2027-03-01")
		}
		texts = append(texts, d.Rule, d.Owner, d.Ref)
	}
	return api.Short(texts...)
}

// today is what a decision answers on a date. A date counts until its end.
func today(d Decision, date string) string {
	switch {
	case d.Until != "" && date > d.Until:
		return "ask"
	case d.Verdict == "allow" && (d.Owner == "" || d.Until == ""):
		return "ask"
	}
	return d.Verdict
}

// Standing is a decision as it is today.
type Standing struct {
	Decision
	State string `json:"state"`
	Today string `json:"today"`
}

// The states of a decision.
const (
	inForce  = "in force"
	ended    = "ended"
	noOwner  = "no owner"
	endsSoon = "ends soon"
)

func standing(d Decision, now time.Time) Standing {
	date, soon := now.UTC().Format(day), now.UTC().AddDate(0, 0, 30).Format(day)
	s := Standing{Decision: d, State: inForce, Today: today(d, date)}
	switch {
	case d.Until != "" && date > d.Until:
		s.State = ended
	case d.Owner == "":
		s.State = noOwner
	case d.Until != "" && d.Until <= soon:
		s.State = endsSoon
	}
	return s
}

// Change is an entry as it is shown.
type Change struct {
	Entry
	// Looser says that afterwards more is let through, or that a refusal ends sooner. What only makes it stricter needs nobody's yes (Theorem 11).
	Looser bool `json:"looser"`
}

// counts is the decision if it counts at all: a permission without an owner or a date lets nothing through (Theorem 10).
func counts(d *Decision) *Decision {
	if d != nil && d.Verdict == "allow" && (d.Owner == "" || d.Until == "") {
		return nil
	}
	return d
}

func looser(before, after *Decision) bool {
	before, after = counts(before), counts(after)
	how := func(verdict string) int { return slices.Index([]string{"deny", "ask", "program", "allow"}, verdict) }
	// A decision without a date never ends.
	end := func(d *Decision) string { return cmp.Or(d.Until, "9999-99-99") }
	switch {
	case before == nil:
		return after != nil && after.Verdict == "allow"
	case after == nil:
		return before.Verdict != "allow"
	case how(after.Verdict) != how(before.Verdict):
		return how(after.Verdict) > how(before.Verdict)
	case after.Verdict == "allow":
		return end(after) > end(before)
	case after.Verdict == "deny" || after.Verdict == "program":
		return end(after) < end(before)
	}
	return false
}

func seal(before string, e Entry) string {
	e.Seal = ""
	raw, _ := json.Marshal(e)
	sum := sha256.Sum256(append([]byte(before), raw...))
	return hex.EncodeToString(sum[:])
}

// sealed says whether no line of the record was changed or taken out. It can't see that the newest lines were cut off.
func sealed(record []Entry) bool {
	before := ""
	for _, e := range record {
		if e.Seal != seal(before, e) {
			return false
		}
		before = e.Seal
	}
	return true
}

// changes adds to the record what differs between the decisions that were kept and those that came.
func changes(record []Entry, old, now []Decision, from string, at time.Time) []Entry {
	find := func(all []Decision, rule string) *Decision {
		if i := slices.IndexFunc(all, func(d Decision) bool { return d.Rule == rule }); i >= 0 {
			return &all[i]
		}
		return nil
	}
	add := func(rule string, before, after *Decision) {
		last := ""
		if len(record) > 0 {
			last = record[len(record)-1].Seal
		}
		e := Entry{At: at, From: from, Rule: rule, Before: before, After: after}
		e.Seal = seal(last, e)
		record = append(record, e)
	}
	for i, d := range now {
		if before := find(old, d.Rule); before == nil || *before != d {
			add(d.Rule, before, &now[i])
		}
	}
	for i, d := range old {
		if find(now, d.Rule) == nil {
			add(d.Rule, &old[i], nil)
		}
	}
	return record
}

// Project is what the service says about one project.
type Project struct {
	ID        string     `json:"id"`
	Name      string     `json:"name"`
	SentAt    time.Time  `json:"sent_at"`
	Decisions []Standing `json:"decisions"`
	// Record holds the changes, the newest first.
	Record   []Change   `json:"record"`
	Sealed   bool       `json:"sealed"`
	MissedAt *time.Time `json:"missed_at,omitempty"`
}

// Line is a project in the list.
type Line struct {
	ID       string    `json:"id"`
	Name     string    `json:"name"`
	SentAt   time.Time `json:"sent_at"`
	Rules    int       `json:"rules"`
	NoOwner  int       `json:"no_owner"`
	Ended    int       `json:"ended"`
	EndsSoon int       `json:"ends_soon"`
	// MissedAt is when a newer report had no room.
	MissedAt *time.Time `json:"missed_at,omitempty"`
}

type service struct {
	folder api.Folder
	now    func() time.Time
	// Two computers that send at once must not lose each other's lines of the record. Each team waits only for itself.
	lanes *api.Lanes
}

// For is what one team keeps.
func (s service) For(team string) service {
	s.folder = s.folder.For(team)
	return s
}

func (s service) lane() *sync.RWMutex { return s.lanes.Of(string(s.folder)) }

func (s service) read(id string) (kept, error) {
	var k kept
	raw, err := os.ReadFile(s.folder.Path(id + ".json"))
	if err == nil {
		err = json.Unmarshal(raw, &k)
	}
	return k, err
}

func (s service) list(w http.ResponseWriter, _ *http.Request) {
	files, err := s.folder.Entries()
	if err != nil {
		api.Fail(w, err)
		return
	}
	lines := []Line{}
	for _, file := range files {
		id, ok := strings.CutSuffix(file.Name(), ".json")
		if !ok || !api.ValidID.MatchString(id) {
			continue
		}
		k, err := s.read(id)
		if err != nil {
			// One bad file must not hide the others.
			log.Printf("%s: %v", file.Name(), err)
			continue
		}
		line := Line{ID: id, Name: k.Report.Project, SentAt: k.SentAt, Rules: len(k.Report.Decisions), MissedAt: k.MissedAt}
		for _, d := range k.Report.Decisions {
			switch standing(d, s.now()).State {
			case noOwner:
				line.NoOwner++
			case ended:
				line.Ended++
			case endsSoon:
				line.EndsSoon++
			}
		}
		lines = append(lines, line)
	}
	// What needs somebody comes first.
	slices.SortStableFunc(lines, func(a, b Line) int {
		if a.Ended != b.Ended {
			return b.Ended - a.Ended
		}
		return b.NoOwner - a.NoOwner
	})
	api.Send(w, http.StatusOK, lines)
}

func (s service) get(w http.ResponseWriter, r *http.Request) {
	id := r.PathValue("id")
	if !api.ValidID.MatchString(id) {
		http.NotFound(w, r)
		return
	}
	k, err := s.read(id)
	if errors.Is(err, fs.ErrNotExist) {
		http.NotFound(w, r)
		return
	}
	if err != nil {
		api.Fail(w, err)
		return
	}
	p := Project{ID: id, Name: k.Report.Project, SentAt: k.SentAt, Decisions: []Standing{}, Record: []Change{}, Sealed: sealed(k.Record), MissedAt: k.MissedAt}
	for _, d := range k.Report.Decisions {
		p.Decisions = append(p.Decisions, standing(d, s.now()))
	}
	for _, e := range slices.Backward(k.Record) {
		p.Record = append(p.Record, Change{e, looser(e.Before, e.After)})
	}
	api.Send(w, http.StatusOK, p)
}

func (s service) put(w http.ResponseWriter, r *http.Request) {
	id := r.PathValue("id")
	if !api.ValidID.MatchString(id) {
		api.Send(w, http.StatusBadRequest, api.Problem{Error: "a name has letters, digits, - _ and ."})
		return
	}
	var report Report
	if err := api.Read(w, r, &report); err != nil {
		api.Send(w, http.StatusBadRequest, api.Problem{Error: "these aren't decisions that gal sends: " + err.Error()})
		return
	}
	if err := report.check(); err != nil {
		api.Send(w, http.StatusBadRequest, api.Problem{Error: err.Error()})
		return
	}
	lane := s.lane()
	lane.Lock()
	defer lane.Unlock()
	before, err := s.read(id)
	if err != nil && !errors.Is(err, fs.ErrNotExist) {
		api.Fail(w, err)
		return
	}
	if err := s.keep(id, before, report, api.Source(r), s.folder.Keep); err != nil {
		var full api.Full
		if errors.As(err, &full) {
			err = cmp.Or(s.missed(id, before), err)
		}
		api.Fail(w, err)
		return
	}
	w.WriteHeader(http.StatusNoContent)
}

// keep writes the new decisions down, and in the record what is different now.
func (s service) keep(id string, before kept, report Report, from string, write func(path string, raw []byte) error) error {
	k := kept{SentAt: s.now().UTC().Truncate(time.Second), From: from, Report: report}
	k.Record = changes(before.Record, before.Report.Decisions, report.Decisions, report.Computer, k.SentAt)
	raw, err := json.Marshal(k)
	if err != nil {
		return err
	}
	return write(s.folder.Path(id+".json"), raw)
}

// missed writes down that a newer report had no room. It does so once, so a full team can't fill the disk with it.
func (s service) missed(id string, k kept) error {
	if k.MissedAt != nil || k.SentAt.IsZero() {
		return nil
	}
	at := s.now().UTC().Truncate(time.Second)
	k.MissedAt = &at
	raw, err := json.Marshal(k)
	if err != nil {
		return err
	}
	return s.folder.Write(s.folder.Path(id+".json"), raw)
}

// remove is for decisions that were read at GitHub and aren't there any more. The record says that they went, and it stays: whoever can change a repository
// can't take its history away. What a computer has sent stays too.
func (s service) remove(w http.ResponseWriter, r *http.Request) {
	id := r.PathValue("id")
	if api.Source(r) == "" {
		http.Error(w, "only what was read at GitHub can be taken away, by the service that read it", http.StatusMethodNotAllowed)
		return
	}
	if !api.ValidID.MatchString(id) {
		http.NotFound(w, r)
		return
	}
	lane := s.lane()
	lane.Lock()
	defer lane.Unlock()
	k, err := s.read(id)
	if err == nil && k.From == api.Source(r) && len(k.Report.Decisions) > 0 {
		none := k.Report
		none.Decisions = []Decision{}
		// Also when there is no more room: what is gone must not look as if it counted. It can happen only once, because nothing new comes in then.
		err = s.keep(id, k, none, k.From, s.folder.Write)
	}
	if err != nil && !errors.Is(err, fs.ErrNotExist) {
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
	mux.Handle("GET /v1/decisions", api.Allowed(token, s, service.list))
	mux.Handle("GET /v1/decisions/{id}", api.Allowed(token, s, service.get))
	mux.Handle("PUT /v1/decisions/{id}", api.Allowed(token, s, service.put))
	mux.Handle("DELETE /v1/decisions/{id}", api.Allowed(token, s, service.remove))
	api.Everything(mux, token, api.Shelves{"decisions": s.folder}, func(r *http.Request, clear func() error) error {
		lane := s.For(r.Header.Get(api.Team)).lane()
		lane.Lock()
		defer lane.Unlock()
		return clear()
	})
	return mux
}

func main() {
	address, folder, token, err := api.Settings(os.Getenv, "127.0.0.1:8413", "decisions")
	if err != nil {
		log.Fatal(err)
	}
	kept, err := api.Open(folder)
	if err != nil {
		log.Fatal(err)
	}
	if err := api.Serve("governance API", address, folder, newHandler(service{kept, time.Now, &api.Lanes{}}, token)); err != nil {
		log.Fatal(err)
	}
}
