package main

import (
	"bytes"
	"cmp"
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"io/fs"
	"log"
	"net/http"
	"net/url"
	"os"
	"os/exec"
	"path"
	"path/filepath"
	"regexp"
	"slices"
	"strconv"
	"strings"
	"sync"
	"sync/atomic"
	"time"

	"github.com/gal-run/gal/products/gal/services/internal/api"
	"github.com/gal-run/gal/products/gal/services/internal/github"
)

const (
	// largest is the largest file that gal scan opens.
	largest = 1 << 20
	// It doesn't go deeper than this, which gal scan does, and like the scan not into these folders.
	deepest = 9
	// Nor does it look at more files than this, a tenth of what gal scan looks at. Making the others would fill a small server for nothing, because the kernel remembers each.
	mostFiles = 5000
	// mostTexts is for how many files of one repository GitHub is asked, so that one can't use up the whole turn of its team.
	mostTexts = 500
	// mostLinks is how many links are followed before gal asks for them.
	mostLinks = 200
	// mostLists is for how many lists of one repository GitHub is asked. It allows 5,000 questions an hour.
	mostLists = 300
	// mostHeld is how many names are remembered, so that GitHub is asked less often. One list has at most 100,000.
	mostHeld = 100_000
	// mostLooks is how many names of one repository are looked at on the way to those files.
	mostLooks = 150_000
	// atOnce is how many repositories are read at once. Each list of GitHub can have 100,000 names, and all of them must fit into a small server.
	atOnce = 2
)

var closed = []string{"node_modules", ".git", "dist", "target"}

// A problem of a repository itself: asking again before somebody changes it doesn't help.
var (
	errTooMany = errors.New("it has too many files, folders or links")
	errTexts   = fmt.Errorf("it has more than %d files for agents", mostTexts)
)

// These may go without a push.
var (
	errTaken = errors.New("another repository already has its name here")
	errSlow  = errors.New("reading it takes too long, so it is tried again in an hour")
)

// settled says whether asking again is of no use now. Another version of this service may be able to read what this one couldn't.
func (l Looker) settled(k Known) bool {
	switch {
	case k.Problem == "":
		return true
	case k.By != l.by || k.Problem == errTaken.Error():
		return false
	case k.Problem == errSlow.Error():
		return l.app.now().Before(k.Again)
	}
	return true
}

// Looker reads the repositories and sends what it finds to the other services, as gal send does.
type Looker struct {
	app App
	// by is the version of this service.
	by string
	// program is gal, and work the folder in which it finds the names of the files.
	program, work              string
	configurations, governance *url.URL
	token                      string
	client                     *http.Client
	store                      Store
	// turn is for how long one team is read before the next one is, and long for how long one repository is.
	turn, long time.Duration
	// now is the team that is being read.
	now *atomic.Pointer[reads]
}

// reads is the reading of one team, while it goes on.
type reads struct {
	team string
	stop func()
	over chan struct{}
}

// Known is what is known of one repository.
type Known struct {
	Name   string `json:"name"`
	Pushed string `json:"pushed"`
	Branch string `json:"branch"`
	Tree   string `json:"tree"`
	// Gal is the version that read it: a newer one may say something else.
	Gal string `json:"gal"`
	// Project is its name in the other services. It is empty when it never had files for agents. No two repositories have the same one.
	Project string `json:"project"`
	Problem string `json:"problem"`
	// By is the version of this service that had the problem.
	By string `json:"by,omitempty"`
	// Again is when one that took too long is read again.
	Again time.Time `json:"again,omitzero"`
}

// State is what is known of all repositories of a team.
type State struct {
	App     string           `json:"app"`
	Account string           `json:"account"`
	At      time.Time        `json:"at"`
	Waiting int              `json:"waiting"`
	All     map[string]Known `json:"all"`
}

