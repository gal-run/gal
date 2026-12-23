package main

import (
	_ "embed"
	"fmt"
	"slices"
)

// portable.json is a byte-for-byte copy of question 004's table. A test compares the two.
//
//go:embed portable.json
var portableJSON []byte

const portableSHA256 = "138fcc3b25b89ace76296adc1dab9aa98fb3c64aaa7a93dadfed2b2bba630f34"

// PortableItem is one kind of configuration that question 004 follows from agent to agent. Paths are the project files that hold it; a
// path ending in "/" is a folder, and an item about a format or a step has none.
type PortableItem struct {
	ID    string   `json:"id"`
	Name  string   `json:"name"`
	Kinds []string `json:"kinds"`
	Paths []string `json:"paths"`
}

// Said is what an agent's documentation says it does with an item written for another agent. Detail says which files and under
// which limit; Code is "none" when the agent has no such mechanism.
type Said struct {
	Code   string  `json:"code"`
	Detail *string `json:"detail"`
}

// Portable is question 004's table.
type Portable struct {
	DocumentationRead string         `json:"documentation_read"`
	Note              string         `json:"note"`
	Items             []PortableItem `json:"items"`
	Agents            []Taking       `json:"agents"`
}

// Taking is what one agent does with each item.
type Taking struct {
	ID    string          `json:"id"`
	Name  string          `json:"name"`
	Items map[string]Said `json:"items"`
}

// Taken is one item and what one agent does with it.
type Taken struct {
	Item string `json:"item"`
	Name string `json:"name"`
	Said
}

func loadPortable(raw []byte) (Portable, error) {
	var p Portable
	err := decodeStudyFile("portable.json", raw, portableSHA256, &p)
	return p, err
}

// addPortable puts question 004's answers on question 001's agents, in the study's order of items.
func addPortable(agents []Agent, portable Portable) error {
	for i := range agents {
		a := &agents[i]
		at := slices.IndexFunc(portable.Agents, func(t Taking) bool { return t.ID == a.ID })
		if at < 0 {
			return fmt.Errorf("question 004 has no agent %q", a.ID)
		}
		a.Takes = []Taken{}
		for _, item := range portable.Items {
			said, ok := portable.Agents[at].Items[item.ID]
			if !ok {
				return fmt.Errorf("%s: question 004 does not say what it does with %s", a.ID, item.ID)
			}
			a.Takes = append(a.Takes, Taken{Item: item.ID, Name: item.Name, Said: said})
		}
	}
	return nil
}
