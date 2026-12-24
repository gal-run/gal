package main

import (
	"bytes"
	"cmp"
	"context"
	"crypto"
	"crypto/rand"
	"crypto/rsa"
	"crypto/sha1"
	"crypto/sha256"
	"crypto/x509"
	"encoding/base64"
	"encoding/hex"
	"encoding/json"
	"encoding/pem"
	"errors"
	"fmt"
	"io"
	"net/http"
	"net/url"
	"path"
	"slices"
	"strconv"
	"strings"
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

// leave takes the app away from an account, as somebody there could do it too.
func (a App) leave(ctx context.Context, installation int64) error {
	err := a.asApp(ctx, "DELETE", fmt.Sprintf("/app/installations/%d", installation), nil, nil)
	var no github.Refused
	if errors.As(err, &no) && no.Code == http.StatusNotFound {
		return nil
	}
	return err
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

// place is its folder, and its name as git sorts it: a folder as if its name had a / at the end.
func (f File) place() (folder, name string) {
	folder, name = path.Split(f.Path)
	if f.Type == "tree" {
		name += "/"
	}
	return folder, name
}

// Tree is the list of the files that count, and one sum for all files.
type Tree struct {
	Sum       string `json:"sha"`
	Files     []File `json:"tree"`
	Truncated bool   `json:"truncated"`
	// rest finds what isn't among the files, if GitHub didn't give all of them.
	rest *part
}

func (a App) address(r Repository, rest string) string { return a.API() + "/repos/" + r.Full + rest }

func (a App) list(ctx context.Context, token string, r Repository, what, how string) (tree Tree, err error) {
	answer, err := a.Request(ctx, "GET", a.address(r, "/git/trees/"+url.PathEscape(what)+how), token, nil)
	if err != nil {
		return tree, err
	}
	defer answer.Body.Close()
	// Up to 100,000 names, one after the other: together they can have more than 30 MB, and a small server has no room for that.
	in := json.NewDecoder(io.LimitReader(answer.Body, 64<<20))
	_, err = in.Token()
	for err == nil && in.More() {
		var key json.Token
		if key, err = in.Token(); err != nil {
			break
		}
		switch key {
		case "sha":
			err = in.Decode(&tree.Sum)
		case "truncated":
			err = in.Decode(&tree.Truncated)
		case "tree":
			_, err = in.Token()
			for err == nil && in.More() {
				var file File
				err = in.Decode(&file)
				tree.Files = append(tree.Files, file)
			}
			if err == nil {
				_, err = in.Token()
			}
		default:
			err = in.Decode(new(json.RawMessage))
		}
	}
	if err == nil {
		_, err = in.Token()
	}
	return tree, err
}

// tree is the list of a repository. If GitHub doesn't give all of it at once, it holds as many files as gal scan looks at.
func (a App) tree(ctx context.Context, token string, r Repository) (Tree, error) {
	tree, err := a.list(ctx, token, r, r.Branch, "?recursive=1")
	var no github.Refused
	if errors.As(err, &no) && (no.Code == http.StatusNotFound || no.Code == http.StatusConflict) {
		// Nobody has put anything into it yet.
		return Tree{}, nil
	}
	if err != nil {
		return tree, err
	}
	if tree.Truncated {
		tree.rest = &part{app: a, token: token, r: r, sum: tree.Sum, asks: mostLists, looks: mostLooks}
		tree.rest.keep(tree, tree.Sum)
		var top []File
		if top, err = tree.rest.only(ctx, tree.Sum); err == nil {
			err = tree.rest.walk(ctx, top, "")
		}
		tree.Files = tree.rest.files
	}
	tree.Files = slices.DeleteFunc(tree.Files, func(file File) bool { return !counts(file) })
	return tree, err
}

// part is the first files of a large repository, in the order in which gal scan comes to them.
type part struct {
	app   App
	token string
	r     Repository
	sum   string
	files []File
	links int
	// asks is how often GitHub may still be asked for a list, and looks is how many names may still be looked at.
	asks, looks int
	// known is what is directly in a folder, by the sum of the folder: what has the same sum is the same. held is how many names there are in it.
	known map[string][]File
	held  int
}

func (p *part) list(ctx context.Context, sum, how string) (Tree, error) {
	if p.asks--; p.asks < 0 {
		return Tree{}, errTooMany
	}
	return p.app.list(ctx, p.token, p.r, sum, how)
}

// names are those directly in a folder. GitHub is asked for all that is under it at once, because most folders are small.
func (p *part) names(ctx context.Context, sum string) ([]File, error) {
	if here, ok := p.known[sum]; ok {
		return here, nil
	}
	all, err := p.list(ctx, sum, "?recursive=1")
	if err != nil {
		return nil, err
	}
	p.keep(all, sum)
	if here, ok := p.known[sum]; ok {
		return here, nil
	}
	return p.only(ctx, sum)
}

// only asks for nothing but the names directly in a folder.
func (p *part) only(ctx context.Context, sum string) ([]File, error) {
	here, err := p.list(ctx, sum, "")
	if err != nil {
		return nil, err
	}
	if here.Truncated {
		return nil, errTooMany
	}
	p.room(len(here.Files))
	p.known[sum] = here.Files
	return here.Files, nil
}

// room forgets what is known, if there would be too much of it with so many names more.
func (p *part) room(names int) {
	if p.held += names; p.known == nil || p.held > mostHeld {
		p.known, p.held = map[string][]File{}, names
	}
}

// keep takes the folders of a list that are complete. GitHub cuts a long one off, and doesn't say where. But the sum of a folder proves that no name is missing.
func (p *part) keep(tree Tree, sum string) {
	p.room(len(tree.Files))
	sums := map[string]string{"": sum}
	for _, file := range tree.Files {
		if file.Type == "tree" {
			sums[file.Path+"/"] = file.Sum
		}
	}
	// Then what is in one folder stands together, in the order in which git makes its sum.
	slices.SortFunc(tree.Files, func(a, b File) int {
		inA, nameA := a.place()
		inB, nameB := b.place()
		return cmp.Or(strings.Compare(inA, inB), strings.Compare(nameA, nameB))
	})
	for rest := tree.Files; len(rest) > 0; {
		folder, _ := path.Split(rest[0].Path)
		n := 0
		for n < len(rest) && strings.HasPrefix(rest[n].Path, folder) && !strings.Contains(rest[n].Path[len(folder):], "/") {
			rest[n].Path = rest[n].Path[len(folder):]
			n++
		}
		if sum, ok := sums[folder]; ok && (sumOfFolder(rest[:n]) == sum || folder == "" && !tree.Truncated) {
			// A copy, so that a small folder doesn't hold the whole list.
			p.known[sum] = slices.Clone(rest[:n])
		}
		rest = rest[n:]
	}
}

// sumOfFolder is the name that git gives to a folder: the SHA-1 of all names in it with their sums.
func sumOfFolder(here []File) string {
	var all []byte
	for _, file := range here {
		sum, err := hex.DecodeString(file.Sum)
		if err != nil {
			return ""
		}
		all = append(fmt.Appendf(all, "%s %s\x00", strings.TrimLeft(file.Mode, "0"), file.Path), sum...)
	}
	sum := sha1.Sum(append(fmt.Appendf(nil, "tree %d\x00", len(all)), all...))
	return hex.EncodeToString(sum[:])
}

// walk goes through a folder as gal scan does. Somebody can put the same folder a hundred times into a folder, and that one a hundred times into the next: then
// a few names stand for more folders than anybody can visit. So it has an end.
func (p *part) walk(ctx context.Context, here []File, under string) error {
	if p.looks -= len(here); p.looks < 0 {
		return errTooMany
	}
	for _, one := range inScan(here) {
		if p.full() {
			return nil
		}
		one.Path = path.Join(under, one.Path)
		if one.Type != "tree" {
			if err := p.take(one); err != nil {
				return err
			}
			continue
		}
		if !counts(File{Type: "blob", Path: one.Path + "/x"}) {
			continue
		}
		in, err := p.names(ctx, one.Sum)
		if err == nil {
			err = p.walk(ctx, in, one.Path)
		}
		if err != nil {
			return err
		}
	}
	return nil
}

// full says whether there are more files than gal scan looks at. A link may lead nowhere, so it doesn't count.
func (p *part) full() bool { return len(p.files)-p.links > mostFiles }

// take keeps a file, as long as gal scan would come to it.
func (p *part) take(file File) error {
	if !counts(file) {
		return nil
	}
	if file.link() {
		p.links++
	}
	if p.links > mostFiles {
		return errTooMany
	}
	p.files = append(p.files, file)
	return nil
}

// find is one file by its name, wherever it is. If there is none, what it gives has no name.
func (p *part) find(ctx context.Context, name string) (File, error) {
	sum, folders := p.sum, strings.Split(name, "/")
	for i, one := range folders {
		here, err := p.names(ctx, sum)
		if err != nil {
			return File{}, err
		}
		at := slices.IndexFunc(here, func(file File) bool { return file.Path == one })
		if at < 0 {
			break
		}
		if i == len(folders)-1 {
			found := here[at]
			found.Path = name
			return found, nil
		}
		if here[at].Type != "tree" {
			break
		}
		sum = here[at].Sum
	}
	return File{}, nil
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
