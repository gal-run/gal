package teams

import (
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"maps"
	"math"
	"slices"
	"strings"
)

// Question describes the exact decision. A suggestion is never an answer.
// Include the affected action and revision in Facts.
type Question struct {
	Title, Facts string
	Options      []string
	Suggestion   string
}

// Decision is the view for the lead. Owners maps task names to suggestions.
type Decision struct {
	ID, Title, Facts string
	Options          []string
	Owners           map[string]string
}

// Ask gives up a live claim and returns its worker to the pool.
func (c Claim) Ask(x Question) error {
	if !valid(x.Title) || !valid(x.Facts) || !valid(x.Suggestion) {
		return ErrInput
	}
	seen := make(map[string]bool)
	for _, o := range x.Options {
		if !valid(o) || seen[o] {
			return ErrInput
		}
		seen[o] = true
	}
	if len(seen) > 0 && !seen[x.Suggestion] {
		return ErrInput
	}
	return c.end(Waiting, &x)
}

// Only call under the queue lock. Joining a group changes its audience and ID.
func (q *queue) park(task string, x Question) error {
	if q.revision == math.MaxUint64 {
		q.closed = true
		return ErrClosed
	}
	owner := ""
	if q.policy.Separate {
		owner = task
	}
	keyBytes, err := json.Marshal([]any{x.Title, x.Facts, append([]string{}, x.Options...), owner})
	if err != nil {
		return err
	}
	key := string(keyBytes)
	d, found := q.pending[key]
	if !found {
		d = Decision{Title: x.Title, Facts: x.Facts, Options: slices.Clone(x.Options), Owners: make(map[string]string)}
	}
	d.Owners[task] = x.Suggestion
	q.revision++
	data, _ := json.Marshal([]any{q.scope, q.revision, key, d.Owners})
	digest := sha256.Sum256(data)
	d.ID = hex.EncodeToString(digest[:])
	q.pending[key] = d
	return nil
}

func (q *queue) questions() []Decision {
	out := make([]Decision, 0, len(q.pending))
	for _, d := range q.pending {
		d.Owners = maps.Clone(d.Owners)
		d.Options = slices.Clone(d.Options)
		out = append(out, d)
	}
	slices.SortFunc(out, func(a, b Decision) int { return strings.Compare(a.ID, b.ID) })
	return out
}

// Reply applies a host-verified answer to the exact displayed group.
func (l Lead) Reply(scope, id, answer string) error { return l.resolve(scope, id, answer, false) }

// Refuse stops just these tasks. There is no implicit approval or automatic retry.
func (l Lead) Refuse(scope, id string) error { return l.resolve(scope, id, "", true) }

func (l Lead) resolve(scope, id, answer string, refuse bool) error {
	q := l.q
	if q == nil {
		return ErrStale
	}
	q.Lock()
	defer q.Unlock()
	if q.closed {
		return ErrClosed
	}
	if scope != q.scope {
		return ErrStale
	}
	for key, d := range q.pending {
		if d.ID != id {
			continue
		}
		if !refuse && (!valid(answer) || len(d.Options) > 0 && !slices.Contains(d.Options, answer)) {
			return ErrInput
		}
		for task := range d.Owners {
			j := q.tasks[task]
			if refuse {
				j.state = Refused
			} else {
				j.state = Ready
				j.answer = answer
			}
		}
		delete(q.pending, key)
		return nil
	}
	return ErrStale
}
