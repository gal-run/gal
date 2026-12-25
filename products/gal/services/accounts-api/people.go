package main

import (
	"crypto/rand"
	"crypto/sha256"
	"encoding/base64"
	"encoding/hex"
	"encoding/json"
	"errors"
	"io/fs"
	"log"
	"os"
	"regexp"
	"slices"
	"strconv"
	"strings"
	"sync"
	"time"

	"github.com/gal-run/gal/products/gal/services/internal/api"
)

// The words of GitHub for what somebody may do in an organization.
const (
	admin  = "admin"
	member = "member"
)

// Team is an organization of GitHub, or one person alone.
type Team struct {
	ID   string `json:"id"`
	Name string `json:"name"`
	Role string `json:"role"`
}

// Session is one sign-in. It holds what GitHub said then, so it doesn't count for long.
type Session struct {
	// ID stays the same when the person takes another name at GitHub.
	ID    string    `json:"id"`
	Login string    `json:"login"`
	Team  string    `json:"team"`
	Teams []Team    `json:"teams"`
	Until time.Time `json:"until"`
}

// team is the one that the person looks at now.
func (s Session) team() Team {
	i := slices.IndexFunc(s.Teams, func(t Team) bool { return t.ID == s.Team })
	if i < 0 {
		return Team{}
	}
	return s.Teams[i]
}

// Key is what a computer shows when it sends for a team. The key itself isn't kept.
type Key struct {
	// ID is the sum of the key. Nobody can make the key out of it.
	ID   string    `json:"id"`
	Name string    `json:"name"`
	By   string    `json:"by"`
	At   time.Time `json:"at"`
	// Team is the name of the team at GitHub, which the invitation list has too.
	Team string `json:"team"`
}

// People keeps who is signed in and the keys of the teams, each as a small file.
type People struct {
	sessions, keys api.Folder
	// For is how long a sign-in counts.
	For time.Duration
	now func() time.Time
	// one lets a change of a sign-in wait for its end, so that what is over isn't written again.
	one *sync.Mutex
}

func secret() string {
	raw := make([]byte, 32)
	rand.Read(raw) // never fails
	return base64.RawURLEncoding.EncodeToString(raw)
}

func sum(text string) string {
	all := sha256.Sum256([]byte(text))
	return hex.EncodeToString(all[:])
}

func read[T any](file string) (one T, err error) {
	raw, err := os.ReadFile(file)
	if err == nil {
		err = json.Unmarshal(raw, &one)
	}
	return one, err
}

func write(folder api.Folder, name string, one any) error {
	raw, err := json.Marshal(one)
	if err != nil {
		return err
	}
	return folder.Write(folder.Path(name+".json"), raw)
}

// Begin keeps a new sign-in and gives the word that the browser shows from then on.
func (p People) Begin(who account, teams []Team) (string, error) {
	session := Session{ID: "github:" + strconv.FormatInt(who.ID, 10), Login: who.Login, Teams: teams, Until: p.now().Add(p.For).UTC().Truncate(time.Second)}
	// Where this team already works comes first.
	i := max(0, slices.IndexFunc(teams, func(t Team) bool { keys, _ := p.Keys(t.ID); return len(keys) > 0 }))
	session.Team = teams[i].ID
	word := secret()
	return word, write(p.sessions, sum(word), session)
}

// sweep takes the sign-ins away that are over.
func (p People) sweep() {
	p.one.Lock()
	defer p.one.Unlock()
	files, err := p.sessions.Entries()
	for _, file := range files {
		if old, bad := read[Session](p.sessions.Path(file.Name())); bad == nil && !old.Until.After(p.now()) {
			err = errors.Join(err, os.Remove(p.sessions.Path(file.Name())))
		}
	}
	if err != nil {
		log.Print(err)
	}
}

// Who says whose word this is, if it still counts.
func (p People) Who(word string) (Session, bool) {
	session, err := read[Session](p.sessions.Path(sum(word) + ".json"))
	if err != nil && !errors.Is(err, fs.ErrNotExist) {
		log.Print(err)
	}
	return session, err == nil && session.Until.After(p.now())
}

// Look changes the team that the person looks at. It can only be one that they are in.
func (p People) Look(word string, session Session, team string) error {
	p.one.Lock()
	defer p.one.Unlock()
	_, still := p.Who(word)
	session.Team = team
	if !still || session.team().ID == "" {
		return fs.ErrNotExist
	}
	return write(p.sessions, sum(word), session)
}

// End ends a sign-in at once.
func (p People) End(word string) error {
	p.one.Lock()
	defer p.one.Unlock()
	if err := os.Remove(p.sessions.Path(sum(word) + ".json")); !errors.Is(err, fs.ErrNotExist) {
		return err
	}
	return nil
}

// Keys are those of one team, the newest first.
func (p People) Keys(team string) ([]Key, error) {
	files, err := p.keys.For(team).Entries()
	all := []Key{}
	for _, file := range files {
		one, bad := read[Key](p.keys.For(team).Path(file.Name()))
		if bad != nil {
			log.Printf("%s: %v", file.Name(), bad)
			continue
		}
		all = append(all, one)
	}
	slices.SortFunc(all, func(a, b Key) int { return b.At.Compare(a.At) })
	return all, err
}

// NewKey makes a key. This is the only time that anybody sees it.
func (p People) NewKey(team Team, name, by string) (string, Key, error) {
	word := "gal_" + team.ID + "_" + secret()
	key := Key{sum(word), name, by, p.now().UTC().Truncate(time.Second), team.Name}
	return word, key, write(p.keys.For(team.ID), key.ID, key)
}

var aSum = regexp.MustCompile(`^[0-9a-f]{64}$`)

// Forget takes a key of this team away.
func (p People) Forget(team, id string) error {
	if !aSum.MatchString(id) {
		return fs.ErrNotExist
	}
	return os.Remove(p.keys.For(team).Path(id + ".json"))
}

// ForgetAll takes all keys of this team away.
func (p People) ForgetAll(team string) error {
	if !api.ValidTeam.MatchString(team) {
		return fs.ErrNotExist
	}
	return os.RemoveAll(string(p.keys.For(team)))
}

// TeamOf says which team a key is of. The name of the team in the key only says where to look.
func (p People) TeamOf(word string) (Team, bool) {
	rest, ok := strings.CutPrefix(word, "gal_")
	team, _, found := strings.Cut(rest, "_")
	if !ok || !found || !api.ValidTeam.MatchString(team) {
		return Team{}, false
	}
	key, err := read[Key](p.keys.For(team).Path(sum(word) + ".json"))
	return Team{ID: team, Name: key.Team}, err == nil
}
