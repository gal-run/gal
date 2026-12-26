//! What a command finds in the folders that it goes through. `tar --exclude=a`, `rsync --exclude=a`, `rg -g '!a'`, `git grep x ':!a'` and `find -name a` each read their
//! patterns in their own way, so each of them is followed here as the program does it. Where that isn't known, a file counts as found.

use super::lines::{Between, Sieve};
use super::{braces, is_letter, is_open, is_option, name, Join, Single, CLOSE, COMMA, DOLLAR, FINDS, OPEN, OWN, UNKNOWN};
use regex::Regex;

/// On a Mac, `tar` and `grep` are other programs than on Linux.
const MAC: bool = cfg!(target_os = "macos");
/// The options of `tar` that take the next word, as in `-C lib`, and the long ones.
const TAR: &str = "fCTXbgHIKLNVF";
const TAR_LONG: &[&str] = &[
    "file", "directory", "files-from", "exclude-from", "exclude", "exclude-tag", "exclude-tag-all", "exclude-tag-under", "exclude-ignore", "exclude-ignore-recursive", "transform", "xform", "strip-components", "owner", "group", "mode", "mtime", "newer", "after-date",
    "newer-mtime", "format", "blocking-factor", "record-size", "label", "use-compress-program", "listed-incremental", "level", "sort", "suffix", "checkpoint-action", "to-command", "rsh-command", "rmt-command", "tape-length", "info-script", "new-volume-script",
    "volno-file", "starting-file", "pax-option", "warning", "quoting-style", "index-file", "owner-map", "group-map", "add-file", "include",
];
const RSYNC: &str = "eBfTM@";
const RSYNC_LONG: &[&str] = &[
    "rsh", "exclude", "include", "exclude-from", "include-from", "files-from", "filter", "max-size", "min-size", "bwlimit", "port", "timeout", "contimeout", "log-file", "log-file-format", "partial-dir", "backup-dir", "suffix", "chmod", "chown", "usermap", "groupmap",
    "out-format", "info", "debug", "temp-dir", "compare-dest", "copy-dest", "link-dest", "password-file", "modify-window", "block-size", "rsync-path", "remote-option", "skip-compress", "compress-level", "compress-choice", "checksum-choice", "sockopts", "iconv",
    "max-delete", "stop-after", "stop-at", "write-batch", "read-batch", "only-write-batch", "protocol", "checksum-seed", "address", "config", "dparam", "outbuf", "copy-as", "early-input", "max-alloc",
];
pub const GREP: &str = "ABCDdefm";
pub const RG: &str = "ABCEMTdefgjmrt";
pub const RG_LONG: &[&str] = &["color", "colors", "maxdepth", "hostname-bin", "hyperlink-format", "generate", "dfa-size-limit", "regex-size-limit"];
const AG: &str = "ABCGWmp";
pub const GREP_LONG: &[&str] = &[
    "after-context", "before-context", "binary-files", "context", "context-separator", "devices", "directories", "encoding", "engine", "exclude", "exclude-dir", "exclude-from", "file", "field-context-separator", "field-match-separator",
    "glob", "iglob", "ignore-file", "include", "label", "max-columns", "max-count", "max-depth", "max-filesize", "path-separator", "pre", "pre-glob", "regexp", "replace", "sort", "sortr", "threads", "type", "type-add", "type-clear", "type-not",
];
/// The tests of `find` that nobody can answer without a look at the file, with one word after them and without.
const ASKS_ONE: &[&str] = &[
    "-size", "-mtime", "-mmin", "-atime", "-amin", "-ctime", "-cmin", "-anewer", "-cnewer", "-user", "-group", "-uid", "-gid", "-perm", "-links", "-inum", "-samefile", "-lname", "-ilname", "-regex", "-iregex", "-fstype", "-used", "-context", "-xtype", "-flags", "-Btime", "-Bmin",
];
const ASKS: &[&str] = &["-empty", "-readable", "-writable", "-executable", "-nouser", "-nogroup"];
/// What `find` can be told without asking anything.
const TELLS: &[&str] = &["-true", "-quit", "-mount", "-xdev", "-noleaf", "-daystart", "-warn", "-nowarn", "-ignore_readdir_race", "-noignore_readdir_race"];

/// How a command calls a file that it finds, when it looks whether a pattern fits.
#[derive(Debug, Default, Clone, Copy, PartialEq)]
enum Names {
    /// As its place is written: `./a` in `.`, and `lib/a` in `lib`.
    #[default]
    Written,
    /// The same without `./` and without the first `/`, as `zip` keeps it.
    Bare,
    /// From the folder that is copied, as `rsync` does.
    Inside,
    /// From the folder in which the command runs.
    Here,
    /// Without its folder, as `ls` does.
    Alone,
}

/// What a command says about some names: it takes them, or it leaves them out.
#[derive(Debug, Clone)]
struct Choice {
    take: bool,
    files: bool,
    folders: bool,
    /// Without one it fits every name.
    fits: Option<Regex>,
}

impl Choice {
    /// `before` and `after` have to stand around the pattern. One that takes may fit more names than the command means. One that leaves out has to be exact, or it
    /// doesn't count.
    fn new(take: bool, before: &str, pattern: &str, after: &str, stops: bool) -> Option<Self> {
        let (text, exact) = expression(pattern, stops);
        let fits = Regex::new(&format!("(?s){before}{text}{after}")).ok();
        (take || exact && fits.is_some()).then_some(Choice { take, files: true, folders: true, fits })
    }

    /// Only the last part of the name counts, as in `grep --exclude=a`. No such part has a `/` in it.
    fn last(take: bool, pattern: &str) -> Option<Self> {
        let pattern = if take { name(pattern) } else { pattern };
        (!pattern.contains('/')).then(|| Choice::new(take, r"(?:\A|/)", pattern, r"\z", true)).flatten()
    }

    fn files(self) -> Self {
        Choice { folders: false, ..self }
    }

    fn folders(self) -> Self {
        Choice { files: false, ..self }
    }

    fn says(&self, name: &str, folder: bool) -> Option<bool> {
        let about = if folder { self.folders } else { self.files };
        (about && self.fits.as_ref().is_none_or(|fits| fits.is_match(name))).then_some(self.take)
    }
}

