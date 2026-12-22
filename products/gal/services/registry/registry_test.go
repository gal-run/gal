package main

import (
	"bytes"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"os"
	"reflect"
	"testing"
)

func get(t *testing.T, method, path string, into any) int {
	t.Helper()
	h, err := newHandler()
	if err != nil {
		t.Fatal(err)
	}
	w := httptest.NewRecorder()
	h.ServeHTTP(w, httptest.NewRequest(method, path, nil))
	if into != nil {
		if err := json.Unmarshal(w.Body.Bytes(), into); err != nil {
			t.Fatalf("%s: %v", path, err)
		}
	}
	return w.Code
}

func TestRegistryIsTheStudysOwnFile(t *testing.T) {
	study, err := os.ReadFile("../../../../research/agent-configuration/001-what-is-it-called/data/registry-20261210.json")
	if err != nil {
		t.Fatal(err)
	}
	if !bytes.Equal(study, registryJSON) {
		t.Fatal("registry.json differs from the study's file")
	}
	if _, err := loadAgents(append(bytes.Clone(study), ' ')); err == nil {
		t.Fatal("a changed registry was accepted")
	}
}

func TestPartsIsTheStudysOwnTable(t *testing.T) {
	study, err := os.ReadFile("../../../../research/agent-configuration/002-what-are-the-parts/data/parts-20261213.json")
	if err != nil {
		t.Fatal(err)
	}
	if !bytes.Equal(study, partsJSON) {
		t.Fatal("parts.json differs from the study's table")
	}
	if _, err := loadParts(append(bytes.Clone(study), ' ')); err == nil {
		t.Fatal("a changed table was accepted")
	}
	var p Parts
	if code := get(t, "GET", "/v1/parts", &p); code != http.StatusOK || len(p.Kinds) != 19 || len(p.Files) != 77 {
		t.Fatalf("%d: %d kinds, %d files", code, len(p.Kinds), len(p.Files))
	}
}

func TestEachSectionCarriesItsEffectAndTrigger(t *testing.T) {
	var g Grouped
	get(t, "GET", "/v1/configurations/sample", &g)
	got := map[string][]string{}
	for _, group := range g.Groups {
		for _, s := range group.Sections {
			got[s.Kind] = append(append([]string{}, s.Effects...), s.Trigger)
		}
	}
	want := map[string][]string{
		"instructions": {"text for the model", "always"},
		"commands":     {"text for the model", "by the user"},
		"hooks":        {"text for the model", "a decision on an action", "at an event"},
		"settings":     {"a value with precedence", "always"},
		"subagents":    {"a further loop", "by the model"},
	}
	if !reflect.DeepEqual(got, want) {
		t.Fatalf("got %v, want %v", got, want)
	}
}

func TestAgentsCarryTheStudysCounts(t *testing.T) {
	var a Agents
	if code := get(t, "GET", "/v1/agents", &a); code != http.StatusOK {
		t.Fatal(code)
	}
	if got := [4]int{len(a.Agents), a.Files, a.Guidance, a.Controls}; got != [4]int{27, 54, 28, 26} {
		t.Fatalf("agents, files, guidance, controls = %v", got)
	}
	if f := a.Agents[0].Files; a.Agents[0].Name != "Claude Code" || f[0].Path != "CLAUDE.md" || f[0].Half != "guidance" || f[1].Half != "controls" {
		t.Fatalf("%+v", a.Agents[0])
	}
}

func TestEachKindIsUnderTheHalfTheStudyGivesIt(t *testing.T) {
	var g Grouped
	if code := get(t, "GET", "/v1/configurations/sample", &g); code != http.StatusOK {
		t.Fatal(code)
	}
	got := map[string][]string{}
	for _, group := range g.Groups {
		for _, s := range group.Sections {
			got[group.Title] = append(got[group.Title], s.Kind)
		}
	}
	want := map[string][]string{"Guidance": {"instructions", "commands"}, "Controls": {"hooks", "settings"}, "Neither half": {"subagents"}}
	if !reflect.DeepEqual(got, want) {
		t.Fatalf("got %v, want %v", got, want)
	}
}

func TestAKindTheStudyDoesNotCodeIsRefused(t *testing.T) {
	if _, err := group(Configuration{Sections: []Section{{Kind: "plugins"}}}, Parts{}); err == nil {
		t.Fatal("plugins got a half")
	}
	if _, err := group(Configuration{Sections: []Section{{Kind: "hooks"}}}, Parts{}); err == nil {
		t.Fatal("a kind missing from question 002's table was accepted")
	}
}

func TestOnlyReadsAreServed(t *testing.T) {
	for _, c := range []struct {
		method, path string
		code         int
	}{{"GET", "/healthz", 200}, {"POST", "/v1/agents", 405}, {"DELETE", "/v1/configurations/sample", 405}, {"GET", "/v1/configurations/other", 404}, {"GET", "/", 404}} {
		if code := get(t, c.method, c.path, nil); code != c.code {
			t.Errorf("%s %s = %d, want %d", c.method, c.path, code, c.code)
		}
	}
}
