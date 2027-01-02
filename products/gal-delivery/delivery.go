// Package delivery evaluates one delivery step and rechecks it at a project's
// own conditional writer. No credentials, queues or remote clients are built in.
package delivery

import (
	"context"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"regexp"
	"strings"
)

const (
	Version = "0.1.0"
	Schema  = "gal-delivery/1"
)

// Policy belongs to a trusted project owner. Omitted actions are off.
// Keep the map immutable during a call.
type Policy struct {
	Schema   string            `json:"schema"`
	Project  string            `json:"project"`
	Owner    string            `json:"owner"`
	Revision uint64            `json:"revision"`
	Actions  map[string]string `json:"actions"`
}

// Observation describes one requested effect. Evidence is the SHA-256 of an
// independently verified manifest including the destination and prerequisites.
// A tree may be unknown only while checks are incomplete.
type Observation struct {
	Schema     string `json:"schema"`
	Project    string `json:"project"`
	Target     string `json:"target"`
	Change     string `json:"change"`
	Generation uint64 `json:"generation"`
	Base       string `json:"base"`
	Head       string `json:"head"`
	Tree       string `json:"tree"`
	Evidence   string `json:"evidence"`
	Phase      string `json:"phase"`
	Scope      string `json:"scope"`
	Health     string `json:"health"`
	Receipt    string `json:"receipt"`
	Open       bool   `json:"open"`
	Checked    bool   `json:"checked"`
	Capacity   bool   `json:"capacity"`
}

// Proposal is a comparison key, never proof of permission. It contains no
// references to mutable policy data. A recipient compares ID at consumption.
type Proposal struct {
	ID         string `json:"id"`
	Project    string `json:"project"`
	Target     string `json:"target"`
	Change     string `json:"change"`
	Generation uint64 `json:"generation"`
	Action     string `json:"action"`
	Outcome    string `json:"outcome"`
	Reason     string `json:"reason"`
}

var name = regexp.MustCompile(`^[a-z][a-z0-9-]{0,62}$`)

func digest(s string, width int) bool {
	if len(s) != width || s == strings.Repeat("0", width) {
		return false
	}
	for _, c := range s {
		if !(c >= '0' && c <= '9' || c >= 'a' && c <= 'f') {
			return false
		}
	}
	return true
}

func phase(s string) bool {
	switch s {
	case "save", "transfer", "review", "merge", "build", "release", "canary", "promote", "confirm", "retire":
		return true
	}
	return false
}

func validate(p Policy, o Observation) error {
	if p.Schema != Schema || o.Schema != Schema || !name.MatchString(p.Project) ||
		p.Project != o.Project || !name.MatchString(p.Owner) || p.Revision == 0 || p.Actions == nil {
		return errors.New("invalid policy or project mismatch")
	}
	for k, v := range p.Actions {
		if (!phase(k) && k != "rollback") || (v != "off" && v != "auto" && v != "review") {
			return errors.New("unrecognized action or mode")
		}
	}
	if !name.MatchString(o.Change) || !name.MatchString(o.Target) || o.Generation == 0 ||
		o.Generation == ^uint64(0) || !digest(o.Evidence, 64) {
		return errors.New("invalid change, generation, target or evidence")
	}
	n := len(o.Base)
	if (n != 40 && n != 64) || !digest(o.Base, n) || !digest(o.Head, n) ||
		((o.Checked || o.Tree != "") && !digest(o.Tree, n)) {
		return errors.New("expected full matching Git object IDs")
	}
	if !phase(o.Phase) || (o.Scope != "ordinary" && o.Scope != "protected" && o.Scope != "unknown") ||
		(o.Receipt != "absent" && o.Receipt != "unknown" && o.Receipt != "applied") ||
		(o.Health != "pending" && o.Health != "good" && o.Health != "bad") {
		return errors.New("invalid phase, scope, receipt or health")
	}
	return nil
}

func route(o Observation) (string, bool) {
	switch o.Phase {
	case "promote", "confirm", "retire":
		if o.Health == "bad" {
			return "rollback", true
		}
		if o.Health == "pending" {
			return o.Phase, false
		}
	}
	return o.Phase, true
}