/// A pattern as an expression, and whether that is exact: each program has its own list of what `[a-z]` is, so it counts as any character. If `*` stops at a `/`,
/// `**` goes on.
fn expression(pattern: &str, stops: bool) -> (String, bool) {
    let (one, many) = if stops { ("[^/]", "[^/]*") } else { (".", ".*") };
    let (mut out, mut exact, mut rest) = (String::new(), true, pattern);
    while let Some(c) = rest.chars().next() {
        let mut long = c.len_utf8();
        let class = || rest.char_indices().skip(if rest[1..].starts_with(['!', '^']) { 3 } else { 2 }).find(|(_, c)| *c == ']').map(|(n, _)| n + 1);
        match c {
            '*' if stops && rest.starts_with("**/") && (out.is_empty() || out.ends_with('/')) => {
                out += "(?:.*/)?";
                long = 3;
            }
            '*' if stops && rest.starts_with("**") => {
                out += ".*";
                long = rest.len() - rest.trim_start_matches('*').len();
            }
            '*' => out += many,
            '?' => out += one,
            '[' => match class() {
                Some(n) => (long, exact) = ({ out += one; n }, false),
                None => out += r"\[",
            },
            '\\' => (exact, out) = (false, out + r"\\?"),
            // What the shell fills in, and what the reader keeps for later, can be anything.
            '$' => {
                (exact, out) = (false, out + ".*");
                long += rest[1..].chars().take_while(|c| is_letter(*c)).count();
            }
            DOLLAR => out += r"\$",
            c if OWN.contains(&c) => (exact, out) = (false, out + ".*"),
            c => out += &regex::escape(c.encode_utf8(&mut [0; 4])),
        }
        rest = &rest[long..];
    }
    (out, exact)
}

/// What a search does with a file or a folder that it meets.
#[derive(Debug, Default, Clone, Copy, PartialEq)]
pub struct Seen {
    /// It takes it.
    pub takes: bool,
    /// It goes into this folder.
    pub enters: bool,
    /// It asked for this name, so it takes it also if git ignores it.
    pub asked: bool,
}

/// Which of the names that it lists a program wants.
#[derive(Debug, Default, Clone)]
pub enum Wish {
    #[default]
    Any,
    Fits(Regex),
    Not(Regex),
    All(Vec<Wish>),
    One(Vec<Wish>),
}

impl Wish {
    /// Those that all of these want.
    pub fn all(mut all: Vec<Wish>) -> Self {
        all.retain(|one| !matches!(one, Wish::Any));
        if all.is_empty() { Wish::Any } else { Wish::All(all) }
    }

    /// Those that one of these wants.
    pub fn one(all: Vec<Wish>) -> Self {
        if all.iter().any(|one| matches!(one, Wish::Any)) { Wish::Any } else { Wish::One(all) }
    }

    fn takes(&self, name: &str) -> bool {
        match self {
            Wish::Any => true,
            Wish::Fits(one) => one.is_match(name),
            Wish::Not(one) => !one.is_match(name),
            Wish::All(all) => all.iter().all(|one| one.takes(name)),
            Wish::One(all) => all.iter().any(|one| one.takes(name)),
        }
    }
}

/// What a command does with a link that it meets in a folder.
#[derive(Debug, Default, Clone, Copy, PartialEq)]
pub enum Links {
    /// It hands on its name, and who opens that opens the file to which it leads.
    #[default]
    Named,
    /// It leaves it out, or keeps it as a link.
    Kept,
    /// To it, a link is what it leads to, also a folder.
    Followed,
}

/// How a command looks through files and folders.
#[derive(Debug, Default, Clone)]
pub struct Search {
    /// Where it looks, and whether nobody knows one of these places.
    pub places: Vec<String>,
    pub anywhere: bool,
    /// The files with the words that it looks for, or with what it leaves out.
    pub lists: Vec<String>,
    /// Into folders too? And if so, only to what lies in the place itself?
    pub deep: bool,
    pub flat: bool,
    names: Names,
    /// The first of these that fits a name decides. What none of them fits is taken if `others`.
    choices: Vec<Choice>,
    others: bool,
    /// Do they decide about a place that the command names, too?
    own: bool,
    find: Option<Find>,
    /// What `grep` and the like do with the names that it tells, one after the other, and what stands between these.
    lines: Vec<Sieve>,
    between: Between,
    pub links: Links,
    wish: Wish,
    /// Does it open files whose name begins with a dot, those that git ignores, and those that git doesn't know?
    pub dots: bool,
    pub ignored: bool,
    pub new: bool,
    /// Only those that git doesn't know, as `git ls-files -o` tells them?
    pub loose: bool,
}

impl Search {
    /// Everything in these places.
    pub fn all(places: Vec<String>) -> Self {
        Search { places, deep: true, others: true, dots: true, ignored: true, new: true, ..Search::default() }
    }

    /// The same, but a link stays a link.
    pub fn without_links(self) -> Self {
        Search { links: Links::Kept, ..self }
    }

    /// The same, and a link is what it leads to if `follows`.
    fn with_links(self, follows: bool) -> Self {
        Search { links: if follows { Links::Followed } else { Links::Kept }, ..self }
    }

    /// All files that end like this.
    pub fn only(ends: &[&str]) -> Self {
        Search { choices: ends.iter().filter_map(|end| Choice::last(true, &format!("*.{end}"))).map(Choice::files).collect(), others: false, ..Search::all(Vec::new()) }
    }

    /// What a program wants of all that lies in a place.
    pub fn wished(wish: Wish) -> Self {
        Search { wish, ..Search::all(Vec::new()) }
    }

    /// Does it call a file `a`, and not `./a`?
    pub fn is_bare(&mut self, bare: bool) {
        self.names = if bare { Names::Bare } else { Names::Written };
    }

    /// A name as `rg -g` reads it, such as `*.ts` or `!lib/**`. With a `/` it begins in the folder in which `rg` runs. The last one that fits decides. If `small`,
    /// `A` and `a` are the same.
    pub fn glob(&mut self, glob: &str, small: bool) {
        self.names = Names::Here;
        // `*.{ts,tsx}` means several.
        for glob in braces(&glob.replace('{', &OPEN.to_string()).replace(',', &COMMA.to_string()).replace('}', &CLOSE.to_string())).unwrap_or(vec!["*".into()]) {
            let (take, name) = glob.strip_prefix('!').map_or((true, glob.as_str()), |not| (false, not));
            let whole = name.trim_end_matches('/');
            let before = [["", "(?i)"][usize::from(small)], if whole.contains('/') { r"\A" } else { r"(?:\A|/)" }].concat();
            let choice = Choice::new(take, &before, whole.trim_start_matches('/'), r"\z", true);
            self.choices.splice(0..0, choice.map(|c| if whole.len() < name.len() { c.folders() } else { c }));
            self.others &= !take;
        }
    }

