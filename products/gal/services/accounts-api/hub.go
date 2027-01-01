package main

import (
	"encoding/json"
	"errors"
	"io"
	"io/fs"
	"net/http"
	"os"
	"path/filepath"
	"slices"
	"syscall"

	"github.com/gal-run/gal/products/gal/services/internal/api"
	"github.com/gal-run/gal/products/gal/services/internal/hub"
)

// Only an owner of the GitHub organization that owns gal-run/gal may review.
// Its numeric ID survives renames. A reused name alone grants nothing.
func reviewer(t Team) bool {
	return t.ID == "o279942361" && t.Name == "gal-run" && t.Role == admin
}

// All teams share one bounded inbox. Serialize the entire read/decide/replace,
// including across processes sharing the same local volume during an upgrade.
// The directory stays put while Write atomically replaces the file.
func (a accounts) inbox(change func(*hub.Board) (bool, error)) error {
	root := api.Folder(filepath.Dir(string(a.people.keys)))
	dir, err := os.Open(string(root))
	if err != nil {
		return err
	}
	defer dir.Close()
	if err = syscall.Flock(int(dir.Fd()), syscall.LOCK_EX); err != nil {
		return err
	}
	board, err := read[hub.Board](root.Path("hub.json"))
	if err != nil && !errors.Is(err, fs.ErrNotExist) {
		return err
	}
	save, err := change(&board)
	if err != nil || !save {
		return err
	}
	if err = write(root, "hub", board); err != nil {
		return err
	}
	return dir.Sync()
}

func (a accounts) teamProposals(team string, erase bool) ([]hub.Proposal, error) {
	var result []hub.Proposal
	err := a.inbox(func(b *hub.Board) (bool, error) {
		if erase {
			before := len(b.Items)
			b.Items = slices.DeleteFunc(b.Items, func(p hub.Proposal) bool { return p.Team == team })
			return len(b.Items) != before, nil
		}
		for _, p := range b.Items {
			if p.Team == team {
				p.Reviewer = ""
				result = append(result, p)
			}
		}
		return false, nil
	})
	return result, err
}

type hubChange struct {
	Team     string     `json:"team"`
	Person   string     `json:"person"`
	Action   string     `json:"action"`
	Draft    *hub.Draft `json:"draft"`
	ID       string     `json:"id"`
	Reason   string     `json:"reason"`
	Relevant bool       `json:"relevant"`
	Conduct  bool       `json:"conduct"`
}

type hubItem struct {
	ID     string    `json:"id"`
	Draft  hub.Draft `json:"draft"`
	State  string    `json:"state"`
	Reason string    `json:"reason,omitempty"`
	Mine   bool      `json:"mine"`
	Plan   string    `json:"plan,omitempty"`
}

func (a accounts) proposals(w http.ResponseWriter, r *http.Request, _ string, s Session) {
	w.Header().Set("Cache-Control", "private, no-store")
	var c hubChange
	post := r.Method == http.MethodPost
	if post {
		decoder := json.NewDecoder(http.MaxBytesReader(w, r.Body, 8192))
		decoder.DisallowUnknownFields()
		if decoder.Decode(&c) != nil || decoder.Decode(new(any)) != io.EOF {
			api.Send(w, 400, api.Problem{Error: "Use a single proposal or review."})
			return
		}
	}
	lane := a.lanes.Of(s.Team)
	lane.RLock()
	defer lane.RUnlock()
	who := hub.Actor{Person: s.ID, Team: s.Team, Maintainer: reviewer(s.team())}
	var receipt hub.Proposal
	items := []hubItem{}
	err := a.inbox(func(b *hub.Board) (bool, error) {
		// Recheck after waiting. Browser state is only a precondition.
		_, now, ok := a.signed(r)
		if !ok || now.ID != s.ID || now.team() != s.team() || !a.invited.Uses(now.Team, now.team().Name) {
			return false, hub.ErrDenied
		}
		if post {
			if c.Team != s.Team || c.Person != s.ID {
				return false, hub.ErrConflict
			}
			var err error
			switch {
			case c.Action == "submit" && c.Draft != nil && c.ID == "" && c.Reason == "" && !c.Conduct && !c.Relevant:
				before := len(b.Items)
				receipt, err = b.Submit(who, *c.Draft)
				return len(b.Items) != before, err
			case (c.Action == hub.Accepted || c.Action == hub.Returned) && c.Draft == nil:
				receipt, err = b.Decide(who, c.ID, c.Action, c.Reason, c.Relevant, c.Conduct)
				return err == nil, err
			default:
				return false, hub.ErrInvalid
			}
		}
		for _, p := range slices.Backward(b.Items) {
			mine := p.Author == s.ID && p.Team == s.Team
			if !mine && (!who.Maintainer || p.Author == s.ID) {
				continue
			}
			item := hubItem{ID: p.ID, Draft: p.Draft, State: p.State, Reason: p.Reason, Mine: mine}
			if p.State == hub.Accepted {
				plan, err := hub.Plan(p)
				if err != nil {
					return false, hub.ErrConflict
				}
				item.Plan = plan
			}
			items = append(items, item)
		}
		return false, nil
	})
	switch err {
	case nil:
		if post {
			api.Send(w, 200, map[string]string{"id": receipt.ID, "state": receipt.State})
		} else {
			api.Send(w, 200, map[string]any{"team": s.Team, "teamName": s.team().Name, "person": s.ID, "maintainer": who.Maintainer, "project": hub.Project, "revision": hub.Revision, "tasks": hub.Tasks(), "items": items})
		}
	case hub.ErrInvalid:
		api.Send(w, 400, api.Problem{Error: "Check the task and the length and characters of each field."})
	case hub.ErrDenied:
		api.Send(w, 403, api.Problem{Error: "This action requires an eligible team and the correct review permissions."})
	case hub.ErrConflict:
		api.Send(w, 409, api.Problem{Error: "Your account, proposal or review changed. Refresh before continuing."})
	case hub.ErrFull:
		api.Send(w, 429, api.Problem{Error: "The proposal limit has been reached."})
	default:
		api.Fail(w, err)
	}
}
