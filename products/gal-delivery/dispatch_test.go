package delivery

import (
	"context"
	"errors"
	"sync"
	"testing"
)

// A deterministic in-memory recipient. The lock covers comparison, effect,
// receipt and advance together. A barrier makes concurrent reads coincide.
type store struct {
	mu               sync.Mutex
	p                Policy
	o                Observation
	writes, attempts int
	lost             bool
	barrier          *sync.WaitGroup
}

func (s *store) Read(context.Context) (Policy, Observation, error) {
	s.mu.Lock()
	p, o := s.p, s.o
	s.mu.Unlock()
	if s.barrier != nil {
		s.barrier.Done()
		s.barrier.Wait()
	}
	return p, o, nil
}
func (s *store) CompareAndApply(_ context.Context, plan Proposal) error {
	s.mu.Lock()
	defer s.mu.Unlock()
	s.attempts++
	current, err := Assess(s.p, s.o)
	if err != nil || current.ID != plan.ID || s.o.Generation != plan.Generation {
		return ErrChanged
	}
	s.o.Generation++
	s.writes++
	s.o.Receipt = "applied"
	if s.lost {
		return errors.New("connection closed")
	}
	return nil
}

func TestConcurrent(t *testing.T) {
	p, o := fixture()
	s := &store{p: p, o: o, barrier: new(sync.WaitGroup)}
	key := proposal(t, p, o).ID
	const workers = 16
	s.barrier.Add(workers)
	result := make(chan error, workers)
	for range workers {
		go func() { result <- Dispatch(t.Context(), s, key, nil) }()
	}
	won := 0
	for range workers {
		err := <-result
		if err == nil {
			won++
		} else if !errors.Is(err, ErrChanged) {
			t.Fatal(err)
		}
	}
	if won != 1 || s.writes != 1 || s.attempts != workers {
		t.Fatal("concurrent double application")
	}
}

func TestReview(t *testing.T) {
	p, o := fixture()
	o.Scope = "protected"
	s := &store{p: p, o: o}
	key := proposal(t, p, o).ID
	other := o
	other.Generation++
	old := proposal(t, p, other).ID
	for _, review := range []Review{nil, func(context.Context, Proposal) (string, error) { return old, nil }} {
		if !errors.Is(Dispatch(t.Context(), s, key, review), ErrBlocked) || s.attempts != 0 {
			t.Fatal("review bypass")
		}
	}
	accept := func(_ context.Context, v Proposal) (string, error) {
		if v.Outcome != "review" {
			t.Fatal("unexpected review")
		}
		return key, nil
	}
	if err := Dispatch(t.Context(), s, key, accept); err != nil || s.writes != 1 {
		t.Fatal("exact approval rejected", err)
	}
}

func TestChanges(t *testing.T) {
	p, o := fixture()
	key := proposal(t, p, o).ID
	s := &store{p: p, o: o}
	s.o.Generation++
	if err := Dispatch(t.Context(), s, key, nil); !errors.Is(err, ErrChanged) || s.attempts != 0 {
		t.Fatal("stale proposal reached writer")
	}
	s.p.Actions["merge"] = "review"
	key = proposal(t, s.p, s.o).ID
	changed := func(context.Context, Proposal) (string, error) { s.o.Open = false; return key, nil }
	if !errors.Is(Dispatch(t.Context(), s, key, changed), ErrChanged) || s.writes != 0 {
		t.Fatal("changed during review")
	}
}

func TestLostReply(t *testing.T) {
	p, o := fixture()
	s := &store{p: p, o: o, lost: true}
	key := proposal(t, p, o).ID
	if !errors.Is(Dispatch(t.Context(), s, key, nil), ErrUncertain) {
		t.Fatal("uncertain result was lost")
	}
	if !errors.Is(Dispatch(t.Context(), s, key, nil), ErrChanged) {
		t.Fatal("retry reused proposal")
	}
	if v := proposal(t, p, s.o); v.Outcome != "recorded" {
		t.Fatal("missing receipt")
	}
	s.o.Receipt = "unknown"
	if !errors.Is(Dispatch(t.Context(), s, proposal(t, p, s.o).ID, nil), ErrUncertain) || s.attempts != 1 {
		t.Fatal("retry despite uncertainty")
	}
}

func TestRetirement(t *testing.T) {
	p, o := fixture()
	p.Actions["retire"] = "auto"
	o.Phase = "retire"
	o.Health = "good"
	s := &store{p: p, o: o}
	if !errors.Is(Dispatch(t.Context(), s, proposal(t, p, o).ID, nil), ErrBlocked) || s.attempts != 0 {
		t.Fatal("retirement was dispatched")
	}
}