    /// `'*.ts' lib ':!lib/a'` as `git` reads it: a file has to fit one of those without `!`, and none of the others.
    fn paths(&mut self, all: &[&str]) {
        let is_pattern = |path: &str| path.contains(['*', '?', '[', '\\']);
        let choice = |take: bool, path: &str| {
            let path = path.trim_start_matches("./");
            match path.strip_suffix('/') {
                _ if ["", "."].contains(&path) => vec![Some(Choice { take, files: true, folders: true, fits: None })],
                _ if is_pattern(path) => vec![Choice::new(take, r"\A", path, r"\z", false).map(Choice::files)],
                Some(folder) => vec![Choice::new(take, r"\A", folder, r"\z", false).map(Choice::folders), Choice::new(take, r"\A", folder, "/", false).map(Choice::files)],
                None => vec![Choice::new(take, r"\A", path, r"(?:/|\z)", false)],
            }
        };
        let (mut wanted, mut not) = (Vec::new(), Vec::new());
        for path in all {
            match [":!", ":^", ":(exclude)"].iter().find_map(|s| path.strip_prefix(s)) {
                // `:!/a` and `:!(icase)a` say more than this knows.
                Some(path) => not.extend(Some(path).filter(|p| !p.starts_with(['/', '(', ':', '!', '^']))),
                // `:/a` begins at the top of the repository.
                None if path.starts_with(':') => self.anywhere = true,
                None => wanted.push(*path),
            }
        }
        (self.names, self.own) = (Names::Here, true);
        self.choices.extend(not.into_iter().flat_map(|p| choice(false, p)).flatten());
        if wanted.iter().any(|p| is_pattern(p)) {
            self.choices.extend(wanted.into_iter().flat_map(|p| choice(true, p)).flatten().map(Choice::files));
            self.others = false;
        } else {
            self.places = wanted.into_iter().map(String::from).collect();
        }
    }

    /// How the names begin that it gives to what is in a place that is written like this.
    pub fn lead(&self, place: &str) -> String {
        let last = place.trim_end_matches('/').rsplit('/').next().unwrap_or_default();
        let mut bare = place;
        while let Some(rest) = bare.strip_prefix("./") {
            bare = rest.trim_start_matches('/');
        }
        let lead = match self.names {
            Names::Written | Names::Alone => place,
            Names::Inside if place.ends_with('/') || [".", ".."].contains(&last) => "",
            Names::Inside => last,
            Names::Bare | Names::Here if bare == "." => "",
            Names::Bare => bare.trim_start_matches('/'),
            Names::Here => bare,
        };
        if lead.is_empty() || lead.ends_with('/') { lead.into() } else { format!("{lead}/") }
    }

    /// Does it leave out each file that a pattern can name in its place? `lead` is what it writes before the names there. This needs no look at the files.
    pub fn leaves_out(&self, lead: &str, pattern: &str) -> bool {
        // What can stand for `*`: nothing, a name, a folder, and one with a name in it. No option names one like this.
        ["", "gal7q", "gal7q/", "gal7q/gal7q"].iter().all(|any| {
            let name = pattern.replace("**", "*").replace('*', any).replace('?', "7");
            let (called, deep) = (format!("{lead}{name}"), name.matches('/').count());
            let enters = |(depth, (n, _)): (usize, (usize, &str))| self.sees(&called[..lead.len() + n], 'd', depth + 1).enters;
            !name.match_indices('/').enumerate().all(enters) || !self.sees(&called, 'f', deep + 1).takes
        })
    }

    /// Is it one of `find`?
    pub fn is_find(&self) -> bool {
        self.find.is_some()
    }

    /// Does it call what it finds by its way from the folder in which it runs?
    pub fn is_seen_from_here(&self) -> bool {
        self.names == Names::Here
    }

    /// Does it tell the names in a folder without the folder?
    pub fn is_alone(&self) -> bool {
        self.names == Names::Alone
    }

    /// Does it leave out the name of any file or folder?
    pub fn chooses(&self) -> bool {
        self.find.is_some() || !self.choices.is_empty() || !self.lines.is_empty() || !matches!(self.wish, Wish::Any)
    }

    /// Does it look only at what another search has found, as in `find . | xargs grep -l a`? Then the sign for that.
    pub fn is_about(&self) -> Option<&str> {
        let [place] = &self.places[..] else { return None };
        Some(place.as_str()).filter(|p| p.starts_with(|c| FINDS.contains(&c)) && p.chars().count() == 1)
    }

    /// Only those of its names that a filter behind it lets through, such as `grep -v '\.env'`. If that isn't clear, it counts as if all came through.
    pub fn through(&mut self, filter: &Single) {
        if let Some((from, to)) = filter.turns() {
            self.between = if self.between == from { to } else { self.between };
        } else if self.between == filter.splits() {
            self.lines.extend(filter.keeps());
        }
    }

    /// What it does with a file (`f`), a folder (`d`) or a link (`l`) with this name, so many folders below its place.
    pub fn sees(&self, called: &str, kind: char, depth: usize) -> Seen {
        let called = if called.len() > 1 { called.trim_end_matches('/') } else { called };
        let mut line = called;
        let told = self.lines.iter().all(|sieve| match sieve {
            Sieve::Fits(takes, pattern) => pattern.is_match(line) == *takes,
            Sieve::Bare => {
                line = line.strip_prefix("./").unwrap_or(line);
                true
            }
        });
        let told = told && (depth == 0 || self.wish.takes(called));
        if let Some(find) = &self.find {
            let seen = find.sees(called, kind, depth);
            return Seen { takes: seen.takes && told, ..seen };
        }
        let folder = kind == 'd';
        if self.names == Names::Alone {
            let named = depth == 0 && (!folder || self.own);
            let inside = depth == 1 && (self.dots || !called.starts_with('.')) && self.choices.iter().all(|c| c.says(called, folder).is_none());
            return Seen { takes: told && (named || inside), enters: folder && depth == 0 && !self.own, asked: false };
        }
        let said = self.choices.iter().filter(|_| depth > 0 || (self.own && !called.is_empty())).find_map(|c| c.says(called, folder));
        let shown = depth == 0 || self.dots || !name(called).starts_with('.');
        Seen { takes: told && !folder && said.unwrap_or(shown && (self.others || depth == 0 && !self.own)), enters: folder && said.unwrap_or(shown) && (depth == 0 || !self.flat), asked: said == Some(true) && self.names == Names::Here && !self.own }
    }
}

