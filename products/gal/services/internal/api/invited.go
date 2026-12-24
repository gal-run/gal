package api

import (
	"errors"
	"net/url"
	"slices"
	"strings"
)

// Invited says which people and organizations of GitHub may use this. Without a list and without open nobody can, so a setting that was forgotten never
// lets everybody in.
type Invited struct {
	List []string
	Open bool
}

// Guests reads the list.
func Guests(env func(string) string) (i Invited) {
	for name := range strings.SplitSeq(env("GAL_SIGNIN_ALLOWLIST"), ",") {
		if name = strings.ToLower(strings.TrimSpace(name)); name != "" {
			i.List = append(i.List, name)
		}
	}
	i.Open = env("GAL_SIGNIN_OPEN") == "true"
	return i
}

// Mode is allowlist, open or closed.
func (i Invited) Mode() string {
	switch {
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

// Origin is an address without a path.
func Origin(raw string) (*url.URL, error) {
	at, err := url.Parse(strings.TrimSuffix(raw, "/"))
	if err != nil || at.Scheme != "http" && at.Scheme != "https" || at.Host == "" || at.Path != "" || at.RawQuery != "" || at.User != nil {
		return nil, errors.New("this is no address such as https://gal.example.com")
	}
	return at, nil
}