// round looks at every team once that is due, and forgets those that took the app away. next says when each is due.
func (l Looker) round(ctx context.Context, invited api.Invited, next map[string]time.Time) error {
	all, err := l.app.installations(ctx)
	if err != nil {
		return err
	}
	here := map[string]bool{}
	for _, one := range all {
		here[one.team()] = true
	}
	if err := l.leave(ctx, here); err != nil {
		log.Print(err)
	}
	version, err := l.gal(ctx, "--version")
	if err != nil {
		return err
	}
	for _, one := range all {
		team, now := one.team(), l.app.now()
		if team == "" || one.Suspended != nil || !invited.Uses(team, one.Account.Login) || now.Before(next[team]) {
			continue
		}
		next[team] = now.Add(5 * time.Minute)
		// A large team goes on in the next round, so that the others don't wait for it.
		its, done := context.WithTimeout(ctx, l.turn)
		over := make(chan struct{})
		l.now.Store(&reads{team, done, over})
		err := l.look(its, one, string(version))
		if its.Err() != nil {
			next[team], err = now, nil
		}
		done()
		l.now.Store(nil)
		close(over)
		if err != nil {
			log.Printf("%s: %v", team, err)
			var no github.Refused
			if errors.As(err, &no) {
				next[team] = now.Add(max(no.Wait, 5*time.Minute))
			}
		}
	}
	return ctx.Err()
}

// leave forgets the teams that aren't here any more, with everything that came from their repositories.
func (l Looker) leave(ctx context.Context, here map[string]bool) error {
	teams, err := l.store.teams()
	for _, team := range teams {
		state, bad := l.store.For(team).read()
		// Another app than the one that found them can't say that they are gone.
		if bad != nil || here[team] || state.App != l.app.ID {
			err = errors.Join(err, bad)
			continue
		}
		var left error
		for _, known := range state.All {
			left = errors.Join(left, l.forget(ctx, team, known.Project))
		}
		if left == nil {
			left = l.store.For(team).remove()
		}
		err = errors.Join(err, left)
	}
	return err
}

// goes takes the app away at GitHub for a team that leaves, and ends what is being read there now. After that this service brings nothing for it any more.
func (l Looker) goes(ctx context.Context, team string) error {
	all, err := l.app.installations(ctx)
	if err != nil {
		return err
	}
	for _, one := range all {
		if one.team() == team {
			if err := l.app.leave(ctx, one.ID); err != nil {
				return err
			}
		}
	}
	// A reading that begins now gets nothing from GitHub any more. One that has begun ends here, so that it brings nothing back.
	if it := l.now.Load(); it != nil && it.team == team {
		it.stop()
		select {
		case <-it.over:
		case <-ctx.Done():
			return ctx.Err()
		}
	}
	return nil
}

// look brings what is known of one team's repositories up to date.
func (l Looker) look(ctx context.Context, one Installation, version string) error {
	team, store := one.team(), l.store.For(one.team())
	state, err := store.read()
	if err != nil {
		return err
	}
	token, err := l.app.token(ctx, one.ID)
	if err != nil {
		return err
	}
	list, err := l.app.repositories(ctx, token)
	if err != nil {
		return err
	}
	list = slices.DeleteFunc(list, func(r Repository) bool { return r.Archived })
	was, there := state.All, map[string]bool{}
	state = State{App: l.app.ID, Account: one.Account.Login, At: state.At, All: map[string]Known{}}
	var todo []Repository
	for _, r := range list {
		id := strconv.FormatInt(r.ID, 10)
		known, before := was[id]
		there[id] = true
		if before && known.Name != r.Name {
			// It leaves its old name before anything is read: another one may have that name now.
			if err := l.forget(ctx, team, known.Project); err != nil {
				state.All[id] = known
				log.Print(err)
				continue
			}
			known.Project = ""
		}
		if before {
			state.All[id] = known
		}
		if !before || known.Pushed != r.Pushed || known.Branch != r.Branch || known.Name != r.Name || known.Gal != version || !l.settled(known) {
			todo = append(todo, r)
		}
	}
	for id, known := range was {
		if !there[id] {
			if err := l.forget(ctx, team, known.Project); err != nil {
				// It stays known, so that the next look tries it again.
				state.All[id] = known
				log.Print(err)
			}
		}
	}
	return l.readAll(ctx, reading{team, token, version}, store, state, todo)
}

