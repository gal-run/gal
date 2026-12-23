package main

import (
	_ "embed"
	"fmt"
)

// followed.json is a byte-for-byte copy of question 010's counts. A test compares the two.
//
//go:embed followed.json
var followedJSON []byte

const followedSHA256 = "20d5fd8fde40ff5cd2c83c6246a229819e9146d7db6bd13b8e838c8e7d3ef86f"

// Count is how many of the replies kept a project's convention.
type Count struct {
	Kept int `json:"kept"`
	Of   int `json:"of"`
}

// Followed is question 010's counts for the one client it measured: where a convention was written, and how often the reply kept it.
type Followed struct {
	Agent      string `json:"agent"`
	Client     string `json:"client"`
	ObservedOn string `json:"observed_on"`
	Note       string `json:"note"`
	// CloserFile counts the replies that followed the closer of two files that disagreed. It was also the later one.
	CloserFile Count `json:"closer_file"`
	// WrittenDown and NotWritten are the same tasks with the convention in the instruction file and without it.
	WrittenDown Count `json:"written_down"`
	NotWritten  Count `json:"not_written"`
	// InASkillDescription and WithoutThatSkill are the same tasks with the convention only in a skill's description, and without it.
	InASkillDescription Count `json:"in_a_skill_description"`
	WithoutThatSkill    Count `json:"without_that_skill"`
}

func loadFollowed(raw []byte) (Followed, error) {
	return decodeStudyFile[Followed]("followed.json", raw, followedSHA256)
}

// addFollowed puts question 010's counts on the one agent it measured.
func addFollowed(agents []Agent, followed *Followed) error {
	for i := range agents {
		if agents[i].ID == followed.Agent {
			agents[i].Followed = followed
			return nil
		}
	}
	return fmt.Errorf("question 010 measured %q, which question 001 does not list", followed.Agent)
}
