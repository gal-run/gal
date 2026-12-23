package main

import (
	_ "embed"
	"fmt"
	"slices"
)

// reach.json is a byte-for-byte copy of question 006's table. A test compares the two.
//
//go:embed reach.json
var reachJSON []byte

const reachSHA256 = "48332a95eeddb95050c48bc29d3910032954f6184fbb31f980ca520a319f5992"

// Reaches is question 006's table: whether a rule about a file or a host also holds once a shell command opens it.
type Reaches struct {
	DocumentationRead string   `json:"documentation_read"`
	Note              string   `json:"note"`
	Dimensions        []string `json:"dimensions"`
	Agents            []struct {
		ID    string          `json:"id"`
		Name  string          `json:"name"`
		Reach map[string]Said `json:"reach"`
	} `json:"agents"`
}

func loadReach(raw []byte) (Reaches, error) {
	return decodeStudyFile[Reaches]("reach.json", raw, reachSHA256)
}

// addReach puts question 006's answers on question 001's agents.
func addReach(agents []Agent, reaches Reaches) error {
	for i := range agents {
		a := &agents[i]
		for _, r := range reaches.Agents {
			if r.ID == a.ID {
				a.Reach = r.Reach
			}
		}
		if slices.ContainsFunc(reaches.Dimensions, func(d string) bool { return a.Reach[d].Code == "" }) || a.Reach == nil {
			return fmt.Errorf("question 006 does not answer for agent %q", a.ID)
		}
	}
	return nil
}