// reading is what each repository of one look is read with.
type reading struct{ team, token, version string }

// readAll reads some repositories at once, and keeps after each what is known, so that a stop loses nothing.
func (l Looker) readAll(ctx context.Context, with reading, store Store, state State, todo []Repository) error {
	ctx, stop := context.WithCancelCause(ctx)
	defer stop(nil)
	state.Waiting = len(todo)
	err := store.write(state)
	var one sync.Mutex
	var all sync.WaitGroup
	next := make(chan Repository)
	for range atOnce {
		all.Go(func() {
			for r := range next {
				id := strconv.FormatInt(r.ID, 10)
				one.Lock()
				before := state.All[id]
				one.Unlock()
				known, said, bad := l.inTime(ctx, with, r, before)
				one.Lock()
				if bad == nil && taken(state.All, id, known.Project) {
					known.Project, known.Problem, said = "", errTaken.Error(), nil
				} else if bad == nil && known.Project != before.Project {
					// From here on no other one takes this name, also when the sending fails. It counts as not read yet, so the next look sends it then.
					state.All[id] = Known{Name: r.Name, Project: known.Project}
					bad = store.write(state)
				}
				one.Unlock()
				if bad == nil && len(said) > 0 {
					bad = l.bring(ctx, with.team, known.Project, said)
				}
				one.Lock()
				if bad != nil {
					// It stays as it was, and the next look reads it. When GitHub wants no more questions, the others wait too.
					err = errors.Join(err, fmt.Errorf("repository %s: %w", id, bad))
					var no github.Refused
					if errors.As(bad, &no) && no.Wait > 0 {
						stop(bad)
					}
				} else {
					if known.Problem != "" {
						known.By = l.by
					}
					state.All[id] = known
					state.Waiting--
					err = errors.Join(err, store.write(state))
				}
				one.Unlock()
			}
		})
	}
	for _, r := range todo {
		if ctx.Err() != nil {
			break
		}
		next <- r
	}
	close(next)
	all.Wait()
	state.At = l.app.now().UTC().Truncate(time.Second)
	// The cause stands first: it says for how long GitHub wants no more questions.
	return errors.Join(context.Cause(ctx), err, store.write(state))
}

// taken says whether another repository has this name in the other services. GitHub tells `.github` and `_github` apart, and they don't.
func taken(all map[string]Known, id, project string) bool {
	for other, known := range all {
		if other != id && project != "" && known.Project == project {
			return true
		}
	}
	return false
}

// inTime reads one repository, and gives up when it takes too long, so that it can't use up every turn of its team.
func (l Looker) inTime(ctx context.Context, with reading, r Repository, before Known) (Known, []Said, error) {
	short, done := context.WithTimeout(ctx, l.long)
	defer done()
	known, said, err := l.read(short, with, r, before)
	if err != nil && short.Err() != nil && ctx.Err() == nil {
		known.Problem, known.Again = errSlow.Error(), l.app.now().Add(time.Hour)
		return known, nil, nil
	}
	return known, said, err
}

// read is one repository: which files it has, and what gal says about them. What was sent for it stays until something else is known, so that nobody can make
// it go with a push.
func (l Looker) read(ctx context.Context, with reading, r Repository, before Known) (Known, []Said, error) {
	known := Known{Name: r.Name, Pushed: r.Pushed, Branch: r.Branch, Gal: with.version, Project: before.Project}
	tree, err := l.app.tree(ctx, with.token, r)
	if errors.Is(err, errTooMany) {
		known.Tree, known.Problem = tree.Sum, err.Error()
		return known, nil, nil
	}
	if err != nil {
		return known, nil, err
	}
	if tree.Sum != "" && tree.Sum == before.Tree && before.Name == r.Name && before.Gal == with.version && before.Problem == "" {
		// The push was to another branch.
		known.Tree = before.Tree
		return known, nil, nil
	}
	known.Tree = tree.Sum
	said, err := l.says(ctx, with.token, r, tree, before.Project != "")
	if errors.Is(err, errTexts) || errors.Is(err, errTooMany) {
		known.Problem, err = err.Error(), nil
	}
	for _, one := range said {
		if id, ok := strings.CutPrefix(one.Path, "/v1/projects/"); ok {
			known.Project = id
		}
	}
	return known, said, err
}

