// Command configurations-api is the service behind the web app. It keeps the reports that `gal send` brings, one per source in each project, and answers what the
// studies know about 27 coding agents. It has no database and makes no requests of its own: the reports are files in one folder.
package main

import (
	"encoding/json"
	"log"
	"net/http"
	"os"
	"time"

	"github.com/gal-run/gal/products/gal/services/internal/api"
)

// newHandler serves both stores. With a token, only those who have it can read or change what is in them.
func newHandler(store Store, computers Computers, token string) (http.Handler, error) {
	agents, err := loadAgents(registryJSON)
	if err != nil {
		return nil, err
	}
	parts, err := loadParts(partsJSON)
	if err != nil {
		return nil, err
	}
	compose, err := loadCompose(composeJSON)
	if err != nil {
		return nil, err
	}
	portable, err := loadPortable(portableJSON)
	if err != nil {
		return nil, err
	}
	standards, err := loadStandards(standardsJSON)
	if err != nil {
		return nil, err
	}
	reach, err := loadReach(reachJSON)
	if err != nil {
		return nil, err
	}
	loading, err := loadLoading(loadingJSON)
	if err != nil {
		return nil, err
	}
	followed, err := loadFollowed(followedJSON)
	if err != nil {
		return nil, err
	}
	for _, err := range []error{
		addParts(agents.Agents, parts),
		addRules(agents.Agents, compose),
		addPortable(agents.Agents, portable),
		addReach(agents.Agents, reach),
		addLoading(agents.Agents, loading),
		addFollowed(agents.Agents, &followed),
	} {
		if err != nil {
			return nil, err
		}
	}
	agents.Kinds = len(parts.Kinds)
	agents.PartsRead, agents.RulesRead = parts.DocumentationRead, compose.DocumentationRead
	agents.TakesRead, agents.ReachRead = portable.DocumentationRead, reach.DocumentationRead
	agents.LoadsObserved = loading.ObservedOn
	mux := http.NewServeMux()
	fixed := map[string]any{
		"/healthz":              map[string]string{"status": "ok"},
		"/v1/agents":            agents,
		"/v1/studies/parts":     parts,
		"/v1/studies/compose":   compose,
		"/v1/studies/portable":  portable,
		"/v1/studies/standards": standards,
		"/v1/studies/reach":     reach,
		"/v1/studies/loading":   loading,
		"/v1/studies/followed":  followed,
	}
	for path, value := range fixed {
		body, err := json.Marshal(value)
		if err != nil {
			return nil, err
		}
		mux.HandleFunc("GET "+path, func(w http.ResponseWriter, _ *http.Request) { api.Send(w, http.StatusOK, json.RawMessage(body)) })
	}
	mux.Handle("GET /v1/projects", api.Allowed(token, store, Store.list))
	mux.Handle("GET /v1/projects/{id}", api.Allowed(token, store, Store.get))
	mux.Handle("PUT /v1/projects/{id}", api.Allowed(token, store, Store.put))
	mux.Handle("DELETE /v1/projects/{id}", api.Allowed(token, store, Store.remove))
	mux.Handle("GET /v1/computers", api.Allowed(token, computers, Computers.list))
	mux.Handle("PUT /v1/computers/{id}", api.Allowed(token, computers, Computers.put))
	api.Everything(mux, token, api.Shelves{"projects": store.folder, "computers": computers.folder}, func(r *http.Request, clear func() error) error {
		lane := store.lanes.Of(string(store.For(r.Header.Get(api.Team)).folder))
		lane.Lock()
		defer lane.Unlock()
		return clear()
	})
	// A page of another site can't use somebody's browser to write here.
	return mux, nil
}

// settings reads where to listen and where to keep the reports. Without a token the service is only for this computer.
func main() {
	address, folder, token, err := api.Settings(os.Getenv, "127.0.0.1:8411", "projects")
	if err != nil {
		log.Fatal(err)
	}
	store, err := open(folder)
	if err != nil {
		log.Fatal(err)
	}
	_, beside, _, err := api.Settings(os.Getenv, address, "computers")
	if err != nil {
		log.Fatal(err)
	}
	kept, err := api.Open(beside)
	if err != nil {
		log.Fatal(err)
	}
	days, err := api.Days(os.Getenv)
	if err != nil {
		log.Fatal(err)
	}
	handler, err := newHandler(store, Computers{kept, days, time.Now}, token)
	if err != nil {
		log.Fatal(err)
	}
	if err := api.Serve("configurations API", address, folder, handler); err != nil {
		log.Fatal(err)
	}
}
