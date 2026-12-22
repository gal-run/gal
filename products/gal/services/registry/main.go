// Command registry serves question 001's result over HTTP: the study's registry of agents, and a configuration grouped into its two halves.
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
	var sample Configuration
	if err := json.Unmarshal(sampleJSON, &sample); err != nil {
		return nil, err
	}
	grouped, err := group(sample)
	if err != nil {
		return nil, err
	}
	mux := http.NewServeMux()
	for path, value := range map[string]any{
		"/healthz":                  map[string]string{"status": "ok"},
		"/v1/agents":                agents,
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
