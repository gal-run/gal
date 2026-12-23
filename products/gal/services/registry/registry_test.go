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

func TestAgentsCarryTheirPartsUnderTheirOwnNames(t *testing.T) {
	var a Agents
	get(t, "GET", "/v1/agents", &a)
	if a.Kinds != 19 || a.PartsRead != "2026-12-13" {
		t.Fatalf("%d kinds, read %s", a.Kinds, a.PartsRead)
	}
	total, count, called := 0, map[string]int{}, map[string]Part{}
	for _, agent := range a.Agents {
		if n := len(agent.Parts) + len(agent.BuiltIn) + len(agent.NotFound); n != 19 {
			t.Errorf("%s: %d of 19 kinds accounted for", agent.Name, n)
		}
		total += len(agent.Parts)
		count[agent.ID] = len(agent.Parts)
		for _, p := range agent.Parts {
			called[agent.ID+" "+p.Kind] = p
		}
	}
	// Section 2.1 of the study: 393 pairs coded yes, 18 kinds in Claude Code, and the fewest, 5, in mini-swe-agent.
	if total != 393 || count["claude-code"] != 18 || count["mini-swe-agent"] != 5 {
		t.Fatalf("%d parts, Claude Code %d, mini-swe-agent %d", total, count["claude-code"], count["mini-swe-agent"])
	}
	want := Part{Kind: "hook", Name: "hooks", Effects: []string{"text for the model", "a decision on an action"}, Trigger: "at an event"}
	if got := called["claude-code hook"]; !reflect.DeepEqual(got, want) {
		t.Fatalf("got %+v, want %+v", got, want)
	}
	if got := called["amp hook"].Name; got != "plugin event handlers" {
		t.Fatalf("Amp calls its hooks %q", got)
	}
	if err := addParts([]Agent{{ID: "other"}}, Parts{}); err == nil {
		t.Fatal("an agent missing from question 002's table was accepted")
	}
}

func TestComposeIsTheStudysOwnTable(t *testing.T) {
	study, err := os.ReadFile("../../../../research/agent-configuration/003-how-do-the-parts-compose/data/compose-20261214.json")
	if err != nil {
		t.Fatal(err)
	}
	if !bytes.Equal(study, composeJSON) {
		t.Fatal("compose.json differs from the study's table")
	}
	if _, err := loadCompose(append(bytes.Clone(study), ' ')); err == nil {
		t.Fatal("a changed table was accepted")
	}
	var c Compose
	if code := get(t, "GET", "/v1/compose", &c); code != http.StatusOK || len(c.Dimensions) != 8 || len(c.Agents) != 27 {
		t.Fatalf("%d: %d dimensions, %d agents", code, len(c.Dimensions), len(c.Agents))
	}
}

func TestAgentsCarryHowTheyCombineRules(t *testing.T) {
	var a Agents
	get(t, "GET", "/v1/agents", &a)
	if a.RulesRead != "2026-12-14" {
		t.Fatalf("read %s", a.RulesRead)
	}
	count, stated, silent := map[string]int{}, 0, 0
	for _, agent := range a.Agents {
		stated += len(agent.Rules)
		silent += len(agent.RulesNotDocumented)
		for _, r := range agent.Rules {
			holds := "not said"
			if r.Holds != nil {
				holds = *r.Holds
			}
			count[r.Dimension+" "+holds]++
		}
	}
	// Sections 1 and 2 of the study: 153 documented rules; the strictest rule wins in 12 agents and an order decides in 5; lists merge in 11 and
	// are replaced in 4; any blocking hook blocks in 5.
	if stated != 153 || silent != 48 {
		t.Fatalf("%d rules, %d not documented", stated, silent)
	}
	want := map[string]int{"permission-conflict yes": 12, "permission-conflict no": 5, "list-merge yes": 11, "list-merge no": 4, "hook-combination yes": 5, "hook-combination no": 0}
	for key, n := range want {
		if count[key] != n {
			t.Errorf("%s: %d agents, the study says %d", key, count[key], n)
		}
	}
	if err := addRules([]Agent{{ID: "other"}}, Compose{}); err == nil {
		t.Fatal("an agent missing from question 003's table was accepted")
	}
}