/// The options of a command with their values, and its other words with no name before them. `letters` and `long` say which options take the next word. Many programs
/// take the beginning of a long one too, if it is clear which one is meant.
pub fn options<'a>(words: impl Iterator<Item = &'a str>, letters: &str, long: &[&'a str]) -> Vec<(&'a str, &'a str)> {
    let (mut out, mut words) = (Vec::new(), words);
    let whole = |option: &'a str| {
        let mut all = long.iter().filter(|l| option.len() > 2 && l.starts_with(option));
        // `--checkpoint` of `tar` is an option of its own, and takes no word.
        if long.contains(&option) || option == "checkpoint" { option } else { all.next().filter(|_| all.next().is_none()).copied().unwrap_or(option) }
    };
    while let Some(word) = words.next() {
        if word == "--" {
            out.extend(words.by_ref().map(|w| ("", w)));
        } else if let Some(option) = word.strip_prefix("--") {
            out.push(match option.split_once('=') {
                Some((option, value)) => (whole(option), value),
                None => (whole(option), if long.contains(&whole(option)) { words.next().unwrap_or_default() } else { "" }),
            });
        } else if is_option(word) {
            let all = &word[1..];
            let end = all.char_indices().find(|(_, c)| letters.contains(*c)).map_or(all.len(), |(n, _)| n);
            out.extend(all[..end].char_indices().map(|(n, c)| (&all[n..n + c.len_utf8()], "")));
            if end < all.len() {
                let (letter, rest) = all.split_at(end + 1);
                out.push((&letter[end..], if rest.is_empty() { words.next().unwrap_or_default() } else { rest }));
            }
        } else {
            out.push(("", word));
        }
    }
    out
}

impl Single {
    /// What it looks through, if it is a command that does that. The word for what it searches is none of its places.
    pub fn search(&self) -> Option<Search> {
        match self.head() {
            // On a Mac, `cp -r` isn't `cp -R`: it follows links.
            "cp" if self.flag(&['r', 'R', 'a'], &["recursive", "archive"]) => Some(Search::all(self.sources()).with_links(self.flag(if MAC { &['L', 'r'] } else { &['L'] }, &["dereference"]))),
            "scp" => Some(Search::all(self.sources()).with_links(true)),
            "rsync" => Some(self.synced()),
            "tar" => self.packed(),
            "zip" => Some(self.zipped()),
            "diff" if self.flag(&['r'], &["recursive"]) => {
                let all = options(self.rest(1), "xXFICUWS", &["exclude", "exclude-from"]);
                let mut out = Search::all(all.iter().filter(|(n, _)| n.is_empty()).map(|(_, w)| w.to_string()).collect()).with_links(!all.iter().any(|(n, _)| *n == "no-dereference"));
                out.choices = all.iter().filter(|(n, _)| ["x", "exclude"].contains(n)).filter_map(|(_, w)| Choice::last(false, w)).collect();
                Some(out)
            }
            "rg" if self.lists_all() => Some(Search::default()),
            "rg" | "ag" | "ack" | "grep" | "egrep" | "fgrep" => Some(self.searched(1).0),
            "git" if self.git_does() == "grep" => Some(self.searched(self.git()? + 1).0),
            _ => None,
        }
    }

    /// `rg --files` tells names and opens nothing. What `-e` takes, or what stands after `--`, is no such option.
    fn lists_all(&self) -> bool {
        options(self.rest(1), RG, &[GREP_LONG, RG_LONG].concat()).iter().any(|(n, _)| *n == "files")
    }

    /// The files whose names it tells, if that is all that it says: `find`, `git ls-files`, `rg --files`, and `grep -l` for those that it looks through.
    pub fn tells(&self) -> Option<Search> {
        match self.head() {
            "find" if self.words.iter().any(|w| ["-exec", "-execdir", "-ok", "-okdir", "-printf", "-ls"].contains(&w.as_str())) => None,
            "find" => Some(self.finds(PRINTS)),
            "git" if self.git_does() == "ls-files" => {
                let all = options(self.rest(self.git()? + 1), "xX", &["exclude", "exclude-from", "exclude-per-directory", "with-tree", "format"]);
                let has = |names: &[&str]| all.iter().any(|(n, _)| names.contains(n));
                // These say more than a name.
                if has(&["s", "t", "v", "f", "u", "stage", "unmerged", "eol", "debug", "format"]) {
                    return None;
                }
                let new = has(&["o", "others"]);
                let loose = new && !has(&["c", "cached"]);
                let between = if has(&["z"]) { Between::Zeros } else { Between::Lines };
                let mut out = Search { new, loose, between, ignored: !new || !has(&["exclude-standard"]), ..Search::all(Vec::new()) };
                out.paths(&all.iter().filter(|(n, _)| n.is_empty()).map(|(_, w)| *w).collect::<Vec<_>>());
                if out.places.is_empty() {
                    out.places.push(".".into());
                }
                Some(out)
            }
            "rg" | "ag" | "ack" | "grep" | "egrep" | "fgrep" => Some(self.searched(1)).filter(|(_, names)| *names).map(|(search, _)| search),
            "git" if self.git_does() == "grep" => Some(self.searched(self.git()? + 1)).filter(|(_, names)| *names).map(|(search, _)| search),
            "ls" => self.listed(),
            _ => None,
        }
    }

    /// `ls -A a` tells what lies in `a`, and of a file its own name.
    fn listed(&self) -> Option<Search> {
        let long = ["ignore", "hide", "width", "tabsize", "format", "sort", "time", "time-style", "block-size", "indicator-style", "quoting-style"];
        let all = options(self.rest(1), if MAC { "D" } else { "IwT" }, &long);
        let has = |names: &[&str]| all.iter().any(|(n, _)| names.contains(n));
        // It writes the names of the folders between them.
        if has(&["R", "recursive"]) {
            return None;
        }
        let between = if has(&["zero"]) { Between::Zeros } else { Between::Lines };
        let mut out = Search { names: Names::Alone, flat: true, between, own: has(&["d", "directory"]), dots: has(&["a", "all", "A", "almost-all", "f"]), ..Search::all(all.iter().filter(|(n, _)| n.is_empty()).map(|(_, w)| w.to_string()).collect()) };
        out.choices = all.iter().filter(|(n, _)| ["I", "ignore"].contains(n)).filter_map(|(_, pattern)| Choice::last(false, pattern)).collect();
        if out.places.is_empty() {
            out.places.push(".".into());
        }
        Some(out)
    }

    pub fn rest(&self, from: usize) -> impl Iterator<Item = &str> {
        self.words.iter().skip(from).map(String::as_str)
    }

