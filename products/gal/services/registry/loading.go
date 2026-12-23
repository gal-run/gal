package main

import (
	_ "embed"
	"fmt"
)

// loading.json is a byte-for-byte copy of question 008's rules. A test compares the two.
//
//go:embed loading.json
var loadingJSON []byte

const loadingSHA256 = "c604f3792bdef9370ed31a784ae1a4de3b12f7630e76452170433a48d04e0ac7"

// Loads is question 008's rule for one client: which instruction files reach it. The study started six clients and observed them.
type Loads struct {
	Agent   string `json:"agent"`
	Name    string `json:"name"`
	Version string `json:"version"`
	// Observed is the point at which the study read what the client had loaded.
	Observed string   `json:"observed"`
	Files    []string `json:"files"`
	Pick     string   `json:"pick"`
	Folders  string   `json:"folders"`
	Order    string   `json:"order"`
	// Bytes is the total after which the client cuts, or nil when the study saw no limit. CutSeenAt is a size at which it saw a cut it did not measure.
	Bytes     *int    `json:"bytes"`
	CutSeenAt *int    `json:"cut_seen_at"`
	OnlyIf    *string `json:"only_if"`
}

// Loading is question 008's table.
type Loading struct {
	ObservedOn string  `json:"observed_on"`
	Note       string  `json:"note"`
	Clients    []Loads `json:"clients"`
}

func loadLoading(raw []byte) (Loading, error) {
	return decodeStudyFile[Loading]("loading.json", raw, loadingSHA256)
}

// addLoading puts question 008's rule on the agents it observed. The others keep none: the study did not start them.
func addLoading(agents []Agent, loading Loading) error {
	for c := range loading.Clients {
		client, found := &loading.Clients[c], false
		for i := range agents {
			if agents[i].ID == client.Agent {
				agents[i].Loads, found = client, true
			}
		}
		if !found {
			return fmt.Errorf("question 008 observed %q, which question 001 does not list", client.Agent)
		}
	}
	return nil
}