// bring gives the other services what gal says about a project. If one of them refuses its part, the others get theirs all the same: decisions that are gone
// must not look as if they counted, only because the scan had no room.
func (l Looker) bring(ctx context.Context, team, project string, said []Said) error {
	var wrong error
	decided := false
	for _, one := range said {
		to := l.configurations
		if strings.HasPrefix(one.Path, "/v1/decisions/") {
			to, decided = l.governance, true
		}
		wrong = errors.Join(wrong, l.send(ctx, "PUT", to, one.Path, team, one.Body))
	}
	if !decided {
		// If it had rules, the record says that they are gone. Without this nobody would see it.
		wrong = errors.Join(wrong, l.send(ctx, "DELETE", l.governance, "/v1/decisions/"+project, team, nil))
	}
	return wrong
}

// Said is one line of gal send --show.
type Said struct {
	Path string          `json:"path"`
	Body json.RawMessage `json:"body"`
}

var aReport = regexp.MustCompile(`^/v1/(projects|decisions)/[A-Za-z0-9_-][A-Za-z0-9._-]{0,99}$`)

// says lays the names and sizes of the files out in a folder, fetches the text of those that gal opens, and gives what gal says. No other file is fetched.
// About a repository without files for agents it says something only if there were some before.
func (l Looker) says(ctx context.Context, token string, r Repository, tree Tree, before bool) ([]Said, error) {
	if !filepath.IsLocal(r.Name) || strings.Contains(r.Name, "/") {
		return nil, errors.New("a repository can't be called that")
	}
	work, err := os.MkdirTemp(l.work, "one-")
	if err != nil {
		return nil, err
	}
	defer os.RemoveAll(work)
	folder := filepath.Join(work, r.Name)
	if err := os.Mkdir(folder, 0o700); err != nil {
		return nil, err
	}
	// Nothing in it can lead out of it.
	root, err := os.OpenRoot(folder)
	if err != nil {
		return nil, err
	}
	defer root.Close()
	// So gal knows that this is the top, and looks for nothing above it.
	if err := root.Mkdir(".git", 0o700); err != nil {
		return nil, err
	}
	laid, err := l.layOut(ctx, token, r, root, tree)
	if err != nil {
		return nil, err
	}
	had := map[string]bool{}
	for {
		raw, err := l.gal(ctx, "scan", "--needs", folder)
		var needs []string
		if err = cmp.Or(err, json.Unmarshal(raw, &needs)); err != nil {
			return nil, err
		}
		needs = slices.DeleteFunc(needs, func(p string) bool { return had[p] })
		if len(needs) == 0 {
			break
		}
		if len(had)+len(needs) > mostTexts {
			return nil, errTexts
		}
		wanted := map[string]bool{}
		for _, name := range needs {
			had[name] = true
			if err := laid.now(ctx, name); err != nil {
				return nil, err
			}
			if to, ok := laid.links[name]; ok {
				name = to
			}
			wanted[name] = true
		}
		for _, file := range laid.tree.Files {
			if !wanted[file.Path] || file.link() {
				continue
			}
			text, err := l.app.text(ctx, token, r, file.Sum)
			if err == nil {
				err = root.WriteFile(file.Path, text, 0o600)
			}
			if err != nil {
				return nil, err
			}
		}
	}
	if len(had) == 0 && !before {
		return nil, nil
	}
	raw, err := l.gal(ctx, "send", "--show", folder)
	if err != nil {
		return nil, err
	}
	var all []Said
	for lines := json.NewDecoder(bytes.NewReader(raw)); ; {
		var one Said
		if err := lines.Decode(&one); errors.Is(err, io.EOF) {
			return all, nil
		} else if err != nil {
			return nil, err
		}
		if !aReport.MatchString(one.Path) {
			return nil, fmt.Errorf("gal wants to send something else: %.80q", one.Path)
		}
		all = append(all, one)
	}
}

