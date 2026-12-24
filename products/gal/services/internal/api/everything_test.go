package api

import (
	"encoding/json"
	"errors"
	"net/http"
	"net/http/httptest"
	"os"
	"testing"
)

func TestATeamTakesAllOfItsOwnAlongAndNothingElse(t *testing.T) {
	projects, computers := Folder(t.TempDir()), Folder(t.TempDir())
	put := func(f Folder, path, text string) {
		t.Helper()
		if err := f.Write(f.Path(path), []byte(text)); err != nil {
			t.Fatal(err)
		}
	}
	put(projects, "@o42/shop.json", "{\"line\":1}\n{\"whole\":1}\n")
	put(projects, "@o42/deep/a.json", "{\n\"a\": 1\n}\n")
	put(projects, "@o42/broken.json", "{\"half")
	put(projects, "@o42/.new-1", "{\"unfinished\":1}")
	put(projects, "@o43/other.json", "{\"theirs\":1}")
	put(projects, "alone.json", "{\"nobodys\":1}")
	put(computers, "@o42/tower.json", "{\"tower\":1}")
	mux, refuses := http.NewServeMux(), errors.New("not yet")
	Everything(mux, "word", Shelves{"projects": projects, "computers": computers}, func(_ *http.Request, clear func() error) error { return errors.Join(refuses, clear()) })
	ask := func(method, team, word string) (int, map[string]any) {
		r := httptest.NewRequest(method, "/v1/everything", nil)
		r.Header.Set("Authorization", "Bearer "+word)
		if team != "" {
			r.Header.Set(Team, team)
		}
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		var all map[string]any
		if err := json.Unmarshal(w.Body.Bytes(), &all); err != nil && w.Code == 200 {
			t.Fatalf("%v: %s", err, w.Body)
		}
		return w.Code, all
	}
	code, all := ask("GET", "o42", "word")
	raw, _ := json.Marshal(all)
	if want := `{"computers/tower.json":{"tower":1},"projects/broken.json":"{\"half","projects/deep/a.json":{"a":1},"projects/shop.json":{"whole":1}}`; code != 200 || string(raw) != want {
		t.Errorf("%d %s", code, raw)
	}
	if code, all := ask("GET", "o44", "word"); code != 200 || len(all) != 0 {
		t.Errorf("%d %v", code, all)
	}
	// Without a team all of them would be meant. That is refused, and so is a wrong word.
	for _, method := range []string{"GET", "DELETE"} {
		if code, _ := ask(method, "", "word"); code != 400 {
			t.Errorf("%s of nobody: %d", method, code)
		}
		if code, _ := ask(method, "o42", "x"); code != 401 {
			t.Errorf("%s with a wrong word: %d", method, code)
		}
	}
	if _, err := os.Stat(projects.Path("@o42/shop.json")); err != nil {
		t.Error("something is gone already")
	}
	if code, _ := ask("DELETE", "o42", "word"); code != 500 {
		t.Errorf("it said that all is gone: %d", code)
	}
	refuses = nil
	if code, _ := ask("DELETE", "o42", "word"); code != 204 {
		t.Error(code)
	}
	if code, all := ask("GET", "o42", "word"); code != 200 || len(all) != 0 {
		t.Errorf("left: %d %v", code, all)
	}
	for _, path := range []string{"@o43/other.json", "alone.json"} {
		if _, err := os.Stat(projects.Path(path)); err != nil {
			t.Error(err)
		}
	}
}
