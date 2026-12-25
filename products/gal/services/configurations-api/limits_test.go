package main

import (
	"errors"
	"net/http/httptest"
	"os"
	"strings"
	"testing"
	"time"

	"github.com/gal-run/gal/products/gal/services/internal/api"
)

func TestAFullOrSlowTeamIsNobodyElsesProblem(t *testing.T) {
	store, computers := Store{api.Folder(t.TempDir()), &api.Lanes{}}, Computers{api.Folder(t.TempDir()), 7, time.Now}
	h, err := newHandler(store, computers, "")
	if err != nil {
		t.Fatal(err)
	}
	put := func(team, path, body string) (int, string) {
		r, w := httptest.NewRequest("PUT", "http://localhost/v1/"+path, strings.NewReader(body)), httptest.NewRecorder()
		r.Header.Set(api.Team, team)
		h.ServeHTTP(w, r)
		return w.Code, w.Body.String()
	}
	const computer = `{"schema":1,"computer":"attic","name":"Acme","number":7,"until":"2027-03-01","agents":["Claude Code"],"without":[]}`
	for path, of := range map[string]struct {
		folder api.Folder
		body   string
	}{"projects/shop": {store.folder, report}, "computers/a": {computers.folder, computer}} {
		full := of.folder.For("o1")
		if err := errors.Join(os.MkdirAll(string(full), 0o700), os.WriteFile(full.Path("rest"), nil, 0o600), os.Truncate(full.Path("rest"), 64<<20)); err != nil {
			t.Fatal(err)
		}
		if code, said := put("o1", path, of.body); code != 413 || !strings.Contains(said, "64 MB") {
			t.Errorf("%s of a team that is full: %d %s", path, code, said)
		}
		if code, said := put("o2", path, of.body); code != 204 {
			t.Errorf("%s of another team: %d %s", path, code, said)
		}
	}
	store.lanes.Of(string(store.For("o1").folder)).Lock() // a write of this team that takes long
	done := make(chan int, 1)
	go func() {
		code, _ := put("o2", "projects/shop", report)
		done <- code
	}()
	select {
	case code := <-done:
		if code != 204 {
			t.Error("another team:", code)
		}
	case <-time.After(5 * time.Second):
		t.Fatal("one team waits for another")
	}
}
