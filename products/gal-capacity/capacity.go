// Copyright 2027 GAL Runtime. Licensed under Apache-2.0.

// Package capacity compares nonbinding assignments across possible resource states.
package capacity

import (
	"crypto/sha256"
	"fmt"
	"maps"
)

const (
	Version    = "0.1.0-dev.3"
	Schema     = "gal-capacity/1"
	workLimit  = 250000
	widthLimit = 16384
)

// Reference identifies the caller's expected state and decision tick.
type Reference struct {
	Epoch    string `json:"epoch"`
	Revision int64  `json:"revision"`
	At       int64  `json:"at"`
}

// Plan gives one complete witness, including the cost on every named axis.
type Plan struct {
	Count      int               `json:"count"`
	Placements map[string]string `json:"placements"`
	Debit      map[string]int64  `json:"debit"`
}

// Comparison describes alternative decisions for the same set of requests.
type Comparison struct {
	Reference
	Expires      int64            `json:"expires"`
	ReturnBy     int64            `json:"return_by"`
	CoveredUntil int64            `json:"covered_until"`
	SHA256       string           `json:"input_sha256"`
	Ready        int              `json:"ready"`
	Minimum      map[string]int64 `json:"minimum"`
	Fixed        Plan             `json:"fixed"`
	States       map[string]Plan  `json:"states"`
	Adaptive     int              `json:"adaptive"`
	Possible     int              `json:"possible"`
}

// Reply carries an exact comparison or a reason for withholding the entire answer.
type Reply struct {
	Schema  string `json:"schema"`
	Version string `json:"version"`
	Binding bool   `json:"binding"`
	Status  string `json:"status"`
	Reason  string `json:"reason,omitempty"`
	*Comparison
}

func refuse(reason string) Reply {
	status := "unknown"
	if reason == invalid {
		status = "invalid"
	}
	return Reply{Schema: Schema, Version: Version, Status: status, Reason: reason}
}

type selection struct {
	previous    *selection
	job, choice int
}
type key interface {
	[4]int64 | [8]int64 | [16]int64 | [32]int64
}

type partial[T key] struct {
	used  T
	count int
	last  *selection
}

func (b *batch) solve(room vector, work *int) (Plan, string) {
	switch n := len(b.axes); {
	case n <= 4:
		return pack[[4]int64](b, room, work)
	case n <= 8:
		return pack[[8]int64](b, room, work)
	case n <= 16:
		return pack[[16]int64](b, room, work)
	default:
		return pack[[32]int64](b, room, work)
	}
}

func pack[T key](b *batch, room vector, work *int) (Plan, string) {
	layer := []partial[T]{{}}
	var frozen []partial[T]
	index := make(map[T]int)
	for j, job := range b.jobs {
		if len(job.choices) == 0 {
			continue
		}
		// Both skipping and accepting move to the next boundary. A skip
		// can also merge keys. Keep actual debits with the winning witness.
		frozen, layer = layer, frozen[:0]
		clear(index)
		future := &b.future[j+1]
		for i := range frozen {
			p := &frozen[i]
			key := clipped(p.used, &room, future, len(b.axes))
			if slot, ok := index[key]; ok {
				if layer[slot].count < p.count {
					layer[slot] = *p
				}
				continue
			}
			index[key] = len(layer)
			layer = append(layer, *p)
		}
		for i := range frozen {
			prev := &frozen[i]
		optionLoop:
			for k := range job.choices {
				if *work == 0 {
					return Plan{}, limited
				}
				*work--
				cost := &job.choices[k].cost
				total := prev.used
				for axis := range b.axes {
					if cost[axis] > room[axis]-total[axis] {
						continue optionLoop
					}
					total[axis] += cost[axis]
				}
				key := clipped(total, &room, future, len(b.axes))
				slot, exists := index[key]
				if exists && layer[slot].count >= prev.count+1 {
					continue
				}
				if !exists {
					if len(layer) >= widthLimit {
						return Plan{}, limited
					}
					slot = len(layer)
					index[key] = slot
					layer = append(layer, partial[T]{})
				}
				layer[slot] = partial[T]{total, prev.count + 1, &selection{prev.last, j, k}}
			}
		}
	}
	best := &layer[0]
	for i := range layer {
		if layer[i].count > best.count {
			best = &layer[i]
		}
	}
	return check(b, best, room)
}

// Reconstruct from original options. Debit by subtraction before adding any cost.
func check[T key](b *batch, best *partial[T], room vector) (Plan, string) {
	plan := Plan{Count: best.count, Placements: map[string]string{}, Debit: map[string]int64{}}
	remaining := room
	for p := best.last; p != nil; p = p.previous {
		job := &b.jobs[p.job]
		if _, found := plan.Placements[job.id]; found {
			return Plan{}, "inconsistent_witness"
		}
		choice := &job.choices[p.choice]
		plan.Placements[job.id] = choice.name
		for i := range b.axes {
			if choice.cost[i] > remaining[i] {
				return Plan{}, "inconsistent_witness"
			}
			remaining[i] -= choice.cost[i]
		}
	}
	if len(plan.Placements) != best.count {
		return Plan{}, "inconsistent_witness"
	}
	for i, key := range b.axes {
		if room[i]-remaining[i] != best.used[i] {
			return Plan{}, "inconsistent_witness"
		}
		plan.Debit[key] = best.used[i]
	}
	return plan, ""
}

// Evaluate has no clock, network, storage or allocation side effects.
// Completeness, time and identity are obligations of the snapshot producer.
func Evaluate(raw []byte, ref Reference) Reply {
	b, reason := read(raw, ref)
	if reason != "" {
		return refuse(reason)
	}
	keys := names(b.rooms)
	least := b.rooms[keys[0]]
	for _, room := range b.rooms {
		for i := range b.axes {
			least[i] = min(least[i], room[i])
		}
	}
	b.prepare()
	work := workLimit
	fixed, reason := b.solve(least, &work)
	if reason != "" {
		return refuse(reason)
	}
	out := &Comparison{
		Reference: ref, Expires: b.expires, ReturnBy: b.returnBy, CoveredUntil: b.coveredUntil,
		SHA256: fmt.Sprintf("%x", sha256.Sum256(raw)), Ready: len(b.jobs), Minimum: map[string]int64{},
		Fixed: fixed, States: map[string]Plan{}, Adaptive: len(b.jobs),
	}
	for i, key := range b.axes {
		out.Minimum[key] = least[i]
	}
	cache := map[vector]Plan{least: fixed}
	for _, key := range keys {
		room := b.rooms[key]
		plan, ok := cache[room]
		if !ok {
			plan, reason = b.solve(room, &work)
			if reason != "" {
				return refuse(reason)
			}
			cache[room] = plan
		}
		if plan.Count < fixed.Count {
			return refuse("inconsistent_witness")
		}
		out.Adaptive = min(out.Adaptive, plan.Count)
		out.Possible = max(out.Possible, plan.Count)
		out.States[key] = Plan{plan.Count, maps.Clone(plan.Placements), maps.Clone(plan.Debit)}
	}
	return Reply{Schema: Schema, Version: Version, Status: "exact", Comparison: out}
}
