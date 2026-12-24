package main

import (
	"bytes"
	"context"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"log"
	"net/http"
	"net/url"
	"os"
	"slices"
	"strings"
	"time"

	"github.com/gal-run/gal/products/gal/services/internal/api"
)

// CISO is one CISO Assistant (https://github.com/intuitem/ciso-assistant-community). The number of a decision is the reference of a control there. The control gets
// one evidence from here, with a new revision when something is different, and each week in any case. Nothing else there is ever changed: whether the evidence is
// good enough, a person says.
type CISO struct {
	at     *url.URL
	token  string
	team   string
	client *http.Client
	now    func() time.Time
}

const (
	often = time.Hour
	// A person sees by a new revision that somebody still looks.
	atLeast = 7 * 24 * time.Hour
)

// Sent is what stands there about one decision.
type Sent struct {
	Sum string    `json:"sum"`
	At  time.Time `json:"at"`
}

// ciso reads where it is, or gives nil if nobody has said.
func ciso(env func(string) string) (*CISO, error) {
	if env("GAL_CISO_URL") == "" {
		return nil, nil
	}
	at, err := api.Origin(env("GAL_CISO_URL"))
	if err != nil {
		return nil, fmt.Errorf("GAL_CISO_URL: %w", err)
	}
	if host := at.Hostname(); at.Scheme != "https" && host != "localhost" && host != "127.0.0.1" {
		return nil, errors.New("GAL_CISO_URL starts with https, so that nobody on the way can take the key")
	}
	raw, err := os.ReadFile(env("GAL_CISO_TOKEN_FILE"))
	if err != nil {
		return nil, fmt.Errorf("GAL_CISO_TOKEN_FILE: %w", err)
	}
	team := env("GAL_CISO_TEAM")
	if team != "" && !api.ValidTeam.MatchString(team) {
		return nil, errors.New("GAL_CISO_TEAM is the number of an organization at GitHub with an o before it, such as o12345")
	}
	return &CISO{at, strings.TrimSpace(string(raw)), team, &http.Client{Timeout: 20 * time.Second, CheckRedirect: stay}, time.Now}, nil
}

// keep sends what is new, now and every hour.
func (c *CISO) keep(ctx context.Context, from sources, folder api.Folder) {
	for {
		if err := c.all(ctx, from, folder); err != nil {
			log.Printf("CISO Assistant: %v", err)
		}
		select {
		case <-ctx.Done():
			return
		case <-time.After(often):
		}
	}
}

// all goes through every project. What goes wrong with one doesn't hold back the others.
func (c *CISO) all(ctx context.Context, from sources, folder api.Folder) error {
	var projects []struct {
		ID string `json:"id"`
	}
	if err := from.read(ctx, from.governance, "/v1/decisions", c.team, &projects); err != nil {
		return err
	}
	const file = "ciso.json"
	sent := known(folder, file)
	var wrong []error
	for _, p := range projects {
		evidence, err := from.evidence(ctx, c.team, p.ID)
		if err != nil {
			wrong = append(wrong, err)
			continue
		}
		whole, err := json.MarshalIndent(results(evidence, c.now()), "", "  ")
		if err != nil {
			return err
		}
		for _, f := range evidence.Findings {
			text := said(evidence, f)
			sum := sha256.Sum256([]byte(text))
			key, now := p.ID+" "+f.Ref, Sent{hex.EncodeToString(sum[:]), c.now()}
			if before := sent[key]; before.Sum == now.Sum && now.At.Sub(before.At) < atLeast {
				continue
			}
			if err := c.send(ctx, evidence, f.Ref, text, whole); err != nil {
				wrong = append(wrong, fmt.Errorf("%s of %s: %w", f.Ref, p.ID, err))
				continue
			}
			sent[key] = now
			raw, err := json.Marshal(sent)
			if err == nil {
				err = folder.Write(folder.Path(file), raw)
			}
			if err != nil {
				return err
			}
		}
	}
	return errors.Join(wrong...)
}

