package capacity

import (
	"fmt"
	"sync"
	"testing"
)

// Test fixture only. One serialized owner, one epoch, one indivisible resource.
type ledger struct {
	mu       sync.Mutex
	revision int64
	active   string
	receipts map[string]event
	seen     map[string]bool
}
type event struct{ action, token string }

func owner() *ledger {
	return &ledger{revision: 7, receipts: map[string]event{}, seen: map[string]bool{}}
}
func (a *ledger) record(id, action, token string, v int64, confirmed bool) string {
	a.mu.Lock()
	defer a.mu.Unlock()
	if prior, found := a.receipts[id]; found {
		if prior == (event{action, token}) {
			return "replay"
		}
		return "conflict"
	}
	if a.revision != v {
		return "stale"
	}
	switch action {
	case "claim":
		if a.active != "" || a.seen[token] {
			return "unavailable"
		}
		a.active = token
		a.seen[token] = true
	case "return":
		if !confirmed || a.active != token {
			return "unverified"
		}
		a.active = ""
	default:
		return "unknown"
	}
	a.receipts[id] = event{action, token}
	a.revision++
	return "recorded"
}

func TestConcurrent(t *testing.T) {
	a := owner()
	for i := 0; i < 40; i++ {
		base := a.revision
		doc := swap(t, 1)
		doc["revision"] = base
		doc["protected"] = object{"known": object{"a": 0, "b": 1}}
		started := make(chan string, 2)
		goNow := make(chan struct{})
		results := make(chan string, 2)
		for j := 0; j < 2; j++ {
			token := fmt.Sprintf("job-%d-%d", i, j)
			doc["requests"] = object{token: object{"here": object{"a": 1}}}
			data := raw(t, doc)
			go func() {
				answer := Evaluate(data, Reference{"demo", base, 10})
				started <- answer.Status
				<-goNow
				if answer.Binding || answer.Comparison == nil || answer.Fixed.Placements[token] != "here" {
					results <- "bad plan"
					return
				}
				results <- a.record(token, "claim", token, answer.Revision, false)
			}()
		}
		first, second := <-started, <-started
		close(goNow)
		counts := map[string]int{}
		for j := 0; j < 2; j++ {
			counts[<-results]++
		}
		if first != "exact" || second != "exact" || counts["recorded"] != 1 || counts["stale"] != 1 || a.revision != base+1 {
			t.Fatal("two readers must yield one charge and one stale decision", counts)
		}
		winner := a.active
		if a.record(winner, "claim", winner, base, false) != "replay" {
			t.Fatal("lost reply")
		}
		if a.record("return-"+winner, "return", winner, base+1, true) != "recorded" {
			t.Fatal("verified return failed")
		}
	}
}
func TestReceipt(t *testing.T) {
	a := owner()
	if a.record("first", "claim", "v1", 7, false) != "recorded" {
		t.Fatal("first")
	}
	if a.record("stop", "return", "v1", 8, false) != "unverified" || a.active != "v1" {
		t.Fatal("early credit")
	}
	if a.record("stop", "return", "v1", 8, true) != "recorded" {
		t.Fatal("return failed")
	}
	if a.record("old", "claim", "v2", 7, false) != "stale" {
		t.Fatal("stale revision reused")
	}
	if a.record("second", "claim", "v2", 9, false) != "recorded" {
		t.Fatal("second")
	}
	if a.record("second", "claim", "other", 9, false) != "conflict" {
		t.Fatal("changed replay")
	}
	if a.record("stop", "return", "v1", 8, true) != "replay" || a.active != "v2" {
		t.Fatal("receipt rebound")
	}
	if a.record("wrong", "return", "v1", 10, true) != "unverified" || a.active != "v2" {
		t.Fatal("old owner")
	}
}
