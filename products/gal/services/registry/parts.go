package main

import _ "embed"

// parts.json is a byte-for-byte copy of question 002's table, as registry.json is of question 001's registry. A test compares the two.
//
//go:embed parts.json
var partsJSON []byte

const partsSHA256 = "5a7091baa88e3a355573ab5cad5554244acfb6caee66502ca4b1989a54a779d6"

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
}

func (p Parts) kind(id string) (Kind, bool) {
	for _, k := range p.Kinds {
		if k.ID == id {
			return k, true
		}
	}
	return Kind{}, false
}

func loadParts(raw []byte) (Parts, error) {
	var p Parts
	err := decodeStudyFile("parts.json", raw, partsSHA256, &p)
	return p, err
}