// said is the finding in some sentences. It has no time in it, so that it is the same as long as nothing has changed.
func said(e Evidence, f Finding) string {
	head := map[string]string{holds: "It holds.", open: "It doesn't hold.", unknown: "It isn't known whether it holds."}[f.State]
	lines := []string{head + " GAL carries this decision in the project " + e.Name + "."}
	for _, rule := range f.Seen {
		where := map[string][]string{}
		for _, s := range rule.States {
			where[s.State] = append(where[s.State], s.Agent+" on "+s.Computer)
		}
		for _, state := range []string{open, "partly", unknown, holds} {
			if all := slices.Compact(slices.Sorted(slices.Values(where[state]))); len(all) > 0 {
				lines = append(lines, "- "+rule.Rule+": "+state+" in "+strings.Join(all, ", "))
			}
		}
	}
	if f.State != holds {
		lines = append(lines, "", "Why:")
		for _, why := range f.Why {
			lines = append(lines, "- "+why)
		}
	}
	return strings.Join(lines, "\n")
}

type item struct {
	ID     string `json:"id"`
	RefID  string `json:"ref_id"`
	Name   string `json:"name"`
	Folder struct {
		ID string `json:"id"`
	} `json:"folder"`
	Controls []struct {
		ID string `json:"id"`
	} `json:"applied_controls"`
}

// send adds a revision to the evidence of the control with this number, and makes the evidence if there is none.
func (c *CISO) send(ctx context.Context, e Evidence, ref, text string, whole []byte) error {
	var controls, evidences struct {
		Results []item `json:"results"`
	}
	if err := c.ask(ctx, http.MethodGet, "/api/applied-controls/", url.Values{"ref_id": {ref}}, nil, &controls); err != nil {
		return err
	}
	// The service there may know the question in another way and give all of them, so this looks for itself.
	mine := slices.DeleteFunc(controls.Results, func(i item) bool { return i.RefID != ref })
	if len(mine) != 1 {
		return fmt.Errorf("%d controls have this reference, and it has to be one", len(mine))
	}
	control, name := mine[0], "GAL: "+e.Name+", "+ref
	if err := c.ask(ctx, http.MethodGet, "/api/evidences/", url.Values{"search": {name}, "limit": {"100"}}, nil, &evidences); err != nil {
		return err
	}
	i := slices.IndexFunc(evidences.Results, func(i item) bool {
		return i.Name == name && slices.ContainsFunc(i.Controls, func(one struct {
			ID string `json:"id"`
		}) bool {
			return one.ID == control.ID
		})
	})
	// What it answers about something new has only the ids of what belongs to it, so nothing but its own id is read.
	var there, revision struct {
		ID string `json:"id"`
	}
	if i >= 0 {
		there.ID = evidences.Results[i].ID
	} else if err := c.ask(ctx, http.MethodPost, "/api/evidences/", nil, object{"name": name, "folder": control.Folder.ID, "applied_controls": list{control.ID},
		"description": "What GAL saw when it broke the rules of this decision on purpose. A new revision comes when something is different, and each week."}, &there); err != nil {
		return err
	}
	if err := c.ask(ctx, http.MethodPost, "/api/evidence-revisions/", nil, object{"evidence": there.ID, "folder": control.Folder.ID, "observation": text}, &revision); err != nil {
		return err
	}
	return c.ask(ctx, http.MethodPost, "/api/evidence-revisions/"+url.PathEscape(revision.ID)+"/upload/", nil, whole, nil)
}

// ask sends one request: with a file if there are bytes, and otherwise with JSON.
func (c *CISO) ask(ctx context.Context, method, path string, query url.Values, body, into any) error {
	to := *c.at
	to.Path, to.RawQuery = path, query.Encode()
	raw, isFile := body.([]byte)
	if body != nil && !isFile {
		var err error
		if raw, err = json.Marshal(body); err != nil {
			return err
		}
	}
	request, err := http.NewRequestWithContext(ctx, method, to.String(), bytes.NewReader(raw))
	if err != nil {
		return err
	}
	request.Header.Set("Authorization", "Token "+c.token)
	request.Header.Set("Accept", "application/json")
	if body != nil {
		request.Header.Set("Content-Type", "application/json")
	}
	if isFile {
		request.Header.Set("Content-Disposition", `attachment; filename="gal-evidence.json"`)
	}
	answer, err := c.client.Do(request)
	if err != nil {
		return err
	}
	defer answer.Body.Close()
	text, err := io.ReadAll(io.LimitReader(answer.Body, 16*api.Largest))
	if err != nil {
		return err
	}
	if answer.StatusCode >= 300 {
		return fmt.Errorf("%s %s answers %d: %.200q", method, path, answer.StatusCode, text)
	}
	if into == nil {
		return nil
	}
	return json.Unmarshal(text, into)
}
