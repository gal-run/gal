// Package teams coordinates ready work through one lead and a shared worker queue.
// All handles for a team share the same in-memory account.
package teams

import (
	"errors"
	"strings"
	"sync"
	"unicode"
	"unicode/utf8"
)

const Version = "0.1.0"

var (
	ErrInput  = errors.New("invalid team input")
	ErrClosed = errors.New("admission closed")
	ErrStale  = errors.New("no matching live claim or decision")
)

// Policy sets independent limits on workers and open questions.
// Pause or Review serializes work. Separate disables grouping.
type Policy struct {
	Workers, Questions      int
	Pause, Review, Separate bool
}

func (p Policy) places(busy, pending int, closed bool) int {
	width, threshold := p.Workers, p.Questions
	if p.Pause || p.Review {
		width, threshold = 1, 1
	}
	if closed || pending >= threshold {
		return 0
	}
	return max(0, width-busy)
}

// Task costs a positive number of units each time work starts, including a resume.
type Task struct {
	Name string
	Cost uint64
}

type State string

const (
	Ready   State = "ready"
	Running State = "running"
	Waiting State = "waiting"
	Done    State = "done"
	Refused State = "refused"
	Failed  State = "failed"
)

type entry struct {
	task   Task
	state  State
	answer string
}

type queue struct {
	sync.Mutex
	scope    string
	policy   Policy
	balance  uint64
	closed   bool
	order    []*entry
	tasks    map[string]*entry
	busy     map[string]*lease
	pending  map[string]Decision
	revision uint64
}

// Lead is the host's interface to the person. Keep it out of worker code.
type Lead struct{ q *queue }

// Workers can only take work. Share this handle with all workers.
type Workers struct{ q *queue }

// Claim identifies one attempt. Copies still refer to the same attempt.
type Claim struct{ held *lease }
type lease struct {
	q      *queue
	owner  string
	job    *entry
	answer string
}

func valid(s string) bool {
	return utf8.ValidString(s) && strings.TrimSpace(s) != "" &&
		strings.IndexFunc(s, func(r rune) bool { return !unicode.IsPrint(r) }) < 0
}

// New starts a team. The host supplies a unique scope for each run and revision.
func New(scope string, p Policy, budget uint64) (Lead, Workers, error) {
	if !valid(scope) || p.Workers < 1 || p.Questions < 1 {
		return Lead{}, Workers{}, ErrInput
	}
	q := &queue{scope: scope, policy: p, balance: budget, tasks: make(map[string]*entry),
		busy: make(map[string]*lease), pending: make(map[string]Decision)}
	return Lead{q}, Workers{q}, nil
}

// Register admits an entire batch of dependency-checked tasks or none of it.
func (l Lead) Register(tasks ...Task) error {
	q := l.q
	q.Lock()
	defer q.Unlock()
	if q.closed {
		return ErrClosed
	}
	seen := make(map[string]bool)
	for _, t := range tasks {
		if !valid(t.Name) || t.Cost == 0 || seen[t.Name] || q.tasks[t.Name] != nil {
			return ErrInput
		}
		seen[t.Name] = true
	}
	for _, t := range tasks {
		j := &entry{task: t, state: Ready}
		q.tasks[t.Name] = j
		q.order = append(q.order, j)
	}
	return nil
}

// Take claims the first affordable ready task. A nil claim means no work available.
func (w Workers) Take(scope, worker string) (*Claim, error) {
	if !valid(worker) {
		return nil, ErrInput
	}
	q := w.q
	if q == nil || q.scope != scope {
		return nil, ErrStale
	}
	q.Lock()
	defer q.Unlock()
	if q.closed {
		return nil, ErrClosed
	}
	if q.busy[worker] != nil || q.policy.places(len(q.busy), len(q.pending), q.closed) == 0 {
		return nil, nil
	}
	for _, j := range q.order {
		if j.state != Ready || j.task.Cost > q.balance {
			continue
		}
		q.balance -= j.task.Cost
		h := &lease{q, worker, j, j.answer}
		j.state = Running
		q.busy[worker] = h
		return &Claim{h}, nil
	}
	return nil, nil
}

// Task and Answer return immutable data for this attempt. Answer is empty on first use.
func (c Claim) Task() Task     { return c.held.job.task }
func (c Claim) Answer() string { return c.held.answer }

// Finish records completion for host review. Fail also stops admission.
func (c Claim) Finish() error { return c.end(Done, nil) }
func (c Claim) Fail() error   { return c.end(Failed, nil) }

func (c Claim) end(next State, question *Question) error {
	h := c.held
	if h == nil {
		return ErrStale
	}
	q := h.q
	q.Lock()
	defer q.Unlock()
	if q.busy[h.owner] != h {
		return ErrStale
	}
	if question != nil {
		if q.closed {
			return ErrClosed
		}
		if err := q.park(h.job.task.Name, *question); err != nil {
			return err
		}
	}
	if next == Failed {
		q.closed = true
	}
	h.job.state = next
	delete(q.busy, h.owner)
	return nil
}

// Close blocks new work and decisions. Existing workers can still finish or fail.
func (l Lead) Close() {
	l.q.Lock()
	defer l.q.Unlock()
	l.q.closed = true
}

// Status is a detached snapshot. Each pending decision lists all affected tasks.
type Status struct {
	Scope     string
	Balance   uint64
	Closed    bool
	Tasks     map[string]State
	Active    map[string]string
	Questions []Decision
}

// Inspect returns a consistent view for the lead.
func (l Lead) Inspect() Status {
	q := l.q
	q.Lock()
	defer q.Unlock()
	s := Status{Scope: q.scope, Balance: q.balance, Closed: q.closed, Tasks: make(map[string]State),
		Active: make(map[string]string), Questions: q.questions()}
	for name, j := range q.tasks {
		s.Tasks[name] = j.state
	}
	for owner, h := range q.busy {
		s.Active[owner] = h.job.task.Name
	}
	return s
}
