package main

import (
	"crypto/sha1"
	"fmt"
	"regexp"
	"strings"
	"time"
)

// The part of the assessment results of OSCAL 1.2.3 (https://pages.nist.gov/OSCAL) that is used here.
type (
	object = map[string]any
	list   = []any
)

const (
	oscal = "1.2.3"
	// names is where the words of GAL in a document of OSCAL come from.
	names = "https://gal.run/ns/oscal"
)

// uuid is a name-based one (version 5 of RFC 9562): the same thing has the same one in every report, so a system that has read one before finds it again.
func uuid(parts ...string) string {
	sum := sha1.Sum([]byte("\x6b\xa7\xb8\x11\x9d\xad\x11\xd1\x80\xb4\x00\xc0\x4f\xd4\x30\xc8" + names + "\x00" + strings.Join(parts, "\x00")))
	b := sum[:16]
	b[6], b[8] = b[6]&0x0f|0x50, b[8]&0x3f|0x80
	return fmt.Sprintf("%x-%x-%x-%x-%x", b[:4], b[4:6], b[6:8], b[8:10], b[10:16])
}

var odd = regexp.MustCompile(`[^\p{L}\p{N}._-]`)

// token is the number of a decision as OSCAL can write it. The number itself stands beside it.
func token(ref string) string {
	t := odd.ReplaceAllString(ref, "_")
	if !regexp.MustCompile(`^[\p{L}_]`).MatchString(t) {
		t = "_" + t
	}
	return t
}

func stamp(t time.Time) string { return t.UTC().Format(time.RFC3339) }

// results writes the evidence of a project as assessment results. OSCAL knows only satisfied and not-satisfied. What nobody knows isn't satisfied, and the reason
// says that it is the third thing.
func results(e Evidence, now time.Time) object {
	first := now
	var observations, findings list
	seen := func(rule Seen, s State) string {
		id := uuid(e.ID, "seen", rule.Rule, s.Agent, s.Computer, stamp(s.TriedAt))
		if s.TriedAt.Before(first) {
			first = s.TriedAt
		}
		text := map[string]string{
			holds:    "gal try broke this rule on purpose, and it held.",
			unknown:  "It isn't known whether this rule holds: " + s.Why + ".",
			open:     "gal try broke this rule on purpose, and it didn't hold.",
			"partly": "gal try broke this rule on purpose in several ways, and it held in some of them.",
		}[s.State]
		if s.Why != "" && s.State != unknown {
			text += " " + cut(s.Why)
		}
		one := object{"uuid": id, "title": cut(rule.Rule + " in " + s.Agent + " on " + s.Computer), "description": cut(text), "methods": list{"TEST"}, "collected": stamp(s.TriedAt),
			"props": list{prop("state", s.State), prop("agent", s.Agent), prop("computer", s.Computer)}}
		if e.Days > 0 {
			one["expires"] = stamp(s.TriedAt.AddDate(0, 0, e.Days))
		}
		observations = append(observations, one)
		return id
	}
	for _, f := range e.Findings {
		var related list
		for _, rule := range f.Seen {
			for _, s := range rule.States {
				related = append(related, object{"observation-uuid": seen(rule, s)})
			}
		}
		status := object{"state": "satisfied", "reason": "pass"}
		text := "Every rule that carries this decision was seen to hold."
		if f.State != holds {
			status = object{"state": "not-satisfied", "reason": map[string]string{open: "fail", unknown: "other"}[f.State], "remarks": strings.Join(f.Why, "\n\n")}
			text = map[string]string{open: "A rule that carries this decision doesn't hold.", unknown: "It isn't known whether this decision holds."}[f.State]
		}
		one := object{"uuid": uuid(e.ID, "finding", f.Ref), "title": f.Ref, "description": text, "props": list{prop("ref", f.Ref), prop("state", f.State)},
			"target": object{"type": "objective-id", "target-id": token(f.Ref), "status": status}}
		if related != nil {
			one["related-observations"] = related
		}
		findings = append(findings, one)
	}
	for _, rule := range e.Rest {
		for _, s := range rule.States {
			seen(rule, s)
		}
	}
	for _, g := range e.Guards {
		text := map[string]string{"yes": "This agent asks gal before it does something.", "no": "This agent worked without asking gal: " + g.Why + ".", unknown: "It isn't known whether this agent asks gal: " + g.Why + "."}[g.Asks]
		if g.AskedAt != nil {
			text += " It last asked on " + stamp(*g.AskedAt) + "."
		}
		observations = append(observations, object{"uuid": uuid(e.ID, "guard", g.Agent, g.Computer, stamp(g.SentAt)), "title": cut(g.Agent + " on " + g.Computer), "description": cut(text + " " + fmt.Sprintf("Refusals that were counted: %d.", g.Refusals)),
			"methods": list{"EXAMINE"}, "collected": stamp(g.SentAt), "props": list{prop("asks", g.Asks), prop("refusals", fmt.Sprint(g.Refusals)), prop("agent", g.Agent), prop("computer", g.Computer)}})
	}
	result := object{"uuid": uuid(e.ID, "result", stamp(now)), "title": "What holds in " + e.Name, "description": "Rules for coding agents, broken on purpose by gal try to see whether they hold.",
		"start": stamp(first), "end": stamp(now), "reviewed-controls": object{"control-selections": list{object{"include-all": object{}}}}}
	// OSCAL has no empty lists.
	if observations != nil {
		result["observations"] = observations
	}
	if findings != nil {
		result["findings"] = findings
	}
	plan := uuid("plan")
	return object{"assessment-results": object{
		"uuid":        uuid(e.ID, "document", stamp(now)),
		"metadata":    object{"title": "GAL: " + e.Name, "last-modified": stamp(now), "version": stamp(now), "oscal-version": oscal},
		"import-ap":   object{"href": "#" + plan, "remarks": "There is no plan of an assessor. What is tried, and how, stands in the manual of gal try."},
		"results":     list{result},
		"back-matter": object{"resources": list{object{"uuid": plan, "title": "gal try", "rlinks": list{object{"href": "https://github.com/gal-run/gal/blob/main/products/gal/docs/try.md"}}}}},
	}}
}

func prop(name, value string) object {
	return object{"name": name, "ns": names, "value": cut(value)}
}