// Assess produces the initial proposal. Trusted review is a separate input at
// dispatch. The ID binds even the other policy actions and all evidence fields.
func Assess(p Policy, o Observation) (Proposal, error) {
	return assess(p, o, "")
}

func assess(p Policy, o Observation, approval string) (Proposal, error) {
	if err := validate(p, o); err != nil {
		return Proposal{}, err
	}
	action, measured := route(o)
	raw, err := json.Marshal(struct {
		Policy      Policy      `json:"policy"`
		Observation Observation `json:"observation"`
		Action      string      `json:"action"`
	}{p, o, action})
	if err != nil {
		return Proposal{}, err
	}
	sum := sha256.Sum256(raw)
	plan := Proposal{ID: hex.EncodeToString(sum[:]), Project: p.Project, Target: o.Target, Change: o.Change, Generation: o.Generation, Action: action}
	mode := p.Actions[action]
	plan.Outcome = "blocked"
	switch {
	case o.Receipt == "unknown":
		plan.Outcome, plan.Reason = "reconcile", "read-receipt"
	case o.Receipt == "applied":
		plan.Outcome, plan.Reason = "recorded", "already-applied"
	case mode == "" || mode == "off":
		plan.Reason = "disabled"
	case o.Scope == "unknown":
		plan.Reason = "classify-change"
	case !o.Open:
		plan.Reason = "held"
	case !o.Checked:
		plan.Reason = "check-prerequisites"
	case !o.Capacity:
		plan.Reason = "insufficient-capacity"
	case !measured:
		plan.Reason = "await-health"
	case (mode == "review" || o.Scope == "protected") && approval != plan.ID:
		plan.Outcome, plan.Reason = "review", "exact-review"
	case action == "retire":
		plan.Outcome, plan.Reason = "ready", "eligibility-only"
	default:
		plan.Outcome, plan.Reason = "ready", "recheck-at-recipient"
	}
	return plan, nil
}

var (
	ErrChanged   = errors.New("proposal changed")
	ErrBlocked   = errors.New("step cannot be dispatched")
	ErrUncertain = errors.New("reconcile with recipient before retry")
)

// Recipient must read its own authoritative data. CompareAndApply must atomically
// compare the complete binding and generation, commit once, persist a receipt
// and advance the generation. Return nil only for confirmed completion.
// Return ErrChanged only if the comparison rejected the effect before any write.
type Recipient interface {
	Read(context.Context) (Policy, Observation, error)
	CompareAndApply(context.Context, Proposal) error
}

// Review looks up an authenticated, independently recorded approval. It
// returns the approved ID or an empty string. The ID itself is public.
type Review func(context.Context, Proposal) (string, error)

// Dispatch checks an earlier Assess result against fresh recipient state.
// It never dispatches retirement. It makes at most one conditional attempt,
// returning ErrUncertain on a lost response, without automatic retries.
func Dispatch(ctx context.Context, dst Recipient, expected string, verify Review) error {
	if err := ctx.Err(); err != nil {
		return err
	}
	if dst == nil || !digest(expected, 64) {
		return ErrBlocked
	}
	p, o, err := dst.Read(ctx)
	if err != nil {
		return err
	}
	plan, err := Assess(p, o)
	if err != nil {
		return err
	}
	if plan.ID != expected {
		return ErrChanged
	}
	if plan.Outcome == "reconcile" {
		return ErrUncertain
	}
	if plan.Action == "retire" {
		return ErrBlocked
	}
	if plan.Outcome == "review" && verify != nil {
		id, err := verify(ctx, plan)
		if err != nil {
			return err
		}
		plan, err = assess(p, o, id)
		if err != nil {
			return err
		}
		if plan.ID != expected {
			return ErrChanged
		}
	}
	if plan.Outcome != "ready" {
		return ErrBlocked
	}
	if err := ctx.Err(); err != nil {
		return err
	}
	err = dst.CompareAndApply(ctx, plan)
	if err == nil || errors.Is(err, ErrChanged) {
		return err
	}
	return fmt.Errorf("%w: %v", ErrUncertain, err)
}
