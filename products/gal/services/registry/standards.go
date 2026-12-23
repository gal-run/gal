package main

import _ "embed"

// standards.json is a byte-for-byte copy of question 005's table. A test compares the two.
//
//go:embed standards.json
var standardsJSON []byte

const standardsSHA256 = "7b0f3c26532eee4e0cc0df4ca1fef4d0cafdbee6a68c6917e955d976050745f0"

// Specification is one of the 17 that question 005 read. Agents is how many of 27 support it.
type Specification struct {
	ID      string `json:"id"`
	Name    string `json:"name"`
	Steward string `json:"steward"`
	Status  string `json:"status"`
	Agents  int    `json:"agents"`
}

// Defined says that a specification defines a kind or a part of it; Detail says which part. Agents is 0 for what only a draft defines.
type Defined struct {
	ID        string `json:"id"`
	Agents    int    `json:"agents"`
	DraftOnly bool   `json:"draft_only"`
	Detail    string `json:"detail"`
}

// Standardized is one kind of configuration, or one requirement of a control, and what defines it.
type Standardized struct {
	ID         string    `json:"id"`
	DefinedBy  []Defined `json:"defined_by"`
	LeftOpenBy []string  `json:"left_open_by"`
}

// Standards is question 005's table.
type Standards struct {
	SpecificationsRead string          `json:"specifications_read"`
	Note               string          `json:"note"`
	Specifications     []Specification `json:"specifications"`
	Items              []Standardized  `json:"items"`
}

// Standard is a specification that defines a kind or a part of it, by name.
type Standard struct {
	Name    string `json:"name"`
	Agents  int    `json:"agents"`
	Defines string `json:"defines"`
}

// of gives the specifications that define a kind, in the table's order: the most supported first.
func (s Standards) of(kind string) []Standard {
	found := []Standard{}
	for _, item := range s.Items {
		if item.ID != kind {
			continue
		}
		for _, d := range item.DefinedBy {
			for _, spec := range s.Specifications {
				if spec.ID == d.ID {
					found = append(found, Standard{Name: spec.Name, Agents: d.Agents, Defines: d.Detail})
				}
			}
		}
	}
	return found
}

func loadStandards(raw []byte) (Standards, error) {
	return decodeStudyFile[Standards]("standards.json", raw, standardsSHA256)
}
