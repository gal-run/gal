package main

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"io/fs"
	"log"
	"net/http"
	"net/url"
	"os"
	"syscall"
	"time"

	"github.com/gal-run/gal/products/gal/services/internal/api"
)

// keeper is a service that keeps something for a team.
type keeper struct {
	name string
	at   *url.URL
}

// keepers are all of them. The one that reads at GitHub comes first: when all is deleted, it could bring the rest back.
func (a accounts) keepers() []keeper {
	return []keeper{{"repositories", a.repositories}, {"configurations", a.configurations}, {"enforcements", a.enforcements}, {"governance", a.governance}}
}

// all asks one of them for everything of a team, or to delete it. There is no answer if the service isn't part of this installation: nobody has said where it is,
// nothing listens where it usually does, and it has never kept anything beside this service. If it is only down now, that is a failure.
func (a accounts) all(ctx context.Context, method string, of keeper, team string) (io.ReadCloser, error) {
	r, err := http.NewRequestWithContext(ctx, method, of.at.JoinPath("/v1/everything").String(), nil)
	if err != nil {
		return nil, err
	}
	r.Header.Set("Authorization", "Bearer "+a.token)
	r.Header.Set(api.Team, team)
	answer, err := http.DefaultClient.Do(r)
	if of.name == "repositories" && a.mayLack != "" && errors.Is(err, syscall.ECONNREFUSED) {
		if _, never := os.Stat(a.mayLack); errors.Is(never, fs.ErrNotExist) {
			return nil, nil
		}
	}
	if err != nil {
		return nil, err
	}
	if answer.StatusCode/100 != 2 {
		answer.Body.Close()
		return nil, fmt.Errorf("the %s service answered %d", of.name, answer.StatusCode)
	}
	return answer.Body, nil
}

// everything is all that is kept for the team, in one file. It is for an owner: the list of its repositories has names that the pages show to nobody. It doesn't
// matter whether the team may use anything now: what is theirs stays theirs.
func (a accounts) everything(w http.ResponseWriter, r *http.Request, _ string, session Session) {
	if !owns(w, session) {
		return
	}
	ctx, stop := context.WithTimeout(r.Context(), time.Minute)
	defer stop()
	keys, err := a.people.Keys(session.Team)
	if err != nil {
		api.Fail(w, err)
		return
	}
	// All of them have to answer before anything is sent, so that a file that comes is whole.
	parts := map[string]io.ReadCloser{}
	for _, one := range a.keepers() {
		body, err := a.all(ctx, http.MethodGet, one, session.Team)
		if err != nil {
			log.Print(err)
			api.Send(w, http.StatusBadGateway, api.Problem{Error: "one of the services isn't answering, so the file wouldn't be whole: try again"})
			return
		}
		if body != nil {
			defer body.Close()
			parts[one.name] = body
		}
	}
	proposals, err := a.teamProposals(session.Team, false)
	if err != nil {
		api.Fail(w, err)
		return
	}
	data := map[string]any{"team": map[string]string{"id": session.Team, "name": session.team().Name}, "at": a.people.now().UTC().Truncate(time.Second), "keys": keys}
	if len(proposals) != 0 {
		data["hub"] = proposals
	}
	head, err := json.Marshal(data)
	if err != nil {
		api.Fail(w, err)
		return
	}
	http.NewResponseController(w).SetWriteDeadline(time.Now().Add(time.Minute))
	w.Header().Set("Content-Type", "application/json")
	w.Header().Set("Content-Disposition", `attachment; filename="gal-everything.json"`)
	w.Header().Set("Cache-Control", "private, no-store")
	_, err = w.Write(head[:len(head)-1])
	for _, one := range a.keepers() {
		if body := parts[one.name]; body != nil {
			_, said := fmt.Fprintf(w, ",%q:", one.name)
			_, sent := io.Copy(w, body)
			err = errors.Join(err, said, sent)
		}
	}
	if err != nil {
		log.Print(err)
		// Half of it must not look like all of it.
		panic(http.ErrAbortHandler)
	}
	io.WriteString(w, "}")
}

// remove deletes everything that is kept for the team. Whoever does it writes the name of the team, so nobody does it by mistake.
func (a accounts) remove(w http.ResponseWriter, r *http.Request, _ string, session Session) {
	if !owns(w, session) {
		return
	}
	var want struct {
		Name string `json:"name"`
	}
	if err := api.Read(w, r, &want); err != nil || want.Name != session.team().Name {
		api.Send(w, http.StatusBadRequest, api.Problem{Error: "write the name of the team, " + session.team().Name + ", to delete everything that it has here"})
		return
	}
	// It goes on when the browser doesn't wait for it.
	ctx, stop := context.WithTimeout(context.WithoutCancel(r.Context()), time.Minute)
	defer stop()
	http.NewResponseController(w).SetWriteDeadline(time.Now().Add(time.Minute))
	// What is on its way arrives first. After that no key counts any more.
	lane := a.lanes.Of(session.Team)
	lane.Lock()
	defer lane.Unlock()
	err := a.people.ForgetAll(session.Team)
	if err == nil {
		_, err = a.teamProposals(session.Team, true)
	}
	for _, one := range a.keepers() {
		if err != nil {
			break
		}
		var body io.ReadCloser
		if body, err = a.all(ctx, http.MethodDelete, one, session.Team); body != nil {
			body.Close()
		}
	}
	if err != nil {
		log.Print(err)
		api.Send(w, http.StatusBadGateway, api.Problem{Error: "not everything is gone yet: try again"})
		return
	}
	w.WriteHeader(http.StatusNoContent)
}