// counts says whether gal scan would come to this file, and whether a folder here can hold its name.
func counts(file File) bool {
	parts := strings.Split(file.Path, "/")
	return file.Type == "blob" && len(parts) <= deepest && filepath.IsLocal(file.Path) && !strings.ContainsRune(file.Path, 0) &&
		!slices.ContainsFunc(parts, func(p string) bool { return len(p) > 255 }) &&
		!slices.ContainsFunc(parts[:len(parts)-1], func(p string) bool { return slices.Contains(closed, p) })
}

// inScan puts the names of a folder into the order of the scan.
func inScan(files []File) []File {
	slices.SortFunc(files, func(a, b File) int { return inOrder(a.Path, b.Path) })
	return files
}

// inOrder is how gal scan goes through a folder: name by name, as JavaScript sorts them. A folder comes with all that is in it, before a longer name with the same start.
func inOrder(a, b string) int {
	n := 0
	for n < len(a) && n < len(b) && a[n] == b[n] {
		n++
	}
	at := func(s string) int {
		switch {
		case n == len(s):
			return -2
		case s[n] == '/':
			return -1
		case s[n] == 0xEE || s[n] == 0xEF:
			// JavaScript has these letters after those that take four bytes.
			return 0x100 + int(s[n])
		}
		return int(s[n])
	}
	return cmp.Compare(at(a), at(b))
}

// laid is a folder with the files of a repository that gal scan looks at, each with its size and without its text.
type laid struct {
	app     App
	token   string
	r       Repository
	root    *os.Root
	tree    Tree
	folders map[string]bool
	// links is the file that each link leads to.
	links map[string]string
	// later are links that nobody has followed yet. In their place is an empty file, so gal says if it needs one.
	later map[string]File
}

func (l Looker) layOut(ctx context.Context, token string, r Repository, root *os.Root, tree Tree) (*laid, error) {
	d := &laid{l.app, token, r, root, tree, map[string]bool{}, map[string]string{}, map[string]File{}}
	var links []File
	files := 0
	for _, file := range inScan(tree.Files) {
		if file.link() {
			// Later, when all folders are there: so none of them is made through a link.
			if links = append(links, file); len(links) > mostFiles {
				return nil, errTooMany
			}
			continue
		}
		if err := d.lay(file); err != nil {
			return nil, err
		}
		// One more than it looks at, so that it knows that there are more.
		if files++; files > mostFiles {
			break
		}
	}
	for _, link := range links {
		if err := d.folder(path.Dir(link.Path)); err != nil {
			return nil, err
		}
	}
	for i, link := range links {
		var err error
		if i < mostLinks {
			err = d.follow(ctx, link, false)
		} else {
			err = d.wait(link)
		}
		if err != nil {
			return nil, err
		}
	}
	return d, nil
}

func (d *laid) folder(name string) error {
	if d.folders[name] {
		return nil
	}
	err := d.root.MkdirAll(name, 0o700)
	for ; err == nil && !d.folders[name]; name = path.Dir(name) {
		d.folders[name] = true
	}
	return err
}

func (d *laid) lay(file File) error {
	if err := d.folder(path.Dir(file.Path)); err != nil {
		return err
	}
	made, err := d.root.Create(file.Path)
	if err != nil {
		return err
	}
	// A larger one isn't opened, so how large it is doesn't matter.
	return errors.Join(made.Truncate(min(max(file.Size, 0), 2*largest)), made.Close())
}

