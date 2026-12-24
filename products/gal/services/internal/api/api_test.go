package api

import (
	"net/http"
	"net/http/httptest"
	"os"
	"testing"
)

type kept struct{ folder Folder }

func (k kept) For(team string) kept { return kept{k.folder.For(team)} }

// Whoever writes a new handler gets the folder of one team and no other.
func TestAHandlerGetsOnlyTheFolderOfTheTeam(t *testing.T) {
	all := Folder("/data")
	for _, c := range []struct {
		token, team string
		named       bool
		code        int
		folder      Folder
	}{
		{"x", "", false, 200, "/data"}, {"x", "o42", true, 200, "/data/@o42"}, {"x", "u7", true, 200, "/data/@u7"},
		// A team that was named and is none must not become everybody's.
		{"x", "", true, 400, ""}, {"x", "../@o43", true, 400, ""}, {"x", "42", true, 400, ""}, {"x", "o42/..", true, 400, ""}, {"y", "o42", true, 401, ""},
	} {
		var got Folder
		handler := Allowed("x", kept{all}, func(k kept, _ http.ResponseWriter, _ *http.Request) { got = k.folder })
		r := httptest.NewRequest("GET", "/", nil)
		r.Header.Set("Authorization", "Bearer "+c.token)
		if c.named {
			r.Header.Set(Team, c.team)
		}
		w := httptest.NewRecorder()
		handler.ServeHTTP(w, r)
		if w.Code != c.code || got != c.folder {
			t.Errorf("%+v: %d %q", c, w.Code, got)
		}
	}
}

func TestNoProjectIsCalledLikeATeamsFolder(t *testing.T) {
	folder := Folder(t.TempDir())
	if ValidID.MatchString("@o42") {
		t.Error("a project could be the folder of a team")
	}
	if all, err := folder.For("o42").Entries(); err != nil || len(all) != 0 {
		t.Errorf("a team that sent nothing: %v %v", all, err)
	}
	if err := folder.For("o42").Write(folder.For("o42").Path("a.json"), nil); err != nil {
		t.Fatal(err)
	}
	if _, err := os.Stat(folder.Path("@o42", "a.json")); err != nil {
		t.Error(err)
	}
}
