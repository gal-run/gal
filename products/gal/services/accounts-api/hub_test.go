package main

import (
	"encoding/json"
	"fmt"
	"net/http"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/gal-run/gal/products/gal/services/internal/api"
	"github.com/gal-run/gal/products/gal/services/internal/hub"
)

const submit = `{"generation":"first","revision":"6fe808686255ba77d53ac401cacb8b149856c0b0","source":"64e15297ab7a1c9c60e06bfb5cae13dd114d31a568e8dd9e1f856abf4649ce59","team":"u7","person":"github:7","action":"submit","draft":{"task":"provider-choice","instruction":"Check consent.","example":"A preview","expected":"Nothing sent"}}`

func TestHubScope(t *testing.T) {
	h := start(t, open)
	user, _ := h.enter(dana)
	other, _ := h.enter(account{8, "Noa"})
	org := in(279942361, "gal-run", admin, "active")
	reviewer, _ := h.enter(account{9, "Zoe"}, org)
	self, _ := h.enter(dana, org)
	member, _ := h.enter(account{10, "Eve"}, in(279942361, "gal-run", member, "active"))
	if h.ask("GET", "/auth/hub", "").Code != 401 || h.ask("POST", "/auth/hub", submit).Code != 401 {
		t.Fatal("requires a sign-in")
	}
	for _, bad := range []string{
		strings.Replace(submit, "provider-choice", "other", 1),
		strings.Replace(submit, "u7", "u8", 1),
		strings.Replace(submit, "first", "previous", 1),
		strings.Replace(submit, "64e15", "ab19a", 1),
		strings.Replace(submit, "6fe80", "11111", 1),
		strings.Replace(submit, "github:7", "github:8", 1),
		strings.Replace(submit, "{", `{"project":"other",`, 1),
		strings.Replace(submit, "{", `{"maintainer":true,`, 1),
		strings.Replace(submit, "{", `{"runner":"external",`, 1),
		submit + submit,
		submit + strings.Repeat(" ", 9000),
	} {
		if got := h.ask("POST", "/auth/hub", bad, user).Code; got != 400 && got != 409 {
			t.Fatal(got)
		}
	}
	if h.ask("POST", "/auth/hub", submit, user, [2]string{"Sec-Fetch-Site", "cross-site"}).Code != 403 {
		t.Fatal("foreign origin")
	}
	var receipt struct{ ID, State string }
	for range 2 {
		w := h.ask("POST", "/auth/hub", submit, user)
		if w.Code != 200 || json.Unmarshal(w.Body.Bytes(), &receipt) != nil || len(receipt.ID) != 64 || receipt.State != hub.Pending {
			t.Fatal(w.Code, w.Body)
		}
	}
	for _, who := range [][]*http.Cookie{other, member, self} {
		if w := h.ask("GET", "/auth/hub", "", who); w.Code != 200 || strings.Contains(w.Body.String(), receipt.ID) {
			t.Fatal("private draft")
		}
	}
	if w := h.ask("GET", "/auth/hub", "", reviewer); w.Code != 200 || strings.Count(w.Body.String(), receipt.ID) != 1 || strings.Contains(w.Body.String(), "github:7") || strings.Contains(w.Body.String(), `"plan"`) {
		t.Fatal(w.Code, w.Body)
	}
	decide := func(person string, conduct bool) string {
		return fmt.Sprintf(`{"generation":"first","revision":"6fe808686255ba77d53ac401cacb8b149856c0b0","team":"o279942361","person":"github:%s","id":%q,"action":"accepted","reason":"Consent is explicit.","conduct":%t,"relevant":true}`, person, receipt.ID, conduct)
	}
	if h.ask("POST", "/auth/hub", decide("10", true), member).Code != 403 || h.ask("POST", "/auth/hub", decide("7", true), self).Code != 403 || h.ask("POST", "/auth/hub", decide("9", false), reviewer).Code != 403 {
		t.Fatal("invalid approval")
	}
	// Two handlers and two in-process lock tables, on one volume.
	another := h
	another.a.lanes = &api.Lanes{}
	var err error
	another.handler, err = newHandler(another.a)
	if err != nil {
		t.Fatal(err)
	}
	second, _ := h.enter(account{11, "Ari"}, org)
	results := make(chan int, 2)
	go func() { results <- h.ask("POST", "/auth/hub", decide("9", true), reviewer).Code }()
	go func() { results <- another.ask("POST", "/auth/hub", decide("11", true), second).Code }()
	counts := map[int]int{}
	for range 2 {
		counts[<-results]++
	}
	if counts[200] != 1 || counts[409] != 1 {
		t.Fatal(counts)
	}
	if w := h.ask("GET", "/auth/hub", "", user); w.Code != 200 || !strings.Contains(w.Body.String(), "# Proposal "+receipt.ID) || strings.Contains(w.Body.String(), "reviewer") {
		t.Fatal(w.Code, w.Body)
	}
	if w := h.ask("GET", "/auth/everything", "", user); w.Code != 200 || !strings.Contains(w.Body.String(), receipt.ID) || strings.Contains(w.Body.String(), `"reviewer"`) {
		t.Fatal(w.Code, w.Body)
	}
	if w := h.ask("GET", "/auth/everything", "", reviewer); w.Code != 200 || strings.Contains(w.Body.String(), receipt.ID) {
		t.Fatal("export includes somebody else's proposal")
	}
	if w := h.ask("DELETE", "/auth/everything", `{"name":"Dana"}`, user); w.Code != 204 {
		t.Fatal(w.Code, w.Body)
	}
	if w := h.ask("GET", "/auth/hub", "", reviewer); w.Code != 200 || strings.Contains(w.Body.String(), receipt.ID) {
		t.Fatal("proposal left after deletion")
	}
}

func TestHubEligibility(t *testing.T) {
	if reviewer(Team{"o41", "gal-run", admin}) || reviewer(Team{"o279942361", "another", admin}) {
		t.Fatal("wrong organization")
	}
	list := filepath.Join(t.TempDir(), "teams")
	if err := os.WriteFile(list, []byte("u7\n"), 0600); err != nil {
		t.Fatal(err)
	}
	h := start(t, api.Invited{Open: true, File: list})
	user, _ := h.enter(dana)
	if w := h.ask("POST", "/auth/hub", submit, user); w.Code != 200 {
		t.Fatal(w.Code, w.Body)
	}
	if err := os.WriteFile(list, nil, 0600); err != nil {
		t.Fatal(err)
	}
	if h.ask("POST", "/auth/hub", submit, user).Code != 403 || h.ask("GET", "/auth/hub", "", user).Code != 403 {
		t.Fatal("closed invitation")
	}
}

func TestHubSources(t *testing.T) {
	for _, task := range hub.Tasks() {
		data, err := os.ReadFile(filepath.Join("../../../..", task.File))
		if err != nil || sum(string(data)) != task.Source {
			t.Fatal("review the new source before updating the task", task.ID, err)
		}
	}
}
