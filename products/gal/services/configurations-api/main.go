// Command configurations-api is the service behind the web app. It keeps the reports that `gal send` brings, one for each project, and answers what the
// studies know about 27 coding agents. It has no database and makes no requests of its own: the reports are files in one folder.
package main

import (
	"cmp"
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"log"
	"net"
	"net/http"
	"os"
	"os/signal"
	"path/filepath"
	"syscall"
	"time"
)

// newHandler serves the store. With a token, only those who have it can read or change projects.
func newHandler(store Store, token string) (http.Handler, error) {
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
		mux.HandleFunc("GET "+path, func(w http.ResponseWriter, _ *http.Request) { answer(w, body) })
	}
	mux.Handle("GET /v1/projects", allowed(token, store.list))
	mux.Handle("GET /v1/projects/{id}", allowed(token, store.get))
	mux.Handle("PUT /v1/projects/{id}", allowed(token, store.put))
	// A page of another site can't use somebody's browser to write here.
	return http.NewCrossOriginProtection().Handler(mux), nil
}

// settings reads where to listen and where to keep the reports. Without a token the service is only for this computer.
func settings(env func(string) string) (address, folder, token string, err error) {
	address, token = cmp.Or(env("GAL_ADDR"), "127.0.0.1:8411"), env("GAL_TOKEN")
	host, _, err := net.SplitHostPort(address)
	if err != nil {
		return "", "", "", fmt.Errorf("GAL_ADDR: %w", err)
	}
	ip := net.ParseIP(host)
	if local := host == "localhost" || ip != nil && ip.IsLoopback(); !local && token == "" {
		return "", "", "", errors.New("others can reach " + address + ": set GAL_TOKEN, which gal send and the web app then need too")
	}
	folder = cmp.Or(env("GAL_DATA"), filepath.Join(env("HOME"), ".local", "share", "gal", "projects"))
	return address, folder, token, nil
}

func main() {
	address, folder, token, err := settings(os.Getenv)
	if err != nil {
		log.Fatal(err)
	}
	store, err := open(folder)
	if err != nil {
		log.Fatal(err)
	}
	handler, err := newHandler(store, token)
	if err != nil {
		log.Fatal(err)
	}
	server := &http.Server{
		Addr:              address,
		Handler:           handler,
		ReadTimeout:       10 * time.Second,
		ReadHeaderTimeout: 5 * time.Second,
		WriteTimeout:      10 * time.Second,
		IdleTimeout:       time.Minute,
	}
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()
	done := make(chan struct{})
	go func() {
		defer close(done)
		<-ctx.Done()
		// Requests already accepted finish before the process ends.
		limit, cancel := context.WithTimeout(context.Background(), 10*time.Second)
		defer cancel()
		if err := server.Shutdown(limit); err != nil {
			log.Print(err)
		}
	}()
	log.Printf("configurations API on http://%s, reports in %s", address, folder)
	if err := server.ListenAndServe(); !errors.Is(err, http.ErrServerClosed) {
		log.Fatal(err)
	}
	<-done
}
