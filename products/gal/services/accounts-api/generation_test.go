package main

import (
	"encoding/json"
	"fmt"
	"io"
	"net/http/httptest"
	"strings"
	"testing"

	"github.com/gal-run/gal/products/gal/services/internal/hub"
)

func TestDeleteDuringSubmission(t *testing.T) {
	h := start(t, open)
	user, _ := h.enter(dana)
	reviewer, _ := h.enter(account{9, "Zoe"}, in(279942361, "gal-run", admin, "active"))
	var original struct{ ID string }
	request := h.ask("POST", "/auth/hub", submit, user)
	if request.Code != 200 || json.Unmarshal(request.Body.Bytes(), &original) != nil || original.ID == "" {
		t.Fatal(request.Code)
	}
	// Do not let the last part of the body arrive before deletion.
	body, rest := io.Pipe()
	defer body.Close()
	defer rest.Close()
	r := httptest.NewRequest("POST", "/auth/hub", body)
	for _, c := range user {
		if c.MaxAge >= 0 {
			r.AddCookie(c)
		}
	}
	done := make(chan int, 1)
	go func() {
		defer body.Close()
		w := httptest.NewRecorder()
		h.handler.ServeHTTP(w, r)
		done <- w.Code
	}()
	if _, err := io.WriteString(rest, submit[:10]); err != nil {
		t.Fatal(err)
	}
	if w := h.ask("DELETE", "/auth/everything", `{"name":"Dana"}`, user); w.Code != 204 {
		t.Fatal(w.Code)
	}
	if _, err := io.WriteString(rest, submit[10:]); err != nil {
		t.Fatal(err)
	}
	rest.Close()
	if code := <-done; code != 409 {
		t.Fatal("accepted delayed body", code)
	}
	var view struct {
		Generation string
		Items      []hubItem
	}
	w := h.ask("GET", "/auth/hub", "", user)
	if w.Code != 200 || json.Unmarshal(w.Body.Bytes(), &view) != nil || view.Generation == "" || view.Generation == "first" || len(view.Items) != 0 {
		t.Fatal("deleted proposal returned")
	}
	fresh := strings.Replace(submit, "first", view.Generation, 1)
	w = h.ask("POST", "/auth/hub", fresh, user)
	if w.Code != 200 || strings.Contains(w.Body.String(), original.ID) {
		t.Fatal("reused proposal identity")
	}
	old := fmt.Sprintf(`{"generation":"first","revision":%q,"team":"o279942361","person":"github:9","id":%q,"action":"accepted","reason":"Reviewed","conduct":true,"relevant":true}`, hub.Revision, original.ID)
	if h.ask("POST", "/auth/hub", old, reviewer).Code != 403 {
		t.Fatal("stale approval")
	}
}

func TestSupersededDoesNotHideOtherProposals(t *testing.T) {
	h := start(t, open)
	user, _ := h.enter(dana)
	reviewer, _ := h.enter(account{9, "Zoe"}, in(279942361, "gal-run", admin, "active"))
	if h.ask("POST", "/auth/hub", submit, user).Code != 200 {
		t.Fatal("submit")
	}
	previous := strings.Repeat("9", 40)
	if err := h.a.inbox(func(b *hub.Board) (bool, error) {
		historic := b.Items[0]
		historic.ID = strings.Repeat("1", 64)
		historic.Revision = previous
		historic.Evidence.Title = "Earlier guide"
		historic.Evidence.File = "products/gal/docs/earlier.md"
		historic.State = hub.Accepted
		historic.Reviewer = "earlier reviewer"
		historic.Conduct = true
		historic.Relevant = true
		b.Items = append(b.Items, historic)
		historic.State = hub.Pending
		historic.ID = strings.Repeat("2", 64)
		historic.Draft.Task = "task-retired"
		b.Items = append(b.Items, historic)
		return true, nil
	}); err != nil {
		t.Fatal(err)
	}
	var view struct{ Items []hubItem }
	w := h.ask("GET", "/auth/hub", "", reviewer)
	if w.Code != 200 || json.Unmarshal(w.Body.Bytes(), &view) != nil || len(view.Items) != 3 {
		t.Fatal("one old item blocked the inbox")
	}
	for _, item := range view.Items[:2] {
		if !item.Superseded || item.Revision != previous || item.Evidence.Title != "Earlier guide" || item.Plan != "" {
			t.Fatal("incorrect history")
		}
	}
	if current := view.Items[2]; current.Superseded || current.Revision != hub.Revision {
		t.Fatal("current hidden")
	}
}