    /// Where `cp` and its like put what they take, if an option says it, as in `cp -t b a`. And their other words.
    pub fn into_and_from(&self) -> (Option<String>, Vec<String>) {
        let is_into = |n: &str| n == "t" || n.len() > 2 && "target-directory".starts_with(n);
        let long: Vec<&str> = self.words.iter().filter_map(|w| w.strip_prefix("--")).filter(|n| is_into(n)).chain(["suffix", "mode", "owner", "group"]).collect();
        let all = match self.head() {
            "scp" => options(self.rest(1), "cFiloPSXDJ", &[]),
            "rsync" => options(self.rest(1), RSYNC, RSYNC_LONG),
            _ => options(self.rest(1), "tSmog", &long),
        };
        let into = all.iter().find(|(n, _)| is_into(n) && !["scp", "rsync"].contains(&self.head())).map(|(_, w)| w.to_string());
        (into, all.iter().filter(|(n, _)| n.is_empty()).map(|(_, w)| w.to_string()).collect())
    }

    /// What `cp` and its like take, without the place that they put it into.
    pub fn sources(&self) -> Vec<String> {
        let (into, mut all) = self.into_and_from();
        if into.is_none() {
            all.pop();
        }
        all
    }

    /// The first pattern that fits decides, and one with a `/` in front begins in the folder that is copied.
    fn synced(&self) -> Search {
        let follows = self.flag(&['L', 'k'], &["copy-links", "copy-unsafe-links", "copy-dirlinks"]);
        let mut out = Search { names: Names::Inside, own: true, ..Search::all(self.sources()) }.with_links(follows);
        let anything = || Choice { take: true, files: true, folders: true, fits: None };
        for (option, value) in options(self.rest(1), RSYNC, RSYNC_LONG) {
            let (take, pattern) = match option {
                "exclude" | "include" => match value.split_once(' ') {
                    Some((sign @ ("-" | "+"), pattern)) => (sign == "+", pattern),
                    _ => (option == "include", value),
                },
                "filter" | "f" => match value.split_once([' ', '_']) {
                    Some(("-" | "exclude", pattern)) => (false, pattern),
                    Some(("+" | "include", pattern)) => (true, pattern),
                    // These are about what is deleted at the other end.
                    Some(("P" | "protect" | "R" | "risk", _)) => continue,
                    // Nobody knows what stands in a file with more of them, so what comes after it may count for nothing.
                    _ => {
                        out.choices.push(anything());
                        continue;
                    }
                },
                "exclude-from" | "include-from" => {
                    out.lists.push(value.into());
                    out.choices.push(anything());
                    continue;
                }
                // It takes only what stands in there, and what comes from another command is counted there.
                "files-from" => {
                    out.lists.push(value.into());
                    out.places.clear();
                    continue;
                }
                "F" => {
                    out.choices.push(anything());
                    continue;
                }
                "R" | "relative" => {
                    out.names = Names::Bare;
                    continue;
                }
                _ => continue,
            };
            if pattern == "!" {
                out.choices.clear();
                continue;
            }
            // `a/***` is the folder and all that is in it.
            let (whole, after) = pattern.strip_suffix("/***").map_or((pattern.trim_end_matches('/'), r"\z"), |folder| (folder, r"(?:/|\z)"));
            let before = if whole.starts_with('/') { r"\A" } else { r"(?:\A|/)" };
            let choice = Choice::new(take, before, whole.trim_start_matches('/'), after, true);
            out.choices.extend(choice.map(|c| if pattern.ends_with('/') { c.folders() } else { c }));
        }
        out
    }

    /// The words of `tar`. In `tar czfC a.tgz lib .`, the letters take the next words, one after the other.
    fn tar_words(&self) -> Vec<String> {
        let mut words: Vec<String> = self.words[1..].to_vec();
        if words.first().is_some_and(|w| !w.starts_with('-')) {
            let first = words.remove(0);
            let given: Vec<String> = first.chars().map(|c| format!("-{c}{}", if TAR.contains(c) && !words.is_empty() { words.remove(0) } else { String::new() })).collect();
            words.splice(0..0, given);
        }
        words
    }

    /// The programs that its options name and that it then starts, as `tar --to-command=a` and `rg --pre a` do.
    pub fn programs(&self) -> Vec<String> {
        let rg = [GREP_LONG, RG_LONG].concat();
        let (letters, long, naming): (&str, &[&str], &[&str]) = match self.head() {
            "tar" => (TAR, TAR_LONG, &["I", "F", "use-compress-program", "to-command", "checkpoint-action", "rsh-command", "rmt-command", "info-script", "new-volume-script"]),
            "rg" => (RG, &rg, &["pre", "hostname-bin"]),
            "sort" => ("kotST", &["compress-program"], &["compress-program"]),
            "man" => ("P", &["pager"], &["P", "pager", "html"]),
            _ => return Vec::new(),
        };
        let words = if self.head() == "tar" { self.tar_words() } else { self.words[1..].to_vec() };
        let words: Vec<String> = words.into_iter().map(|word| self.in_full(word, naming)).collect();
        let named = options(words.iter().map(String::as_str), letters, long).into_iter().filter(|(n, value)| naming.contains(n) && !value.is_empty());
        named
            .filter_map(|(name, value)| match name {
                "checkpoint-action" => value.strip_prefix("exec=").map(String::from),
                // `rg` gives its program each file that it looks through.
                "pre" => Some(format!("{value} {UNKNOWN}")),
                _ => Some(value.into()),
            })
            .collect()
    }

    /// The start of a long option stands for it too, as `--co` does for `--compress-program`. `--checkpoint` is an option of its own.
    fn in_full(&self, word: String, naming: &[&str]) -> String {
        // The browser of `man -Hb` is joined to the letter, also in `-aHb`. After a letter that takes a word, as in `-PHb`, `H` belongs to the word.
        let joined = word.strip_prefix('-').filter(|w| !w.starts_with('-') && self.head() == "man").and_then(|w| w.split_once('H'));
        if let Some((_, browser)) = joined.filter(|(before, browser)| !browser.is_empty() && !before.contains(['C', 'E', 'L', 'M', 'P', 'R', 'S', 'T', 'X', 'e', 'm', 'p', 'r', 's'])) {
            return format!("--html={browser}");
        }
        let Some(option) = word.strip_prefix("--") else { return word };
        let start = option.split('=').next().unwrap_or_default();
        match naming.iter().find(|name| name.len() > 1 && name.starts_with(start)) {
            Some(name) if !start.is_empty() && start != "checkpoint" => format!("--{name}{}", &option[start.len()..]),
            _ => word,
        }
    }