func TestPortableIsTheStudysOwnTable(t *testing.T) {
	study, err := os.ReadFile("../../../../research/agent-configuration/004-what-is-portable/data/portable-20261214.json")
	if err != nil {
		t.Fatal(err)
	}
	if !bytes.Equal(study, portableJSON) {
		t.Fatal("portable.json differs from the study's table")
	}
	if _, err := loadPortable(append(bytes.Clone(study), ' ')); err == nil {
		t.Fatal("a changed table was accepted")
	}
	var p Portable
	if code := get(t, "GET", "/v1/portable", &p); code != http.StatusOK || len(p.Items) != 10 || len(p.Agents) != 27 {
		t.Fatalf("%d: %d items, %d agents", code, len(p.Items), len(p.Agents))
	}
}

func TestAgentsCarryWhatTheyTakeFromOthers(t *testing.T) {
	var a Agents
	get(t, "GET", "/v1/agents", &a)
	if a.TakesRead != "2026-12-14" {
		t.Fatalf("read %s", a.TakesRead)
	}
	count, total := map[string]int{}, 0
	for _, agent := range a.Agents {
		for _, taken := range agent.Takes {
			total++
			count[taken.Item+" "+taken.Code]++
			if taken.Code == "reads-with-limits" && taken.Detail == nil {
				t.Errorf("%s: a limit on %s that does not say what it is", agent.Name, taken.Name)
			}
		}
	}
	// Section 3.2 of the study: 26 agents read AGENTS.md, 5 of them with a limit; 15 of 25 read CLAUDE.md; 7 of 24 run Claude Code's hooks.
	want := map[string]int{"agents-md reads": 21, "agents-md reads-with-limits": 5, "claude-md reads": 7, "claude-md reads-with-limits": 8,
		"claude-md imports": 4, "hook-format reads": 3, "hook-format reads-with-limits": 4, "hook-format imports": 2, "hook-format not-documented": 15}
	for key, n := range want {
		if count[key] != n {
			t.Errorf("%s: %d agents, the study says %d", key, count[key], n)
		}
	}
	if total != 270 {
		t.Errorf("%d answers, the study has 270", total)
	}
	if err := addPortable([]Agent{{ID: "other"}}, Portable{}); err == nil {
		t.Fatal("an agent missing from question 004's table was accepted")
	}
	if err := addPortable([]Agent{{ID: "x"}}, Portable{Items: []PortableItem{{ID: "hooks"}}, Agents: []Taking{{ID: "x"}}}); err == nil {
		t.Fatal("an item with no answer was accepted")
	}
}

func TestStandardsAndReachAreTheStudiesOwnTables(t *testing.T) {
	for file, c := range map[string]struct {
		embedded []byte
		load     func([]byte) error
	}{
		"005-who-standardizes-what/data/standard-table-20261214.json": {standardsJSON, func(b []byte) error { _, err := loadStandards(b); return err }},
		"006-what-must-a-standard-guarantee/data/reach-20261214.json": {reachJSON, func(b []byte) error { _, err := loadReach(b); return err }},
		"008-behavioral-conformance/data/loading-20261215.json":       {loadingJSON, func(b []byte) error { _, err := loadLoading(b); return err }},
		"010-configuration-effectiveness/data/followed-20261215.json": {followedJSON, func(b []byte) error { _, err := loadFollowed(b); return err }},
	} {
		study, err := os.ReadFile("../../../../research/agent-configuration/" + file)
		if err != nil {
			t.Fatal(err)
		}
		if !bytes.Equal(study, c.embedded) {
			t.Errorf("the copy of %s differs from the study's table", file)
		}
		if c.load(append(bytes.Clone(study), ' ')) == nil {
			t.Errorf("a changed %s was accepted", file)
		}
	}
}

func TestOnlyTheClientsTheStudyStartedSayWhatReachesThem(t *testing.T) {
	var a Agents
	get(t, "GET", "/v1/agents", &a)
	started := map[string][]string{}
	for _, agent := range a.Agents {
		if agent.Loads != nil {
			started[agent.ID] = agent.Loads.Files
		}
	}
	// Section M40 of the study: six clients, and Claude Code was not one of them.
	want := map[string][]string{
		"openai-codex": {"AGENTS.override.md", "AGENTS.md"}, "pi": {"AGENTS.override.md", "AGENTS.md", "CLAUDE.md"}, "openhands": {"AGENTS.md", "CLAUDE.md"},
		"kimi-code-cli": {"AGENTS.md"}, "mistral-vibe": {"AGENTS.md"}, "gemini-cli": {"AGENTS.md"},
	}
	if !reflect.DeepEqual(started, want) || a.LoadsObserved != "2026-12-15" {
		t.Fatalf("got %v on %s, want %v", started, a.LoadsObserved, want)
	}
	if addLoading([]Agent{{ID: "other"}}, Loading{Clients: []Loads{{Agent: "codex"}}}) == nil {
		t.Fatal("a client question 001 does not list was accepted")
	}
}

