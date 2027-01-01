// Copyright 2027 GAL Runtime. Licensed under Apache-2.0.
package capacity

import (
	"bytes"
	"encoding/json"
	"io"
	"regexp"
	"sort"
	"unicode/utf8"
)

// Limit the decoder as well as the search. A valid input has no arrays.
const MaxBytes = 1 << 20
const axesLimit = 32
const invalid = "invalid_input"
const limited = "limit"

var identifier = regexp.MustCompile(`^[A-Za-z0-9][A-Za-z0-9._:/-]{0,95}$`)

type object = map[string]any
type vector [axesLimit]int64
type option struct {
	name string
	cost vector
}
type request struct {
	id      string
	choices []option
}
type batch struct {
	axes                            []string
	rooms                           map[string]vector
	jobs                            []request
	future                          []vector
	expires, returnBy, coveredUntil int64
}

func names[T any](m map[string]T) []string {
	keys := make([]string, 0, len(m))
	for k := range m {
		keys = append(keys, k)
	}
	sort.Strings(keys)
	return keys
}

// Read tokens so a later value cannot replace an earlier debit with the same name.
func readValue(d *json.Decoder, depth int) (any, string) {
	tok, err := d.Token()
	if err != nil || depth > 4 {
		return nil, invalid
	}
	mark, ok := tok.(json.Delim)
	if !ok {
		return tok, ""
	}
	if mark != '{' {
		return nil, invalid
	}
	out := object{}
	for d.More() {
		token, err := d.Token()
		k, ok := token.(string)
		if err != nil || !ok || !identifier.MatchString(k) {
			return nil, invalid
		}
		if _, exists := out[k]; exists {
			return nil, invalid
		}
		if len(out) >= 4096 {
			return nil, limited
		}
		value, reason := readValue(d, depth+1)
		if reason != "" {
			return nil, reason
		}
		out[k] = value
	}
	if t, err := d.Token(); err != nil || t != json.Delim('}') {
		return nil, invalid
	}
	return out, ""
}

func number(v any) (int64, bool) {
	n, ok := v.(json.Number)
	if !ok {
		return 0, false
	}
	result, err := n.Int64()
	return result, err == nil && result >= 0
}

func read(raw []byte, ref Reference) (batch, string) {
	var b batch
	if len(raw) > MaxBytes {
		return b, limited
	}
	if !utf8.Valid(raw) || ref.Revision < 0 || ref.At < 0 || !identifier.MatchString(ref.Epoch) {
		return b, invalid
	}
	d := json.NewDecoder(bytes.NewReader(raw))
	d.UseNumber()
	value, reason := readValue(d, 0)
	if reason != "" {
		return b, reason
	}
	m, ok := value.(object)
	if _, err := d.Token(); !ok || err != io.EOF {
		return b, invalid
	}
	keys := []string{"schema", "epoch", "revision", "observed", "expires", "return_by", "covered_until", "complete", "capacity", "protected", "claims", "requests"}
	for _, key := range keys {
		if _, ok := m[key]; !ok {
			return b, "missing_fields"
		}
	}
	if len(m) != len(keys) || m["schema"] != Schema {
		return b, invalid
	}
	complete, ok := m["complete"].(bool)
	if !ok {
		return b, invalid
	}
	if !complete {
		return b, "incomplete"
	}
	epoch, ok := m["epoch"].(string)
	if !ok || !identifier.MatchString(epoch) {
		return b, invalid
	}
	rev, r := number(m["revision"])
	start, s := number(m["observed"])
	end, e := number(m["expires"])
	due, t := number(m["return_by"])
	horizon, h := number(m["covered_until"])
	if !r || !s || !e || !t || !h || start >= end {
		return b, invalid
	}
	if epoch != ref.Epoch || rev != ref.Revision {
		return b, "stale_version"
	}
	if ref.At < start || ref.At >= end {
		return b, "outside_interval"
	}
	if due < end || horizon < due {
		return b, "short_protection"
	}
	b.expires, b.returnBy, b.coveredUntil = end, due, horizon
	reason = b.populate(m)
	return b, reason
}

func (b *batch) populate(m object) string {
	supply, a := m["capacity"].(object)
	protection, p := m["protected"].(object)
	claims, c := m["claims"].(object)
	jobs, j := m["requests"].(object)
	if !a || !p || !c || !j {
		return invalid
	}
	if len(supply) == 0 {
		return "no_resources"
	}
	if len(protection) == 0 {
		return "no_states"
	}
	if len(supply) > axesLimit || len(protection) > 16 || len(jobs) > 128 {
		return limited
	}
	b.axes = names(supply)
	index := map[string]int{}
	for i, k := range b.axes {
		index[k] = i
	}
	parse := func(raw any, dense bool) (vector, string) {
		var amounts vector
		values, ok := raw.(object)
		if !ok {
			return amounts, invalid
		}
		positive := false
		for k, rawValue := range values {
			i, exists := index[k]
			n, valid := number(rawValue)
			if !exists || !valid {
				return amounts, invalid
			}
			amounts[i] = n
			if n > 0 {
				positive = true
			}
		}
		if dense && len(values) != len(index) {
			return amounts, "missing_resource"
		}
		if !dense && !positive {
			return amounts, invalid
		}
		return amounts, ""
	}
	free, reason := parse(supply, true)
	if reason != "" {
		return reason
	}
	for _, name := range names(claims) {
		charge, reason := parse(claims[name], false)
		if reason != "" {
			return reason
		}
		for i := range b.axes {
			if charge[i] > free[i] {
				return "baseline_overcommitted"
			}
			free[i] -= charge[i]
		}
	}
	b.rooms = make(map[string]vector, len(protection))
	for _, name := range names(protection) {
		reserve, reason := parse(protection[name], true)
		if reason != "" {
			return reason
		}
		room := free
		for i := range b.axes {
			if reserve[i] > room[i] {
				return "baseline_overcommitted"
			}
			room[i] -= reserve[i]
		}
		b.rooms[name] = room
	}
	for _, id := range names(jobs) {
		if _, held := claims[id]; held {
			return invalid
		}
		choices, ok := jobs[id].(object)
		if !ok {
			return invalid
		}
		if len(choices) > 16 {
			return limited
		}
		job := request{id: id}
		for _, name := range names(choices) {
			cost, reason := parse(choices[name], false)
			if reason != "" {
				return reason
			}
			job.choices = append(job.choices, option{name, cost})
		}
		b.jobs = append(b.jobs, job)
	}
	return ""
}