    /// `*` goes across `/`, and a folder goes with all that is in it. A pattern counts from any part of the name on.
    fn packed(&self) -> Option<Search> {
        let words = self.tar_words();
        let all = options(words.iter().map(String::as_str), TAR, TAR_LONG);
        let is = |names: &[&str]| all.iter().any(|(n, _)| names.contains(n) || n.len() > 2 && names.iter().any(|name| name.starts_with(n)));
        // If it doesn't put files into an archive, it opens the archive only.
        if !self.has_unknown() && !is(&["c", "r", "u", "A", "create", "append", "update", "concatenate", "catenate"]) {
            return None;
        }
        let follows = is(if MAC { &["h", "dereference", "L", "H"] } else { &["h", "dereference"] });
        let mut out = Search { own: true, ..Search::all(all.iter().filter(|(n, _)| n.is_empty()).map(|(_, w)| w.to_string()).collect()) }.with_links(follows);
        out.lists = all.iter().filter(|(n, _)| ["T", "X", "files-from", "exclude-from"].contains(n)).map(|(_, w)| w.to_string()).collect();
        out.places.extend(all.iter().filter(|(n, _)| ["add-file", "owner-map", "group-map"].contains(n)).map(|(_, w)| w.to_string()));
        // What it leaves out counts only for the places after it. Some options give the signs another meaning.
        let odd = is(&["anchored", "no-wildcards", "no-wildcards-match-slash", "ignore-case"]);
        for (_, pattern) in all.iter().take_while(|(n, _)| !n.is_empty()).filter(|(n, _)| *n == "exclude" && !odd) {
            // With a `/` at its end it fits nothing, and on a Mac one that begins with `*/` doesn't fit what lies at the top.
            let counts = !pattern.ends_with('/') && !(MAC && pattern.starts_with('*') && pattern.contains('/'));
            out.choices.extend(Some(pattern).filter(|_| counts).and_then(|p| Choice::new(false, r"(?:\A|/)", p, r"(?:/|\z)", false)));
        }
        Some(out)
    }

    /// `zip -r a.zip . -x 'lib/*' -i '*.ts'`: the lists end at the next option, and a pattern has to fit the whole name.
    fn zipped(&self) -> Search {
        let from_here = self.flag(&['R'], &["recurse-patterns"]);
        let deep = from_here || self.flag(&['r'], &["recurse-paths"]);
        // `-y` keeps links. But `-Pmy` is a password, and `-lfy` a file for messages. So only these letters count, none of which begins something longer, and
        // nothing behind another option.
        let plain = |w: &&str| ["--symlinks", "--recurse-paths", "--quiet"].contains(w) || w[1..].chars().all(|c| "0123456789ryqjvXDoum".contains(c));
        let follows = !self.rest(1).filter(|w| is_option(w)).take_while(plain).any(|w| w.contains('y'));
        let (mut free, mut out, mut list, mut skip) = (Vec::new(), Search { names: Names::Bare, own: true, deep, ..Search::all(Vec::new()) }.with_links(follows), None, false);
        for word in self.rest(1) {
            let mut pattern = Some(word);
            if is_option(word) {
                let given = [("-x", false), ("--exclude", false), ("-i", true), ("--include", true)].into_iter().find_map(|(n, take)| word.strip_prefix(n).filter(|r| !n.starts_with("--") || r.is_empty() || r.starts_with('=')).map(|r| (take, r)));
                list = given.map(|(take, _)| take);
                pattern = given.map(|(_, rest)| rest.trim_start_matches('=')).filter(|r| !r.is_empty());
                skip = ["-b", "-t", "-tt", "-n", "-P", "-O", "-s", "-lf", "-TT", "--out", "--password", "--suffixes", "--temp-path"].contains(&word);
                out.others &= list != Some(true);
            } else if std::mem::take(&mut skip) || word == "@" {
                (pattern, list) = (None, None);
            }
            match (list, pattern) {
                (Some(take), Some(pattern)) if pattern.starts_with('@') => {
                    out.lists.push(pattern[1..].into());
                    out.others |= take;
                }
                (Some(take), Some(pattern)) => out.choices.extend(Choice::new(take, r"\A", pattern, r"\z", false).map(Choice::files)),
                (None, Some(place)) => free.push(place.to_string()),
                _ => {}
            }
        }
        // What is left out isn't taken, whatever else it fits. The first word is the archive.
        out.choices.sort_by_key(|c| c.take);
        // With `-R` its other words are patterns for all that lies below.
        out.places = if from_here { vec![".".into()] } else { free.into_iter().skip(1).collect() };
        out
    }

    /// `grep`, `rg`, `ag` and `git grep`, and whether they only say the names of the files. `from` is where their own words begin.
    fn searched(&self, from: usize) -> (Search, bool) {
        let (rg, git, ag) = (self.head() == "rg", self.head() == "git", self.head() == "ag");
        let own = self.head().ends_with("grep");
        let (letters, more): (&str, &[&str]) = if rg { (RG, RG_LONG) } else if ag { (AG, &["ignore", "ignore-dir", "depth", "pager", "file-search-regex", "path-to-ignore", "workers"]) } else { (GREP, &[]) };
        let all = options(self.rest(from), letters, &[GREP_LONG, more].concat());
        let into = |(n, v): &(&str, &str)| ["r", "R"].contains(n) || n.len() > 2 && ["recursive", "dereference-recursive"].iter().any(|l| l.starts_with(n)) || ["d", "directories"].contains(n) && *v == "recurse";
        let tells = |(n, _): &(&str, &str)| *n == "l" || *n == "L" && !rg || n.starts_with("files-with") || *n == "name-only";
        let (files, names) = (rg && self.lists_all(), all.iter().any(tells));
        let mut out = Search { deep: !own || self.has_odd_option() || all.iter().any(into), others: true, own, dots: !rg && !ag, ignored: !rg && !ag, new: !git, ..Search::default() }.with_links(false);
        let small = all.iter().any(|(n, _)| *n == "glob-case-insensitive");
        let (mut given, mut freely, mut first, mut paths) = (false, 0, None, Vec::new());
        for (option, value) in all {
            match option {
                "" => paths.push(value),
                "e" | "regexp" => given = true,
                "f" if ag => out.links = Links::Followed,
                "f" | "file" => {
                    given = true;
                    out.lists.push(value.into());
                }
                // Of several that fit, the last one counts. What none of them fits is searched, unless the first one says what to take.
                "include" | "exclude" if own => {
                    let take = option == "include";
                    first.get_or_insert(take);
                    out.choices.splice(0..0, Choice::last(take, value).map(Choice::files));
                }
                "exclude-dir" if own && !(MAC && value.ends_with('/')) => out.choices.splice(0..0, Choice::last(false, value.trim_end_matches('/')).map(Choice::folders)).for_each(drop),
                "ignore-dir" => out.choices.extend(Choice::last(false, value.trim_end_matches('/')).map(Choice::folders)),
                "ignore" => out.choices.extend(Choice::last(false, value)),
                "g" | "glob" | "iglob" if rg => out.glob(value, small || option == "iglob"),
                "exclude-from" | "ignore-file" => out.lists.push(value.into()),
                "hidden" | "." => out.dots = true,
                "R" | "S" if own => out.links = Links::Followed,
                n if own && n.len() > 2 && ["dereference-recursive", "dereference-files"].iter().any(|l| l.starts_with(n)) => out.links = Links::Followed,
                "L" if rg => out.links = Links::Followed,
                n if n.len() > 1 && "follow".starts_with(n) => out.links = Links::Followed,
                "Z" if own => out.between = Between::Zeros,
                "0" if rg || ag => out.between = Between::Zeros,
                "z" if git => out.between = Between::Zeros,
                "null" | "print0" => out.between = Between::Zeros,
                "u" | "unrestricted" if rg || ag => freely += 1,
                "no-ignore" | "no-ignore-vcs" if rg => out.ignored = true,
                "skip-vcs-ignores" | "U" if ag => out.ignored = true,
                "untracked" => (out.new, out.ignored) = (true, false),
                "no-index" | "no-exclude-standard" => (out.new, out.ignored) = (true, true),
                // It tells the kinds of files, and opens none.
                "type-list" if rg => return Default::default(),
                _ => {}
            }
        }
        out.others = first != Some(true) && out.others;
        // `rg -u` opens what git ignores too, and `rg -uu` every file.
        out.ignored |= freely > 0;
        out.dots |= freely > usize::from(rg);
        if !given && !files && !paths.is_empty() {
            paths.remove(0);
        }
        if git {
            out.paths(&paths);
        } else {
            out.places = paths.into_iter().map(String::from).collect();
        }
        // In a pipe, these three search what comes in.
        let gets = self.join == Join::Pipe || !self.told.is_empty() || !self.hears.is_empty() || self.from.iter().any(|f| f != "/dev/null");
        if out.deep && out.places.is_empty() && !(gets && !own && !git && !files && !self.handed) {
            // Then they say `a/b` and not `./a/b`.
            out.places.push(".".into());
            out.names = Names::Here;
        }
        out.anywhere |= out.deep && out.places.iter().any(|p| is_open(p));
        (out, names || files)
    }
}

