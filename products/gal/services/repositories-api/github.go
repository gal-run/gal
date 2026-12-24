package main

import (
	"bytes"
	"context"
	"crypto"
	"crypto/rand"
	"crypto/rsa"
	"crypto/sha256"
	"crypto/x509"
	"encoding/base64"
	"encoding/json"
	"encoding/pem"
	"errors"
	"fmt"
	"io"
	"net/http"
	"net/url"
	"slices"
	"strconv"
	"time"

	"github.com/gal-run/gal/products/gal/services/internal/github"
)

// App is the GitHub App that a company installs, with its private key.
type App struct {
	github.Site
	// ID is its client ID.
	ID  string
	key *rsa.PrivateKey
	now func() time.Time
}

// readKey reads the file that GitHub gives for an app.
func readKey(raw []byte) (*rsa.PrivateKey, error) {
	block, _ := pem.Decode(raw)
	if block == nil {
		return nil, errors.New("this is no private key of a GitHub App")
	}
	if key, err := x509.ParsePKCS1PrivateKey(block.Bytes); err == nil {
		return key, nil
	}
	key, err := x509.ParsePKCS8PrivateKey(block.Bytes)
	if one, ok := key.(*rsa.PrivateKey); ok {
		return one, nil
	}
	return nil, errors.Join(errors.New("this is no private key of a GitHub App"), err)
}

// word says that this is the app: a JSON Web Token, signed with its key, that counts for a few minutes.
func (a App) word() (string, error) {
	now := a.now()
	// A minute back, because two clocks are never the same. GitHub takes at most ten minutes.
	claims, err := json.Marshal(map[string]any{"iat": now.Add(-time.Minute).Unix(), "exp": now.Add(8 * time.Minute).Unix(), "iss": a.ID})
	if err != nil {
		return "", err
	}
	text := base64.RawURLEncoding.EncodeToString([]byte(`{"alg":"RS256","typ":"JWT"}`)) + "." + base64.RawURLEncoding.EncodeToString(claims)
	sum := sha256.Sum256([]byte(text))
	signed, err := rsa.SignPKCS1v15(rand.Reader, a.key, crypto.SHA256, sum[:])
	return text + "." + base64.RawURLEncoding.EncodeToString(signed), err
}

// asApp asks something that only the app itself may ask.
func (a App) asApp(ctx context.Context, method, path string, body, into any) error {
	word, err := a.word()
	if err != nil {
		return err
	}
	var sent io.Reader
	if body != nil {
		raw, err := json.Marshal(body)
		if err != nil {
			return err
		}
		sent = bytes.NewReader(raw)
	}
	return a.Ask(ctx, method, a.API()+path, word, sent, into)
}

// connect is the page where somebody installs the app, or changes which repositories it sees.
func (a App) connect(ctx context.Context) (string, error) {
	var got struct {
		Page string `json:"html_url"`
	}
	err := a.asApp(ctx, "GET", "/app", nil, &got)
	if at, bad := url.Parse(got.Page); err == nil && (bad != nil || at.Scheme != "https" && at.Scheme != "http") {
		err = errors.New("GitHub didn't say where the app is")
	}
	return got.Page + "/installations/new", err
}

// Installation is the app at one organization or person.
type Installation struct {
	ID      int64 `json:"id"`
	Account struct {
		ID    int64  `json:"id"`
		Login string `json:"login"`
		Type  string `json:"type"`
	} `json:"account"`
	Suspended *time.Time `json:"suspended_at"`
}

// team is what the accounts API calls it.
func (i Installation) team() string {
	switch id := strconv.FormatInt(i.Account.ID, 10); {
	case i.Account.ID <= 0:
		return ""
	case i.Account.Type == "Organization":
		return "o" + id
	case i.Account.Type == "User":
		return "u" + id
	}
	return ""
}

const (
	each = 100
	// Past that something is wrong, and an unfinished list must not look like a whole one.
	mostPages = 100
)

var errEndless = errors.New("GitHub's list doesn't end")

// installations are all of them. After any error there is no list, because who isn't in it is forgotten.
func (a App) installations(ctx context.Context) (all []Installation, err error) {
	for page := 1; page <= mostPages; page++ {
		var some []Installation
		if err := a.asApp(ctx, "GET", fmt.Sprintf("/app/installations?per_page=%d&page=%d", each, page), nil, &some); err != nil {
			return nil, err
		}
		if all = append(all, some...); len(some) < each {
			return all, nil
		}
	}
	return nil, errEndless
}

// token may only read, and only for an hour.
func (a App) token(ctx context.Context, installation int64) (string, error) {
	var got struct {
		Token string `json:"token"`
	}
	may := map[string]any{"permissions": map[string]string{"contents": "read", "metadata": "read"}}
	err := a.asApp(ctx, "POST", fmt.Sprintf("/app/installations/%d/access_tokens", installation), may, &got)
	if err == nil && got.Token == "" {
		err = errors.New("GitHub gave no token")
	}
	return got.Token, err
}

// Repository is one that the company lets the app see.
type Repository struct {
	ID       int64  `json:"id"`
	Name     string `json:"name"`
	Full     string `json:"full_name"`
	Branch   string `json:"default_branch"`
	Pushed   string `json:"pushed_at"`
	Archived bool   `json:"archived"`
}

func (a App) repositories(ctx context.Context, token string) (all []Repository, err error) {
	for page := 1; page <= mostPages; page++ {
		var got struct {
			Some []Repository `json:"repositories"`
		}
		if err := a.Ask(ctx, "GET", fmt.Sprintf("%s/installation/repositories?per_page=%d&page=%d", a.API(), each, page), token, nil, &got); err != nil {
			return nil, err
		}
		if all = append(all, got.Some...); len(got.Some) < each {
			return all, nil
		}
	}
	return nil, errEndless
}

// File is a name in a repository, with its size and the sum of its text.
type File struct {
	Path string `json:"path"`
	Mode string `json:"mode"`
	Type string `json:"type"`
	Sum  string `json:"sha"`
	Size int64  `json:"size"`
}

func (f File) link() bool { return f.Mode == "120000" }

// Tree is the list of the files that count, and one sum for all files.
type Tree struct {
	Sum       string `json:"sha"`
	Files     []File `json:"tree"`
	Truncated bool   `json:"truncated"`
}

func (a App) address(r Repository, path string) string { return a.API() + "/repos/" + r.Full + path }

func (a App) tree(ctx context.Context, token string, r Repository) (tree Tree, err error) {
	err = a.Ask(ctx, "GET", a.address(r, "/git/trees/"+url.PathEscape(r.Branch)+"?recursive=1"), token, nil, &tree)
	var no github.Refused
	if errors.As(err, &no) && (no.Code == http.StatusNotFound || no.Code == http.StatusConflict) {
		// Nobody has put anything into it yet.
		return Tree{}, nil
	}
	tree.Files = slices.DeleteFunc(tree.Files, func(file File) bool { return !counts(file) })
	return tree, err
}

// text is one file. Larger ones aren't asked for.
func (a App) text(ctx context.Context, token string, r Repository, sum string) ([]byte, error) {
	answer, err := a.Request(ctx, "GET", a.address(r, "/git/blobs/"+url.PathEscape(sum)), token, nil, [2]string{"Accept", "application/vnd.github.raw+json"})
	if err != nil {
		return nil, err
	}
	defer answer.Body.Close()
	return io.ReadAll(io.LimitReader(answer.Body, largest))
}
