// Command registry serves the results of questions 001 to 006, 008 and 010 over HTTP: the study's registry of agents, the table of the parts of agent
// configuration, how each agent combines them, what each does with another agent's files, which specification
// defines each kind, how far a rule reaches, and a configuration grouped into the two halves with each part's effect and trigger.
// It has no database, no accounts and no outgoing requests: everything it serves is compiled in.
package main

import (
	"cmp"
	"context"
	"encoding/json"
	"errors"
	"log"
	"net/http"
	"os"
	"os/signal"
	"syscall"
	"time"
)

func newHandler() (http.Handler, error) {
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
	var sample Configuration
	if err := json.Unmarshal(sampleJSON, &sample); err != nil {
		return nil, err
	}
	grouped, err := group(sample, parts, standards)
	if err != nil {
		return nil, err
	}
	mux := http.NewServeMux()
	for path, value := range map[string]any{
		"/healthz":                  map[string]string{"status": "ok"},
		"/v1/agents":                agents,
		"/v1/parts":                 parts,
		"/v1/compose":               compose,
		"/v1/portable":              portable,
		"/v1/standards":             standards,
		"/v1/reach":                 reach,
		"/v1/loading":               loading,
		"/v1/followed":              followed,
		"/v1/configurations/sample": grouped,
	} {
		body, err := json.Marshal(value)
		if err != nil {
			return nil, err
		}
		mux.HandleFunc("GET "+path, func(w http.ResponseWriter, _ *http.Request) {
			w.Header().Set("Content-Type", "application/json")
			w.Header().Set("X-Content-Type-Options", "nosniff")
			w.Write(body)
		})
	}
	return mux, nil
}

func main() {
	handler, err := newHandler()
	if err != nil {
		log.Fatal(err)
	}
	server := &http.Server{
		Addr:              cmp.Or(os.Getenv("GAL_REGISTRY_ADDR"), "127.0.0.1:8411"),
		Handler:           handler,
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
	log.Printf("registry service on http://%s", server.Addr)
	if err := server.ListenAndServe(); !errors.Is(err, http.ErrServerClosed) {
		log.Fatal(err)
	}
	<-done
}