/// What `find` does with a file: it tells its name, deletes it, or starts a command with it.
const PRINTS: u32 = 1;
const DELETES: u32 = 2;

/// The commands that it starts, each with a number of its own as far as there are enough.
pub fn starts(n: usize) -> u32 {
    4 << n.min(28)
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
enum Answer {
    No,
    Perhaps,
    Yes,
}

/// What `find` asks about each file, one after the other, and what it does in between.
#[derive(Debug, Clone)]
enum Test {
    Is(Answer),
    /// The last part of its name, or all of it, and whether the pattern is exact.
    Name(Regex, bool),
    Path(Regex, bool),
    /// One of these kinds. With `-L`, a link counts as what it leads to.
    Kind(String, bool),
    Prune,
    Does(u32, Answer),
    Not(Box<Test>),
    All(Vec<Test>),
    Any(Vec<Test>),
    Each(Vec<Test>),
}

impl Test {
    /// `sure` says whether `find` comes to this test at all. `done` gets what it does, and `stays` whether it certainly doesn't go into this folder.
    fn ask(&self, called: &str, kind: char, sure: bool, done: &mut u32, stays: &mut bool) -> Answer {
        let fits = |fits: &Regex, exact: bool, text: &str| match fits.is_match(text) {
            false => Answer::No,
            true if exact => Answer::Yes,
            true => Answer::Perhaps,
        };
        match self {
            Test::Is(answer) => *answer,
            Test::Name(pattern, exact) => fits(pattern, *exact, if called == "/" { called } else { called.rsplit('/').next().unwrap_or(called) }),
            Test::Path(pattern, exact) => fits(pattern, *exact, called),
            Test::Kind(_, true) if kind == 'l' => Answer::Perhaps,
            Test::Kind(kinds, _) => if kinds.contains(kind) { Answer::Yes } else { Answer::No },
            Test::Prune => {
                *stays |= sure;
                Answer::Yes
            }
            Test::Does(what, answer) => {
                *done |= what;
                *answer
            }
            Test::Not(test) => match test.ask(called, kind, sure, done, stays) {
                Answer::No => Answer::Yes,
                Answer::Yes => Answer::No,
                Answer::Perhaps => Answer::Perhaps,
            },
            Test::All(tests) => {
                let mut all = Answer::Yes;
                for test in tests {
                    all = all.min(test.ask(called, kind, sure && all == Answer::Yes, done, stays));
                    if all == Answer::No {
                        break;
                    }
                }
                all
            }
            Test::Any(tests) => {
                let mut any = Answer::No;
                for test in tests {
                    any = any.max(test.ask(called, kind, sure && any == Answer::No, done, stays));
                    if any == Answer::Yes {
                        break;
                    }
                }
                any
            }
            Test::Each(tests) => tests.iter().map(|test| test.ask(called, kind, sure, done, stays)).last().unwrap_or(Answer::Yes),
        }
    }
}

#[derive(Debug, Clone)]
struct Find {
    test: Test,
    /// So many folders below its places it begins and ends.
    from: usize,
    to: usize,
    /// With `-depth` and `-delete` it comes to a folder after what is in it, so `-prune` keeps nothing out.
    last: bool,
    /// Which files count here: those whose names it tells, or those that one of its commands gets.
    which: u32,
}

impl Find {
    fn sees(&self, called: &str, kind: char, depth: usize) -> Seen {
        let (mut done, mut stays) = (0, false);
        if (self.from..=self.to).contains(&depth) {
            self.test.ask(called, kind, true, &mut done, &mut stays);
        }
        Seen { takes: done & self.which != 0, enters: kind == 'd' && depth < self.to && (self.last || !stays), asked: false }
    }
}

/// Reads the words of `find` after its places. None if one of them isn't known.
struct Reader<'a> {
    words: std::iter::Peekable<std::slice::Iter<'a, String>>,
    follows: bool,
    acts: bool,
    starts: usize,
    from: usize,
    to: usize,
    last: bool,
}

