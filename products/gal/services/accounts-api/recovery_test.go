package main

import (
	"encoding/json"
	"strings"
	"testing"

	"github.com/gal-run/gal/products/gal/services/internal/api"
	"github.com/gal-run/gal/products/gal/services/internal/hub"
)

func TestRecoveryOfProposals(t *testing.T) {
	h := start(t, open)
	first, _ := h.enter(dana)
	other, _ := h.enter(account{8, "Noa"})
	memberOfTeam, _ := h.enter(account{9, "Lin"}, in(42, "Acme", member, "active"))
	err := h.a.inbox(func(b *hub.Board) (bool, error) {
		for _, a := range []hub.Actor{{Person: "github:7", Team: "u7"}, {Person: "github:8", Team: "u8"}} {
			p, err := b.Submit(a, hub.Draft{Task: "raptor-trust", Instruction: "Check the trust rule for " + a.Team, Example: "Try a rule.", Expected: "No change."})
			if err != nil {
				return false, err
			}
			if _, err := b.Decide(hub.Actor{Person: "reviewer-id", Team: "gal", Maintainer: true}, p.ID, hub.Accepted, "A clear example.", true, true); err != nil {
				return false, err
			}
		}
		return true, nil
	})
	if err != nil {
		t.Fatal(err)
	}
	if h.ask("GET", "/auth/everything", "", memberOfTeam).Code != 403 || h.ask("DELETE", "/auth/everything", `{"name":"Acme"}`, memberOfTeam).Code != 403 {
		t.Fatal("owner required")
	}
	before := h.ask("GET", "/auth/everything", "", first)
	var result struct {
		Hub []hub.Proposal `json:"hub"`
	}
	if before.Code != 200 || json.Unmarshal(before.Body.Bytes(), &result) != nil || len(result.Hub) != 1 ||
		result.Hub[0].Team != "u7" || result.Hub[0].State != hub.Accepted || strings.Contains(before.Body.String(), "reviewer-id") || strings.Contains(before.Body.String(), "for u8") {
		t.Fatal("incomplete or unscoped export")
	}
	if h.ask("DELETE", "/auth/everything", `{"name":"Dana"}`, first).Code != 204 {
		t.Fatal("delete")
	}
	h.a.lanes = &api.Lanes{}
	h.handler, err = newHandler(h.a)
	if err != nil {
		t.Fatal(err)
	}
	after := h.ask("GET", "/auth/everything", "", first)
	if after.Code != 200 || strings.Contains(after.Body.String(), `"hub"`) {
		t.Fatal("deleted proposal returned")
	}
	kept := h.ask("GET", "/auth/everything", "", other)
	if kept.Code != 200 || !strings.Contains(kept.Body.String(), "for u8") || strings.Contains(kept.Body.String(), "for u7") {
		t.Fatal("incorrect retention")
	}
	err = h.a.inbox(func(b *hub.Board) (bool, error) {
		if len(b.Items) != 1 || b.Items[0].Team != "u8" {
			t.Fatal("wrong stored records after reopening")
		}
		return false, nil
	})
	if err != nil {
		t.Fatal(err)
	}
}
