package api

import (
	"errors"
	"fmt"
	"io/fs"
	"net/http"
	"os"
	"path/filepath"
	"strings"
	"sync"
	"time"
)

// What one team may use of a service, so that it can neither fill it nor keep the others waiting. A service without teams is somebody's own: there only
// Largest counts.
const (
	// mostOfATeam is what a team may keep in one folder of a service. Teams that write at the same moment as themselves can end a little above it.
	mostOfATeam = 64 << 20
	// mostOfAFile is what one project may keep: its file is read as a whole. It has room for the changes of some of the largest reports.
	mostOfAFile = 8 << 20
	// smallest is what a file counts at least.
	smallest = 4 << 10
	// together is how many requests of one kind a team has at once, and patience how long one more waits.
	together = 4
	patience = 3 * time.Second
)

// Full is why nothing more is kept. Whoever asked hears it.
type Full string

func (f Full) Error() string { return string(f) }

// Keep writes what a team sends, if there is room for it. What a service writes down for itself doesn't come here: it must not fail because a team is full.
func (f Folder) Keep(path string, raw []byte) error {
	if err := f.room(path, int64(len(raw))); err != nil {
		return err
	}
	return f.Write(path, raw)
}

// room refuses what would be more than a team may keep. What gets no larger can always be written.
func (f Folder) room(path string, size int64) error {
	if !strings.HasPrefix(filepath.Base(string(f)), "@") {
		return nil
	}
	if before, err := os.Stat(path); err == nil && size <= before.Size() {
		return nil
	}
	if size > mostOfAFile {
		return Full(fmt.Sprintf("this project has a longer history than fits here (%d MB): an owner can take everything along and delete it on the Team page", mostOfAFile>>20))
	}
	total := max(size, smallest)
	err := filepath.WalkDir(string(f), func(at string, entry fs.DirEntry, err error) error {
		if err != nil || entry.IsDir() || at == path {
			return gone(err)
		}
		info, err := entry.Info()
		if err != nil {
			return gone(err)
		}
		total += max(info.Size(), smallest)
		return nil
	})
	if err == nil && total > mostOfATeam {
		return Full(fmt.Sprintf("your team keeps as much here as it can (%d MB): an owner can take everything along and delete it on the Team page", mostOfATeam>>20))
	}
	return err
}

// gone is no error: nothing was sent yet, or another write has just put its file in place.
func gone(err error) error {
	if errors.Is(err, fs.ErrNotExist) {
		return nil
	}
	return err
}

// Lanes has a lock for each team, or for its folder, so that nobody waits for another team.
type Lanes struct{ all sync.Map }

// Of is the lock of one of them.
func (l *Lanes) Of(name string) *sync.RWMutex {
	one, _ := l.all.LoadOrStore(name, &sync.RWMutex{})
	return one.(*sync.RWMutex)
}

// kind keeps apart what one team asks for. Whoever has only a key that sends must not hold up those who read or delete, nor what comes from GitHub.
type kind struct {
	team, from string
	sends      bool
}

// places has the requests of each kind that run now. One program is one service.
var places sync.Map

// enter waits for a place among the requests of this kind. Without one, leave is nil.
func enter(r *http.Request, team string) (leave func()) {
	if team == "" {
		return func() {}
	}
	one, _ := places.LoadOrStore(kind{team, Source(r), r.Method == http.MethodPut}, make(chan struct{}, together))
	at := one.(chan struct{})
	late := time.NewTimer(patience)
	defer late.Stop()
	select {
	case at <- struct{}{}:
		return func() { <-at }
	case <-late.C:
	case <-r.Context().Done():
	}
	return nil
}