func (d *laid) wait(link File) error {
	d.later[link.Path] = link
	return d.lay(File{Path: link.Path})
}

// now follows a link that has waited, because gal needs what is behind it.
func (d *laid) now(ctx context.Context, name string) error {
	link, ok := d.later[name]
	if !ok {
		return nil
	}
	delete(d.later, name)
	return errors.Join(d.root.Remove(name), d.follow(ctx, link, true))
}

// follow makes a link, if it leads to a file or a folder of the same repository, and by its real path: a path through another link can lead out, even if it
// doesn't look so. If only a part of the files is known, find says whether GitHub is asked for this one, or whether it waits.
func (d *laid) follow(ctx context.Context, link File, find bool) error {
	text, err := d.app.text(ctx, d.token, d.r, link.Sum)
	if err != nil {
		return err
	}
	to := path.Join(path.Dir(link.Path), string(text))
	if path.IsAbs(string(text)) || !filepath.IsLocal(to) {
		return nil
	}
	at, isFile := slices.BinarySearchFunc(d.tree.Files, to, func(file File, name string) int { return inOrder(file.Path, name) })
	if !isFile && !d.folders[to] && d.tree.rest != nil {
		if !find {
			return d.wait(link)
		}
		file, err := d.tree.rest.find(ctx, to)
		if err != nil {
			return err
		}
		if isFile = counts(file); isFile {
			d.tree.Files = slices.Insert(d.tree.Files, at, file)
		}
	}
	isFile = isFile && !d.tree.Files[at].link()
	if !isFile && !d.folders[to] {
		return nil
	}
	straight, err := filepath.Rel(path.Dir(link.Path), to)
	if err == nil && isFile {
		// It may be one of those that aren't there yet.
		d.links[link.Path], err = to, d.lay(d.tree.Files[at])
	}
	if err == nil {
		err = d.root.Symlink(straight, link.Path)
	}
	if errors.Is(err, fs.ErrExist) {
		return nil
	}
	return err
}

// gal starts the command with nothing of this computer: no home, no settings, no agents.
func (l Looker) gal(ctx context.Context, args ...string) ([]byte, error) {
	ctx, cancel := context.WithTimeout(ctx, l.long)
	defer cancel()
	run := exec.CommandContext(ctx, l.program, args...)
	run.Dir = l.work
	run.Env = []string{"HOME=" + filepath.Join(l.work, "home"), "PATH=", "GAL_COMPUTER=GitHub"}
	out, err := run.Output()
	if err != nil {
		var said *exec.ExitError
		if errors.As(err, &said) {
			err = fmt.Errorf("gal %s: %w: %.300q", args[0], err, said.Stderr)
		}
		return nil, err
	}
	return out, nil
}

// forget takes away what came from a repository. The record of its decisions stays, and a report that a computer has sent since then stays too.
func (l Looker) forget(ctx context.Context, team, project string) error {
	if project == "" {
		return nil
	}
	return errors.Join(l.send(ctx, "DELETE", l.configurations, "/v1/projects/"+project, team, nil), l.send(ctx, "DELETE", l.governance, "/v1/decisions/"+project, team, nil))
}

func (l Looker) send(ctx context.Context, method string, to *url.URL, path, team string, body []byte) error {
	request, err := http.NewRequestWithContext(ctx, method, to.JoinPath(path).String(), bytes.NewReader(body))
	if err != nil {
		return err
	}
	request.Header.Set("Content-Type", "application/json")
	request.Header.Set("Authorization", "Bearer "+l.token)
	request.Header.Set(api.Team, team)
	request.Header.Set(api.From, api.AtGitHub)
	answer, err := l.client.Do(request)
	if err != nil {
		return err
	}
	defer answer.Body.Close()
	if answer.StatusCode >= 300 {
		why, _ := io.ReadAll(io.LimitReader(answer.Body, 300))
		return fmt.Errorf("%s %s: %d %q", method, path, answer.StatusCode, why)
	}
	return nil
}
