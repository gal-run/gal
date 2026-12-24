package api

import (
	"errors"
	"log"
	"net/url"
	"os"
	"slices"
	"strings"
)

// Invited says which people and organizations of GitHub may use this. Without a list and without open nobody can, so a setting that was forgotten never
// lets everybody in.
type Invited struct {
	List []string
	Open bool
	// File has the numbers of teams, one in each line, and another program may change it at any time. With it everybody may sign in, and only these teams and
	// those of the list may use anything.
	File string
}

// Guests reads the list.
func Guests(env func(string) string) (i Invited) {
	for name := range strings.SplitSeq(env("GAL_SIGNIN_ALLOWLIST"), ",") {
		if name = strings.ToLower(strings.TrimSpace(name)); name != "" {
			i.List = append(i.List, name)
		}
	}
	i.Open, i.File = env("GAL_SIGNIN_OPEN") == "true", env("GAL_TEAMS_FILE")
	return i
}

// Mode is allowlist, open or closed.
func (i Invited) Mode() string {
	switch {
	case i.File != "":
		return "open"
	case len(i.List) > 0:
		return "allowlist"
	case i.Open:
		return "open"
	}
	return "closed"
}

// Has says whether this person or organization may come in.
func (i Invited) Has(name string) bool {
	return i.Mode() == "open" || slices.Contains(i.List, strings.ToLower(name))
}

// Uses says whether this team may use what lies behind the sign-in. If the file can't be read, only the list counts.
func (i Invited) Uses(team, name string) bool {
	if i.File == "" || slices.Contains(i.List, strings.ToLower(name)) {
		return i.Has(name)
	}
	raw, err := os.ReadFile(i.File)
	if err != nil {
		log.Printf("GAL_TEAMS_FILE: %v", err)
	}
	return ValidTeam.MatchString(team) && slices.Contains(strings.Fields(string(raw)), team)
}

// Origin is an address without a path.
func Origin(raw string) (*url.URL, error) {
	at, err := url.Parse(strings.TrimSuffix(raw, "/"))
	if err != nil || at.Scheme != "http" && at.Scheme != "https" || at.Host == "" || at.Path != "" || at.RawQuery != "" || at.User != nil {
		return nil, errors.New("this is no address such as https://gal.example.com")
	}
	return at, nil
}
