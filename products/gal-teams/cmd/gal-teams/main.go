// Command gal-teams replays one trusted, tab-separated team transcript.
package main

import (
	"bufio"
	"encoding/json"
	"fmt"
	"io"
	"os"
	"strconv"
	"strings"

	"github.com/gal-run/gal/products/gal-teams"
)

type session struct {
	scope    string
	lead     teams.Lead
	pool     teams.Workers
	attempts map[int]*teams.Claim
	index    int
}

func (s *session) apply(f []string) (int, string, error) {
	bad := teams.ErrInput
	if s.scope == "" {
		if f[0] != "start" || len(f) != 5 {
			return 0, "", bad
		}
		w, e1 := strconv.Atoi(f[2])
		k, e2 := strconv.Atoi(f[3])
		b, e3 := strconv.ParseUint(f[4], 10, 64)
		if e1 != nil || e2 != nil || e3 != nil {
			return 0, "", bad
		}
		lead, pool, err := teams.New(f[1], teams.Policy{Workers: w, Questions: k}, b)
		if err != nil {
			return 0, "", err
		}
		*s = session{f[1], lead, pool, make(map[int]*teams.Claim), 0}
		return 0, "", nil
	}
	switch {
	case f[0] == "ready" && len(f) == 3:
		cost, err := strconv.ParseUint(f[2], 10, 64)
		if err != nil {
			return 0, "", bad
		}
		return 0, "", s.lead.Register(teams.Task{Name: f[1], Cost: cost})
	case f[0] == "take" && len(f) == 2:
		c, err := s.pool.Take(s.scope, f[1])
		if err != nil || c == nil {
			return 0, "", err
		}
		s.index++
		s.attempts[s.index] = c
		return s.index, c.Answer(), nil
	case f[0] == "reply" && len(f) == 4:
		return 0, "", s.lead.Reply(f[1], f[2], f[3])
	case f[0] == "refuse" && len(f) == 3:
		return 0, "", s.lead.Refuse(f[1], f[2])
	case f[0] == "close" && len(f) == 1:
		s.lead.Close()
		return 0, "", nil
	case f[0] == "ask" && len(f) >= 5, (f[0] == "finish" || f[0] == "fail") && len(f) == 2:
		n, err := strconv.Atoi(f[1])
		c := s.attempts[n]
		if err != nil || c == nil {
			return 0, "", teams.ErrStale
		}
		switch f[0] {
		case "ask":
			err = c.Ask(teams.Question{Title: f[2], Facts: f[3], Suggestion: f[4], Options: f[5:]})
		case "finish":
			err = c.Finish()
		case "fail":
			err = c.Fail()
		}
		if err == nil {
			delete(s.attempts, n)
		}
		return 0, "", err
	default:
		return 0, "", bad
	}
}

func run(args []string, in io.Reader, out io.Writer) error {
	if len(args) == 1 && args[0] == "--version" {
		_, err := fmt.Fprintln(out, "gal-teams", teams.Version)
		return err
	}
	if len(args) != 0 {
		return teams.ErrInput
	}
	var s session
	enc := json.NewEncoder(out)
	r := bufio.NewScanner(in)
	line := 0
	for r.Scan() {
		line++
		n, a, err := s.apply(strings.Split(r.Text(), "\t"))
		if err != nil {
			return fmt.Errorf("line %d: %w", line, err)
		}
		if err := enc.Encode(struct {
			Attempt int
			Answer  string
			teams.Status
		}{n, a, s.lead.Inspect()}); err != nil {
			return err
		}
	}
	if err := r.Err(); err != nil {
		return err
	}
	if line == 0 {
		return teams.ErrInput
	}
	return nil
}

func main() {
	if err := run(os.Args[1:], os.Stdin, os.Stdout); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
