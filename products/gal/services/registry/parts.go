package main

import (
	_ "embed"
	"fmt"
	"slices"
)

// parts.json is a byte-for-byte copy of question 002's table, as registry.json is of question 001's registry. A test compares the two.
//
//go:embed parts.json
var partsJSON []byte

const partsSHA256 = "7972877c94439d2380a62bc8b83d05370f4235974c54dcc8c0f6ec1678c534bb"

// Effect is one of the nine things question 002 says an item of configuration can do, with the half it falls in.
type Effect struct {
	Effect string `json:"effect"`
	Half   string `json:"half"`
}

// Kind is one of the study's 19 kinds of configuration. Trigger is empty when the study does not state one.
type Kind struct {
	ID      string   `json:"id"`
	Effects []Effect `json:"effects"`
	Trigger string   `json:"trigger"`
}

// PartFile is one project path the agents' documentation names, and what kind of file it is.
type PartFile struct {
	Path   string   `json:"path"`
	Folder bool     `json:"folder"`
	Kind   string   `json:"kind"`
	Agents []string `json:"agents"`
}

// Parts is question 002's table.
type Parts struct {
	DocumentationRead string     `json:"documentation_read"`
	Note              string     `json:"note"`
	Kinds             []Kind     `json:"kinds"`
	Files             []PartFile `json:"files"`
	Agents            []Named    `json:"agents"`
}

// Named is what one agent calls each kind its documentation describes. BuiltIn are kinds the agent has but the user writes nothing in.
type Named struct {
	ID      string            `json:"id"`
	Names   map[string]string `json:"names"`
	BuiltIn []string          `json:"built_in"`
}

// Part is one kind an agent documents, under the agent's own name. Effects and Trigger belong to the kind; they were not coded for each agent.
type Part struct {
	Kind    string   `json:"kind"`
	Name    string   `json:"name"`
	Effects []string `json:"effects"`
	Trigger string   `json:"trigger"`
}

func (p Parts) kind(id string) (Kind, bool) {
	for _, k := range p.Kinds {
		if k.ID == id {
			return k, true
		}
	}
	return Kind{}, false
}

func (k Kind) effects() []string {
	var names []string
	for _, e := range k.Effects {
		names = append(names, e.Effect)
	}
	return names
}

// addParts puts question 002's parts on question 001's agents, in the study's order of kinds.
func addParts(agents []Agent, parts Parts) error {
	named := map[string]Named{}
	for _, n := range parts.Agents {
		named[n.ID] = n
	}
	for i := range agents {
		a := &agents[i]
		n, ok := named[a.ID]
		if !ok {
			return fmt.Errorf("question 002 has no agent %q", a.ID)
		}
		a.BuiltIn, a.NotFound = n.BuiltIn, []string{}
		for _, k := range parts.Kinds {
			if name, ok := n.Names[k.ID]; ok {
				a.Parts = append(a.Parts, Part{Kind: k.ID, Name: name, Effects: k.effects(), Trigger: k.Trigger})
			} else if !slices.Contains(n.BuiltIn, k.ID) {
				a.NotFound = append(a.NotFound, k.ID)
			}
		}
	}
	return nil
}

func loadParts(raw []byte) (Parts, error) {
	var p Parts
	err := decodeStudyFile("parts.json", raw, partsSHA256, &p)
	return p, err
}
