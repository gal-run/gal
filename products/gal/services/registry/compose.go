package main

import (
	_ "embed"
	"fmt"
	"slices"
)

// compose.json is a byte-for-byte copy of question 003's table. A test compares the two.
//
//go:embed compose.json
var composeJSON []byte

const composeSHA256 = "ef93fdff2422aaca5413c481da402e2c22b8a10b06adf2f2e40c4f05e5c220ac"

// Code is one way of combining items that question 003 found. Law and Holds are nil where the study gives none: Holds says whether a control
// survives an item someone else adds ("yes", "no", or "top scope" when only the highest scope that sets it is safe).
type Code struct {
	Code  string  `json:"code"`
	Law   *string `json:"law"`
	Holds *string `json:"holds"`
}

// Dimension is one of the study's eight questions about items that apply at the same time, with the kinds of part it concerns.
type Dimension struct {
	ID    string   `json:"id"`
	Kinds []string `json:"kinds"`
	Codes []Code   `json:"codes"`
}

// Combining is what one agent's documentation says, per dimension.
type Combining struct {
	ID    string `json:"id"`
	Name  string `json:"name"`
	Rules map[string]struct {
		Code   string  `json:"code"`
		Detail *string `json:"detail"`
		Stated *string `json:"stated"`
	} `json:"rules"`
	NotDocumented []string `json:"not_documented"`
	Without       []string `json:"without"`
}

// Compose is question 003's table.
type Compose struct {
	DocumentationRead string      `json:"documentation_read"`
	Note              string      `json:"note"`
	Dimensions        []Dimension `json:"dimensions"`
	Agents            []Combining `json:"agents"`
}

// Rule is one agent's documented way of combining the items of one dimension. Detail is the study's own note, and Stated
// is set when the documentation states the rule for one part only.
type Rule struct {
	Dimension string `json:"dimension"`
	Code
	Detail *string `json:"detail"`
	Stated *string `json:"stated"`
}

func loadCompose(raw []byte) (Compose, error) {
	var c Compose
	err := decodeStudyFile("compose.json", raw, composeSHA256, &c)
	return c, err
}

// addRules puts question 003's rules on question 001's agents, in the study's order of dimensions.
func addRules(agents []Agent, compose Compose) error {
	for i := range agents {
		a := &agents[i]
		at := slices.IndexFunc(compose.Agents, func(c Combining) bool { return c.ID == a.ID })
		if at < 0 {
			return fmt.Errorf("question 003 has no agent %q", a.ID)
		}
		stated := compose.Agents[at]
		a.Rules, a.RulesNotDocumented = []Rule{}, stated.NotDocumented
		for _, d := range compose.Dimensions {
			said, ok := stated.Rules[d.ID]
			if !ok {
				continue
			}
			code := slices.IndexFunc(d.Codes, func(c Code) bool { return c.Code == said.Code })
			if code < 0 {
				return fmt.Errorf("%s: question 003 does not describe %s %q", a.ID, d.ID, said.Code)
			}
			a.Rules = append(a.Rules, Rule{Dimension: d.ID, Code: d.Codes[code], Detail: said.Detail, Stated: said.Stated})
		}
	}
	return nil
}
