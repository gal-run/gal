package main

import (
	"crypto/sha256"
	_ "embed"
	"encoding/hex"
	"encoding/json"
	"fmt"
)

// registry.json is a byte-for-byte copy of the study's own file (Go cannot embed a file above its module). A test compares the two.
//
//go:embed registry.json
var registryJSON []byte

//go:embed sample.json
var sampleJSON []byte

const registrySHA256 = "d586fd46fc40e5d9e81358e71dc9d08c755994c4ac824a6f5a4d725262f740f5"

// File is one file an agent's documentation names, with the half question 001 gives it.
type File struct {
	Path     string `json:"path"`
	Half     string `json:"half"`
	Base     string `json:"base"`
	Generic  bool   `json:"generic"`
	Mentions *int   `json:"mentions"`
}

// Agent is one coding agent of the study.
type Agent struct {
	ID           string   `json:"id"`
	Name         string   `json:"name"`
	Files        []File   `json:"files"`
	NoFileOfKind []string `json:"no_file_of_kind"`
	// Parts, BuiltIn and NotFound are question 002's: the kinds its documentation describes, those that are built in, and those not found in it.
	Parts    []Part   `json:"parts"`
	BuiltIn  []string `json:"built_in"`
	NotFound []string `json:"not_found"`
	// Rules are question 003's: how the documentation says items that apply together combine, and the dimensions it says nothing about.
	Rules              []Rule   `json:"rules"`
	RulesNotDocumented []string `json:"rules_not_documented"`
	// Takes is question 004's: what the documentation says the agent does with configuration written for another.
	Takes []Taken `json:"takes"`
	// Reach is question 006's: whether a rule about a file or a host also holds in the shell.
	Reach map[string]Said `json:"reach"`
	// Loads is question 008's: which instruction files reached the agent, or nil when the study did not start it.
	Loads *Loads `json:"loads"`
	// Followed is question 010's: how often the agent kept a convention, by where it was written, or nil when the study did not measure it.
	Followed *Followed `json:"followed"`
}

// Agents is the study's registry, with its counts. The questions read the documentation on different days.
type Agents struct {
	DocumentationRead string  `json:"documentation_read"`
	PartsRead         string  `json:"parts_read"`
	RulesRead         string  `json:"rules_read"`
	TakesRead         string  `json:"takes_read"`
	ReachRead         string  `json:"reach_read"`
	LoadsObserved     string  `json:"loads_observed"`
	Files             int     `json:"files"`
	Guidance          int     `json:"guidance"`
	Controls          int     `json:"controls"`
	Kinds             int     `json:"kinds"`
	Agents            []Agent `json:"agents"`
}

// decodeStudyFile reads a study's file, and refuses one whose bytes are not the pinned ones.
func decodeStudyFile[T any](name string, raw []byte, want string) (v T, err error) {
	sum := sha256.Sum256(raw)
	if got := hex.EncodeToString(sum[:]); got != want {
		return v, fmt.Errorf("%s is not the study's file: sha256 %s", name, got)
	}
	err = json.Unmarshal(raw, &v)
	return v, err
}

func loadAgents(raw []byte) (Agents, error) {
	a, err := decodeStudyFile[Agents]("registry.json", raw, registrySHA256)
	if err != nil {
		return Agents{}, err
	}
	for _, agent := range a.Agents {
		for _, f := range agent.Files {
			a.Files++
			switch f.Half {
			case "guidance":
				a.Guidance++
			case "controls":
				a.Controls++
			default:
				return Agents{}, fmt.Errorf("%s: %s has half %q", agent.ID, f.Path, f.Half)
			}
		}
	}
	return a, nil
}

// Item is one entry of a configuration, such as one command.
type Item struct {
	Name    string `json:"name"`
	Content string `json:"content"`
}

// Section is every item of one kind.
type Section struct {
	Kind  string `json:"kind"`
	Label string `json:"label"`
	Items []Item `json:"items"`
	// Effects and Trigger are question 002's: what the kind does to the agent, and when it reaches it. An empty trigger is one the study does not state.
	Effects []string `json:"effects"`
	Trigger string   `json:"trigger"`
	// Standards are question 005's: the specifications that define the kind or a part of it, most supported first.
	Standards []Standard `json:"standards"`
}

// Configuration is what an organization approved, before it is grouped.
type Configuration struct {
	Name         string    `json:"name"`
	Organization string    `json:"organization"`
	Sections     []Section `json:"sections"`
}

// Group is the sections of one half, or of neither.
type Group struct {
	Half     string    `json:"half"`
	Title    string    `json:"title"`
	Meaning  string    `json:"meaning"`
	Sections []Section `json:"sections"`
}

// Grouped is a configuration in question 001's two halves.
type Grouped struct {
	Name         string  `json:"name"`
	Organization string  `json:"organization"`
	Groups       []Group `json:"groups"`
}

// halfOf is the table in section 1.2 of question 001: text put into the model's context is guidance, what the harness executes or enforces
// itself is controls, and subagents start further loops, so they are in neither half.
var halfOf = map[string]string{
	"instructions": "guidance",
	"commands":     "guidance",
	"hooks":        "controls",
	"settings":     "controls",
	"subagents":    "neither",
}

// kindOf is question 002's name for each kind of section.
var kindOf = map[string]string{
	"instructions": "instruction-file",
	"commands":     "command",
	"hooks":        "hook",
	"settings":     "settings-file",
	"subagents":    "subagent",
}

func group(c Configuration, parts Parts, standards Standards) (Grouped, error) {
	g := Grouped{Name: c.Name, Organization: c.Organization, Groups: []Group{
		{Half: "guidance", Title: "Guidance", Meaning: "text the model reads and may or may not follow", Sections: []Section{}},
		{Half: "controls", Title: "Controls", Meaning: "values the harness enforces", Sections: []Section{}},
		{Half: "neither", Title: "Neither half", Meaning: "subagents shape the work: further loops with their own context and tools", Sections: []Section{}},
	}}
	for _, s := range c.Sections {
		half, ok := halfOf[s.Kind]
		if !ok {
			return Grouped{}, fmt.Errorf("question 001 gives no half to %q", s.Kind)
		}
		kind, ok := parts.kind(kindOf[s.Kind])
		if !ok {
			return Grouped{}, fmt.Errorf("question 002 has no kind for %q", s.Kind)
		}
		s.Effects, s.Trigger, s.Standards = kind.effects(), kind.Trigger, standards.of(kind.ID)
		for i := range g.Groups {
			if g.Groups[i].Half == half {
				g.Groups[i].Sections = append(g.Groups[i].Sections, s)
			}
		}
	}
	return g, nil
}