impl Reader<'_> {
    fn next_is(&mut self, all: &[&str]) -> bool {
        self.words.next_if(|w| all.contains(&w.as_str())).is_some()
    }

    fn several(&mut self, between: &[&str], one: fn(&mut Self) -> Option<Test>, all: fn(Vec<Test>) -> Test) -> Option<Test> {
        let mut tests = vec![one(self)?];
        while self.next_is(between) {
            tests.push(one(self)?);
        }
        Some(if tests.len() > 1 { all(tests) } else { tests.remove(0) })
    }

    fn each(&mut self) -> Option<Test> {
        self.several(&[","], |r| r.several(&["-o", "-or"], Self::all, Test::Any), Test::Each)
    }

    fn all(&mut self) -> Option<Test> {
        let mut tests = vec![self.one()?];
        while self.next_is(&["-a", "-and"]) || self.words.peek().is_some_and(|w| ![")", ",", "-o", "-or"].contains(&w.as_str())) {
            tests.push(self.one()?);
        }
        Some(Test::All(tests))
    }

    fn one(&mut self) -> Option<Test> {
        let word = self.words.next()?.as_str();
        let pattern = |text: &str, small: bool| {
            let (fits, exact) = expression(text, false);
            Regex::new(&format!(r"(?s{})\A{fits}\z", if small { "i" } else { "" })).ok().map(|fits| (fits, exact))
        };
        Some(match word {
            "!" | "-not" => Test::Not(Box::new(self.one()?)),
            "(" => {
                let inside = self.each()?;
                return self.next_is(&[")"]).then_some(inside);
            }
            "-name" | "-iname" => pattern(self.words.next()?, word == "-iname").map_or(Test::Is(Answer::Perhaps), |(fits, exact)| Test::Name(fits, exact)),
            "-path" | "-wholename" | "-ipath" | "-iwholename" => pattern(self.words.next()?, word.starts_with("-i")).map_or(Test::Is(Answer::Perhaps), |(fits, exact)| Test::Path(fits, exact)),
            "-type" => {
                let kinds = self.words.next()?;
                if kinds.contains('$') { Test::Is(Answer::Perhaps) } else { Test::Kind(kinds.clone(), self.follows) }
            }
            "-maxdepth" => {
                self.to = self.words.next()?.parse().unwrap_or(usize::MAX);
                Test::Is(Answer::Yes)
            }
            "-mindepth" => {
                self.from = self.words.next()?.parse().unwrap_or(0);
                Test::Is(Answer::Yes)
            }
            // On a Mac, `-depth 1` asks how deep a file lies.
            "-depth" | "-d" if self.words.peek().is_some_and(|w| w.trim_start_matches(['+', '-']).starts_with(|c: char| c.is_ascii_digit())) => {
                self.words.next();
                Test::Is(Answer::Perhaps)
            }
            "-depth" | "-d" => {
                self.last = true;
                Test::Is(Answer::Yes)
            }
            "-false" => Test::Is(Answer::No),
            "-follow" => {
                self.follows = true;
                Test::Is(Answer::Yes)
            }
            "-prune" => Test::Prune,
            "-print" | "-print0" | "-ls" | "-printf" => {
                self.acts = true;
                if word == "-printf" {
                    self.words.next()?;
                }
                Test::Does(PRINTS, Answer::Yes)
            }
            "-fprint" | "-fprint0" | "-fls" | "-fprintf" => {
                self.acts = true;
                self.words.nth(usize::from(word == "-fprintf"))?;
                Test::Is(Answer::Yes)
            }
            "-delete" => {
                (self.acts, self.last) = (true, true);
                Test::Does(DELETES, Answer::Perhaps)
            }
            "-exec" | "-execdir" | "-ok" | "-okdir" => {
                self.acts = true;
                self.starts += 1;
                self.words.find(|w| [";", "+"].contains(&w.as_str()))?;
                Test::Does(starts(self.starts - 1), Answer::Perhaps)
            }
            "-regextype" | "-files0-from" => {
                self.words.next()?;
                Test::Is(Answer::Yes)
            }
            _ if TELLS.contains(&word) => Test::Is(Answer::Yes),
            _ if ASKS.contains(&word) => Test::Is(Answer::Perhaps),
            _ if ASKS_ONE.contains(&word) || word.starts_with("-newer") => {
                self.words.next()?;
                Test::Is(Answer::Perhaps)
            }
            _ => return None,
        })
    }
}

impl Single {
    /// Where `find` looks, and where the words begin that say what it asks.
    fn starts_at(&self) -> (Vec<String>, usize) {
        let mut n = 1;
        while let Some(word) = self.words.get(n).filter(|w| ["-H", "-L", "-P", "-E", "-X", "-x", "-s", "-d", "-D"].contains(&w.as_str()) || w.starts_with("-O")) {
            n += if word == "-D" { 2 } else { 1 };
        }
        let places: Vec<String> = self.words.iter().skip(n).take_while(|w| !w.starts_with(['-', '(', '!', ')', ','])).cloned().collect();
        let end = n + places.len();
        (if places.is_empty() || self.head() != "find" { vec![".".into()] } else { places }, end)
    }

    /// Where `find` looks.
    pub fn places(&self) -> Vec<String> {
        self.starts_at().0
    }

    /// What `find -delete` takes away.
    pub fn deletes(&self) -> Option<Search> {
        (self.head() == "find" && self.words.iter().any(|w| w == "-delete")).then(|| self.finds(DELETES))
    }

    /// The names that it tells in any way, also with something beside them, as `find -printf '%s %p'` does.
    pub fn speaks_of(&self) -> Option<Search> {
        if self.head() == "find" { Some(self.finds(PRINTS)) } else { self.tells() }
    }

    /// The files that `find` does this with. If its words aren't understood, that can be every file.
    pub fn finds(&self, which: u32) -> Search {
        let (places, at) = self.starts_at();
        let words = &self.words[at.min(self.words.len())..];
        let mut read = Reader { words: words.iter().peekable(), follows: self.words[..at.min(self.words.len())].iter().any(|w| w == "-L"), acts: false, starts: 0, from: 0, to: usize::MAX, last: false };
        let test = if words.is_empty() { Some(Test::Is(Answer::Yes)) } else { read.each().filter(|_| read.words.peek().is_none()) };
        let anywhere = places.iter().any(|p| is_open(p)) || words.iter().any(|w| w == "-files0-from");
        // With both, nobody knows where a name ends.
        let between = if !words.iter().any(|w| w == "-print0") { Between::Lines } else if words.iter().any(|w| w == "-print") { Between::Blanks } else { Between::Zeros };
        let links = if read.follows { Links::Followed } else { Links::Named };
        let find = test.map(|test| {
            // Without anything to do, it tells the names of all that pass.
            let test = if read.acts { test } else { Test::All(vec![test, Test::Does(PRINTS, Answer::Yes)]) };
            Find { test, from: read.from, to: read.to, last: read.last, which }
        });
        Search { anywhere, find, between, links, ..Search::all(places) }
    }
}
