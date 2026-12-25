package api

import (
	"errors"
	"net/http"
	"net/http/httptest"
	"os"
	"strings"
	"sync"
	"testing"
	"testing/synctest"
	"time"
)

// sized makes a file that is this large and takes no room.
func sized(t *testing.T, path string, size int64) {
	t.Helper()
	if err := errors.Join(os.WriteFile(path, nil, 0o600), os.Truncate(path, size)); err != nil {
		t.Fatal(err)
	}
}

func full(err error) bool {
	var why Full
	return errors.As(err, &why)
}

func TestATeamKeepsOnlySoMuch(t *testing.T) {
	all := Folder(t.TempDir())
	one, other := all.For("o42"), all.For("u7")
	if err := errors.Join(one.Keep(one.Path("a.json"), []byte("{}")), other.Keep(other.Path("a.json"), []byte("{}"))); err != nil {
		t.Fatal(err)
	}
	sized(t, one.Path("b.json"), mostOfATeam-3*smallest)
	if err := one.Keep(one.Path("c.json"), []byte("{}")); err != nil {
		t.Error("there is room for this one:", err)
	}
	// Files in folders count too, and a small one as much as the disk gives it, so very many small ones end as well.
	if err := one.Keep(one.Path("d", "d.json"), []byte("{}")); err != nil {
		t.Error("this fills it exactly:", err)
	}
	if err := one.Keep(one.Path("e.json"), []byte("{}")); !full(err) {
		t.Errorf("more than a team may keep: %v", err)
	}
	if _, err := os.Stat(one.Path("e.json")); err == nil {
		t.Error("what was refused was kept")
	}
	// It kept more before there was a limit.
	sized(t, one.Path("b.json"), mostOfATeam)
	if err := one.Keep(one.Path("c.json"), []byte("[]")); err != nil {
		t.Error("a file that gets no larger can always be written:", err)
	}
	if err := one.Keep(one.Path("c.json"), []byte("[1]")); !full(err) {
		t.Errorf("one that gets larger can't: %v", err)
	}
	if err := other.Keep(other.Path("e.json"), []byte("{}")); err != nil {
		t.Error("another team has its own room:", err)
	}
	if err := all.Keep(all.Path("e.json"), []byte("{}")); err != nil {
		t.Error("without teams the computer is one's own:", err)
	}
}

func TestAFileOfATeamIsOnlySoLarge(t *testing.T) {
	all := Folder(t.TempDir())
	team, raw := all.For("o42"), make([]byte, mostOfAFile+1)
	if err := team.Keep(team.Path("a.json"), raw[1:]); err != nil {
		t.Error(err)
	}
	if err := team.Keep(team.Path("a.json"), raw); !full(err) {
		t.Errorf("larger than a file may be: %v", err)
	}
	if err := errors.Join(all.Keep(all.Path("a.json"), raw), team.Write(team.Path("a.json"), raw)); err != nil {
		t.Error("only what a team sends has a limit, not what a service writes down for itself:", err)
	}
}

func TestWhoeverIsRefusedHearsWhy(t *testing.T) {
	for _, c := range []struct {
		err  error
		code int
		says string
	}{
		{errors.Join(nil, Full("no more room")), 413, `{"error":"no more room"}`},
		{errors.New("open /data/@o42: no space"), 500, "the service can't do this now\n"},
	} {
		w := httptest.NewRecorder()
		Fail(w, c.err)
		if w.Code != c.code || w.Body.String() != c.says {
			t.Errorf("%v: %d %q", c.err, w.Code, w.Body)
		}
	}
}

func TestATeamCantKeepTheOthersWaiting(t *testing.T) {
	synctest.Test(t, func(t *testing.T) {
		goOn := make(chan struct{})
		handler := Allowed("x", kept{"/data"}, func(k kept, w http.ResponseWriter, r *http.Request) {
			if r.URL.Path == "/slow" {
				<-goOn
			}
			w.WriteHeader(204)
		})
		ask := func(team, path string, how ...string) *httptest.ResponseRecorder {
			r, w := httptest.NewRequest("PUT", path, nil), httptest.NewRecorder()
			r.Header.Set("Authorization", "Bearer x")
			for _, one := range how {
				if r.Header.Set(From, one); one != AtGitHub {
					r.Method = one
				}
			}
			if team != "" {
				r.Header.Set(Team, team)
			}
			handler.ServeHTTP(w, r)
			return w
		}
		var all sync.WaitGroup
		for range together {
			all.Go(func() { ask("o1", "/slow") })
		}
		synctest.Wait()
		began := time.Now()
		if w := ask("o2", "/"); w.Code != 204 || time.Since(began) != 0 {
			t.Errorf("another team waited %v: %d", time.Since(began), w.Code)
		}
		for _, how := range []string{"GET", "DELETE", AtGitHub} {
			if w := ask("o1", "/", how); w.Code != 204 || time.Since(began) != 0 {
				t.Errorf("%s waited %v for those who send: %d", how, time.Since(began), w.Code)
			}
		}
		w := ask("o1", "/")
		if w.Code != 429 || w.Header().Get("Retry-After") == "" || !strings.Contains(w.Body.String(), "at once") || time.Since(began) != patience {
			t.Errorf("one more after %v: %d %s", time.Since(began), w.Code, w.Body)
		}
		// Whoever waits gets the next place, and the one who was refused holds none.
		late := make(chan int)
		go func() { late <- ask("o1", "/").Code }()
		synctest.Wait()
		close(goOn)
		if code := <-late; code != 204 {
			t.Errorf("the next place: %d", code)
		}
		all.Wait()
	})
}

func TestEachTeamHasItsOwnLane(t *testing.T) {
	var lanes Lanes
	lanes.Of("o1").Lock()
	if !lanes.Of("o2").TryLock() {
		t.Error("one team's write holds another's up")
	}
	if lanes.Of("o1").TryLock() {
		t.Error("two writes of one team at once")
	}
}
