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
