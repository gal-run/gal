package api

import (
	"bytes"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"io/fs"
	"log"
	"net/http"
	"os"
	"path/filepath"
	"slices"
	"time"
)

// Shelves are the folders of a service, each under its name.
type Shelves map[string]Folder

// For is what one team has in them.
func (s Shelves) For(team string) Shelves {
	its := Shelves{}
	for name, folder := range s {
		its[name] = folder.For(team)
	}
	return its
}

// Everything lets a team take along what a service keeps for it, and have it deleted. around does the deleting when its time has come: a service that brings
// things by itself, or changes a file that it has read before, has to see to it that nothing comes back.
func Everything(mux *http.ServeMux, token string, all Shelves, around func(r *http.Request, clear func() error) error) {
	mux.Handle("GET /v1/everything", Allowed(token, all, Shelves.give))
	mux.Handle("DELETE /v1/everything", Allowed(token, all, func(its Shelves, w http.ResponseWriter, r *http.Request) {
		if !ofATeam(w, r) {
			return
		}
		if err := around(r, its.clear); err != nil {
			Fail(w, err)
			return
		}
		w.WriteHeader(http.StatusNoContent)
	}))
}

// AtOnce is for a service that has nothing to wait for.
func AtOnce(_ *http.Request, clear func() error) error { return clear() }

// ofATeam refuses a request that doesn't say whose it is: without a team, all teams would be meant. What it asks for may take longer than other things.
func ofATeam(w http.ResponseWriter, r *http.Request) bool {
	if r.Header.Get(Team) == "" {
		Send(w, http.StatusBadRequest, Problem{"say whose"})
		return false
	}
	http.NewResponseController(w).SetWriteDeadline(time.Now().Add(time.Minute))
	return true
}

func (s Shelves) clear() (err error) {
	for _, folder := range s {
		err = errors.Join(err, os.RemoveAll(string(folder)))
	}
	return err
}

// give sends what the service keeps, file by file under its name: all of them can be more than fits into memory.
func (s Shelves) give(w http.ResponseWriter, r *http.Request) {
	if !ofATeam(w, r) {
		return
	}
	w.Header().Set("Content-Type", "application/json")
	before := "{"
	for shelf, folder := range s {
		// Nothing was ever sent.
		if _, err := os.Stat(string(folder)); errors.Is(err, fs.ErrNotExist) {
			continue
		}
		err := fs.WalkDir(os.DirFS(string(folder)), ".", func(path string, entry fs.DirEntry, err error) error {
			if err != nil || entry.IsDir() {
				return err
			}
			if half, _ := filepath.Match(unfinished, entry.Name()); half {
				return nil
			}
			raw, err := os.ReadFile(folder.Path(path))
			if err != nil {
				return err
			}
			if !json.Valid(raw) {
				// A project's file begins with its line for the list, which says nothing that the last one doesn't.
				lines := bytes.Split(bytes.TrimSpace(raw), []byte("\n"))
				if last := lines[len(lines)-1]; !slices.ContainsFunc(lines, func(line []byte) bool { return !json.Valid(line) }) {
					raw = last
				} else {
					// It is damaged, and still theirs.
					raw, _ = json.Marshal(string(raw))
				}
			}
			name, _ := json.Marshal(shelf + "/" + path)
			_, err = fmt.Fprintf(w, "%s%s:%s", before, name, raw)
			before = ","
			return err
		})
		if err != nil {
			log.Print(err)
			// Half of it must not look like all of it.
			panic(http.ErrAbortHandler)
		}
	}
	if before == "{" {
		io.WriteString(w, before)
	}
	io.WriteString(w, "}")
}