func TestOnlyTheMeasuredAgentSaysWhichFileItFollowed(t *testing.T) {
	var a Agents
	get(t, "GET", "/v1/agents", &a)
	for _, agent := range a.Agents {
		if (agent.Followed != nil) != (agent.ID == "openai-codex") {
			t.Errorf("%s: %+v", agent.ID, agent.Followed)
		}
	}
	var f Followed
	get(t, "GET", "/v1/followed", &f)
	// M44, M45 and M46 of the study.
	want := [5]Count{{171, 171}, {86, 86}, {40, 86}, {13, 31}, {13, 31}}
	if got := [5]Count{f.CloserFile, f.WrittenDown, f.NotWritten, f.InASkillDescription, f.WithoutThatSkill}; got != want || f.Client != "Codex CLI 0.177.4" {
		t.Fatalf("got %v for %s, want %v", got, f.Client, want)
	}
	if addFollowed([]Agent{{ID: "other"}}, &f) == nil {
		t.Fatal("an agent question 001 does not list was accepted")
	}
}

func TestADraftIsNotServedAsSupported(t *testing.T) {
	var s Standards
	if code := get(t, "GET", "/v1/standards", &s); code != http.StatusOK || len(s.Specifications) != 17 || len(s.Items) != 23 {
		t.Fatalf("%d: %d specifications, %d items", code, len(s.Specifications), len(s.Items))
	}
	most := map[string]int{}
	for _, item := range s.Items {
		for _, d := range item.DefinedBy {
			most[item.ID] = max(most[item.ID], d.Agents)
			if d.DraftOnly && d.Agents != 0 {
				t.Errorf("%s: %s is a draft and has %d agents", item.ID, d.ID, d.Agents)
			}
		}
	}
	// Section 3.2 of the study: what the model reads is standardized and adopted, the rules of a control are only proposed.
	for kind, n := range map[string]int{"instruction-file": 26, "skill": 26, "mcp-server": 26, "hook": 0, "settings-file": 0, "managed-policy": 0} {
		if most[kind] != n {
			t.Errorf("%s: %d agents, the study says %d", kind, most[kind], n)
		}
	}
}

func TestEachSectionSaysWhichStandardDefinesIt(t *testing.T) {
	var g Grouped
	get(t, "GET", "/v1/configurations/sample", &g)
	got := map[string]int{}
	for _, group := range g.Groups {
		for _, s := range group.Sections {
			got[s.Kind] = -1
			for _, standard := range s.Standards {
				got[s.Kind] = max(got[s.Kind], standard.Agents)
			}
		}
	}
	want := map[string]int{"instructions": 26, "commands": 26, "hooks": 0, "settings": 0, "subagents": 19}
	if !reflect.DeepEqual(got, want) {
		t.Fatalf("got %v, want %v", got, want)
	}
}

func TestAgentsSayHowFarARuleReaches(t *testing.T) {
	var a Agents
	get(t, "GET", "/v1/agents", &a)
	count := map[string]int{}
	for _, agent := range a.Agents {
		for dimension, said := range agent.Reach {
			count[dimension+" "+said.Code]++
		}
	}
	// Section 3.1 of the study: 7 agents' rules reach some shell commands; 21 document a sandbox for files, on by default in 4.
	want := map[string]int{"rules-reach-shell some": 7, "sandbox-files default": 4, "sandbox-files available": 17, "sandbox-network default": 3, "sandbox-network available": 13, "outside-named names": 22}
	for key, n := range want {
		if count[key] != n {
			t.Errorf("%s: %d agents, the study says %d", key, count[key], n)
		}
	}
	if a.ReachRead != "2026-12-14" || addReach([]Agent{{ID: "other"}}, Reaches{}) == nil {
		t.Fatal("no reading date, or an agent missing from question 006's table was accepted")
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
	if _, err := group(Configuration{Sections: []Section{{Kind: "plugins"}}}, Parts{}, Standards{}); err == nil {
		t.Fatal("plugins got a half")
	}
	if _, err := group(Configuration{Sections: []Section{{Kind: "hooks"}}}, Parts{}, Standards{}); err == nil {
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
