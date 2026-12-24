// Package github asks GitHub, or a GitHub Enterprise Server.
package github

import (
	"context"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"strconv"
	"time"
)

// Site is where GitHub is: https://github.com, or a server of a company.
type Site struct {
	Address string
	Client  *http.Client
}

// API is where its programs answer.
func (s Site) API() string {
	if s.Address == "https://github.com" {
		return "https://api.github.com"
	}
	return s.Address + "/api/v3"
}

// Refused is an answer that isn't a yes.
type Refused struct {
	Code int
	Path string
	// Wait is how long GitHub wants no more questions. It is 0 when that isn't why.
	Wait time.Duration
}

func (r Refused) Error() string { return fmt.Sprintf("GitHub answered %d to %s", r.Code, r.Path) }

// Request asks, with a token if there is one. Who gets the answer closes it.
func (s Site) Request(ctx context.Context, method, address, token string, body io.Reader, headers ...[2]string) (*http.Response, error) {
	request, err := http.NewRequestWithContext(ctx, method, address, body)
	if err != nil {
		return nil, err
	}
	request.Header.Set("Accept", "application/json")
	if token != "" {
		request.Header.Set("Authorization", "Bearer "+token)
	}
	for _, one := range headers {
		request.Header.Set(one[0], one[1])
	}
	answer, err := s.Client.Do(request)
	if err != nil {
		return nil, err
	}
	if answer.StatusCode >= 300 {
		answer.Body.Close()
		return nil, Refused{answer.StatusCode, request.URL.Path, wait(answer)}
	}
	return answer, nil
}

func wait(answer *http.Response) time.Duration {
	if answer.StatusCode != http.StatusForbidden && answer.StatusCode != http.StatusTooManyRequests {
		return 0
	}
	if seconds, err := strconv.Atoi(answer.Header.Get("Retry-After")); err == nil && seconds > 0 {
		return time.Duration(seconds) * time.Second
	}
	if until, err := strconv.ParseInt(answer.Header.Get("X-RateLimit-Reset"), 10, 64); err == nil && answer.Header.Get("X-RateLimit-Remaining") == "0" {
		return max(time.Second, time.Until(time.Unix(until, 0)))
	}
	if answer.StatusCode == http.StatusTooManyRequests {
		return time.Minute
	}
	return 0
}

// Ask reads the answer into a value.
func (s Site) Ask(ctx context.Context, method, address, token string, body io.Reader, into any, headers ...[2]string) error {
	answer, err := s.Request(ctx, method, address, token, body, headers...)
	if err != nil {
		return err
	}
	defer answer.Body.Close()
	// The list of all files of a repository is the longest: 7 MB, as GitHub says.
	return json.NewDecoder(io.LimitReader(answer.Body, 32<<20)).Decode(into)
}
