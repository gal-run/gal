// Copyright 2027 GAL Runtime. Licensed under Apache-2.0.
package capacity

import "math"

// A cost may already use the largest representable budget. Saturation is
// valid for demand bounds only. Actual costs are always kept in full.
func boundSum(x, y int64) int64 {
	if x > math.MaxInt64-y {
		return math.MaxInt64
	}
	return x + y
}

func largest(job request, n int) vector {
	var v vector
	for i := range job.choices {
		for k := 0; k < n; k++ {
			v[k] = max(v[k], job.choices[i].cost[k])
		}
	}
	return v
}

func suffix(jobs []request, n int) []vector {
	out := make([]vector, len(jobs)+1)
	for j := len(jobs) - 1; j >= 0; j-- {
		v := largest(jobs[j], n)
		for k := 0; k < n; k++ {
			out[j][k] = boundSum(v[k], out[j+1][k])
		}
	}
	return out
}

// A clipped coordinate has at most min(past,future)+1 values. Reserve
// enough attempts for every state and also for the fixed comparison.
func certified(jobs []request, future []vector, n, states int) bool {
	var past vector
	width, left := 1, workLimit/(states+1)
	for j, job := range jobs {
		left -= width * len(job.choices)
		if left < 0 {
			return false
		}
		width = 1
		v := largest(job, n)
		for k := 0; k < n; k++ {
			past[k] = boundSum(past[k], v[k])
			span := min(past[k], future[j+1][k])
			// Test before adding one or multiplying into the product.
			if span >= int64(widthLimit/width) {
				return false
			}
			width *= int(span) + 1
		}
	}
	return true
}

// Try a stable grouping by all resources touched by any option. Names and
// options stay together. If neither order is certified, keep name order.
func (b *batch) prepare() {
	n := len(b.axes)
	b.future = suffix(b.jobs, n)
	if certified(b.jobs, b.future, n, len(b.rooms)) {
		return
	}
	var order []uint32
	groups := make(map[uint32][]request)
	for _, job := range b.jobs {
		v := largest(job, n)
		var mask uint32
		for k := range b.axes {
			if v[k] != 0 {
				mask |= 1 << k
			}
		}
		if groups[mask] == nil {
			order = append(order, mask)
		}
		groups[mask] = append(groups[mask], job)
	}
	if len(order) < 2 {
		return
	}
	next := make([]request, 0, len(b.jobs))
	for _, mask := range order {
		next = append(next, groups[mask]...)
	}
	future := suffix(next, n)
	if certified(next, future, n, len(b.rooms)) {
		b.jobs, b.future = next, future
	}
}

func clipped[T key](used T, room, future *vector, n int) T {
	var result T
	for k := 0; k < n; k++ {
		result[k] = min(room[k]-used[k], future[k])
	}
	return result
}
