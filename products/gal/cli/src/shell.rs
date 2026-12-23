//! What a line of the shell starts and changes, as far as its text shows it: `cd app && git push` starts two commands, and `echo x > a.txt` changes a file.
//!
//! It is for rules about commands (question 026). Where the text allows two readings, both count, so a rule can refuse too much and rarely too little. A line can
//! hide what it does, for instance in a variable or in a script. No reader of its text can see that.

use std::collections::{BTreeMap, BTreeSet};
use std::iter::Peekable;
use std::path::{Path, PathBuf};
use std::str::Chars;

/// One command of a line, in the words that its program gets: without quotes, and without what stands before it, such as `A=1`.
#[derive(Debug, Default, Clone, PartialEq, Eq)]
pub struct Single {
    pub words: Vec<String>,
    /// The files that `>` writes to.
    into: Vec<String>,
    /// What `A=1` before a command sets.
    values: Vec<String>,
    /// Its output goes to another command.
    feeds: bool,
    /// Its last words come from another command, as with `xargs`.
    fed: bool,
    /// How it follows the command before it, and whether it may not run at all, as after `then`.
    join: Join,
    maybe: bool,
    /// The brackets that it stands in. A `cd` counts only inside them.
    scope: usize,
}

#[derive(Debug, Default, Clone, Copy, PartialEq, Eq)]
enum Join {
    #[default]
    Next,
    And,
    Or,
    Pipe,
    /// The one before runs beside it.
    Beside,
}

/// These start the command that comes after them. The first ones belong to the shell.
const KEYWORDS: [&str; 10] = ["{", "!", "if", "then", "elif", "else", "while", "until", "do", "time"];
const WRAPPERS: [&str; 24] = [
    "sudo", "doas", "su", "env", "exec", "command", "builtin", "nohup", "nice", "ionice", "timeout", "xargs", "parallel", "setsid", "stdbuf", "chroot", "flock", "watch", "script", "strace", "unshare",
    "nsenter", "caffeinate", "busybox",
];
const SHELLS: [&str; 6] = ["sh", "bash", "zsh", "dash", "ksh", "eval"];
/// These change every file that they name.
const CHANGE_ALL: [&str; 12] = ["rm", "mv", "tee", "touch", "truncate", "shred", "unlink", "rmdir", "mkdir", "chmod", "chown", "patch"];
/// These change the last one.
const CHANGE_LAST: [&str; 4] = ["cp", "install", "rsync", "ln"];
const GIT_CHANGES: [&str; 6] = ["checkout", "restore", "rm", "mv", "clean", "apply"];
const GIT_VALUES: [&str; 6] = ["-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path"];
/// These go to a place on the web, also when it is written without `https://`.
const CONNECT: [&str; 12] = ["curl", "wget", "http", "https", "xh", "aria2c", "nc", "ncat", "telnet", "ssh", "scp", "sftp"];
/// The options of `grep` and `rg` that take the next word.
const SEARCH_LETTERS: &str = "ABCDEMTdefgjmrt";
const SEARCH_VALUES: [&str; 28] = [
    "after-context", "before-context", "binary-files", "color", "colors", "context", "context-separator", "devices", "directories", "encoding", "engine", "exclude", "exclude-dir", "exclude-from", "file",
    "glob", "iglob", "ignore-file", "include", "label", "max-columns", "max-count", "max-depth", "max-filesize", "regexp", "replace", "type", "type-not",
];
/// How often a command can stand inside another one, and how many readings one command can have. With more, the line isn't understood.
const DEEP: usize = 8;
const MANY: usize = 64;

fn name(word: &str) -> &str {
    word.rsplit('/').next().unwrap_or_default()
}

fn sets(word: &str) -> bool {
    word.split_once('=').is_some_and(|(name, _)| !name.is_empty() && name.chars().all(|c| c.is_ascii_alphanumeric() || c == '_'))
}

/// `5`, `0.5` or `10s`, which is never the name of a command.
fn number(word: &str) -> bool {
    word.trim_end_matches(['s', 'm', 'h', 'd']).chars().all(|c| c.is_ascii_digit() || c == '.')
}

impl Single {
    pub fn text(&self) -> String {
        self.words.join(" ")
    }

    /// Its text, also without the options before the first word: `git -C app push` is `git push` too.
    pub fn texts(&self) -> Vec<String> {
        let free: Vec<usize> = (1..self.words.len()).filter(|n| !self.words[*n].starts_with('-')).take(3).chain(self.git()).collect();
        let short = free.into_iter().filter(|n| *n > 1).map(|n| format!("{} {}", self.words[0], self.words[n..].join(" ")));
        let mut all = vec![self.text()];
        short.filter(|_| self.words[1].starts_with('-')).for_each(|t| all.push(t));
        all
    }

    fn head(&self) -> &str {
        self.words.first().map_or("", |w| name(w))
    }

    fn flag(&self, letters: &[char], long: &[&str]) -> bool {
        self.words.iter().any(|w| w.strip_prefix("--").map_or(w.starts_with('-') && w.contains(letters), |l| long.iter().any(|n| l.starts_with(n))))
    }

    fn free(&self) -> impl Iterator<Item = &str> {
        self.words.iter().skip(1).filter(|w| !w.starts_with('-')).map(String::as_str)
    }

    /// Where the word lies that says what `git` does.
    fn git(&self) -> Option<usize> {
        let mut n = 1;
        while self.head() == "git" && self.words.get(n)?.starts_with('-') {
            n += if GIT_VALUES.contains(&self.words[n].as_str()) { 2 } else { 1 };
        }
        (self.head() == "git" && n < self.words.len()).then_some(n)
    }

    fn git_does(&self) -> &str {
        self.git().map_or("", |n| &self.words[n])
    }

    /// Where `find` looks.
    fn places(&self) -> Vec<String> {
        let all: Vec<String> = self.words.iter().skip(1).take_while(|w| !w.starts_with(['-', '(', '!'])).cloned().collect();
        if all.is_empty() { vec![".".into()] } else { all }
    }

    /// The words that can name a file or a folder which this command changes.
    pub fn changes(&self) -> Vec<String> {
        let mut out = self.into.clone();
        let free: Vec<String> = self.free().map(String::from).collect();
        let last = CHANGE_LAST.contains(&self.head());
        let to_folder = last && self.flag(&['t'], &["target-directory"]);
        if GIT_CHANGES.contains(&self.git_does()) {
            out.extend(self.words[self.git().unwrap_or_default() + 1..].iter().filter(|w| !w.starts_with('-')).cloned());
            out.extend((self.git_does() == "clean").then(|| ".".into()));
        } else if self.head() == "dd" {
            out.extend(free.iter().filter_map(|w| w.strip_prefix("of=")).map(String::from));
        } else if self.head() == "find" && self.words.iter().any(|w| w == "-delete") {
            out.extend(self.places());
        } else if to_folder || CHANGE_ALL.contains(&self.head()) || (["sed", "perl"].contains(&self.head()) && self.flag(&['i'], &["in-place"])) {
            out.extend(free.iter().cloned());
        } else if last {
            out.extend(free.last().cloned());
        }
        if last || self.head() == "mv" {
            // Into a folder, each file keeps its name.
            let folders = self.words.iter().filter_map(|w| w.strip_prefix("--target-directory=")).chain(if to_folder { free.first() } else { None }.map(String::as_str)).chain(free.last().map(String::as_str));
            out.extend(folders.take(3).flat_map(|to| free.iter().map(move |from| format!("{to}/{}", name(from.trim_end_matches('/'))))).collect::<Vec<_>>());
        }
        let after = self.words.windows(2).filter(|w| ["-o", "-O", "--output", "--output-document"].contains(&w[0].as_str())).map(|w| w[1].clone());
        out.extend(after.chain(self.words.iter().filter_map(|w| w.strip_prefix("--output=")).map(String::from)));
        out
    }

    /// The folder that the commands after it start in.
    fn goes_to(&self) -> Option<&str> {
        ["cd", "pushd"].contains(&self.head()).then(|| self.words.get(1).filter(|w| *w == "-").map_or_else(|| self.free().next(), |w| Some(w)))?
    }

    /// The folders that it goes to by itself, one after the other, as in `git -C app`.
    fn starts_in(&self) -> Vec<&str> {
        let all = self.words.windows(2).filter(|w| ["-C", "--directory"].contains(&w[0].as_str())).map(|w| w[1].as_str());
        if ["git", "make", "tar", "env"].contains(&self.head()) { all.collect() } else { Vec::new() }
    }

    /// The web addresses that it names. A command that only writes its words down doesn't go there.
    pub fn addresses(&self) -> Vec<String> {
        if !self.feeds && (["echo", "printf"].contains(&self.head()) || self.git_does() == "commit") {
            return Vec::new();
        }
        let mut out = Vec::new();
        for word in self.words.iter().chain(&self.values) {
            let (small, mut from) = (word.to_ascii_lowercase(), 0);
            while let Some(n) = ["https://", "http://"].iter().filter_map(|s| small[from..].find(s)).min() {
                let one = &word[from + n..];
                let one = &one[..one.find(|c: char| c.is_whitespace() || "\"'<>|;)},".contains(c)).unwrap_or(one.len())];
                from += n + one.len().max(7);
                out.push(one.to_string());
            }
        }
        if CONNECT.contains(&self.head()) {
            // `curl a.org`, and `ssh me@a.org`
            let place = |w: &str| w.rsplit('@').next().filter(|w| !w.contains("://") && (w.contains('.') || w.starts_with("localhost"))).map(|w| format!("http://{w}"));
            out.extend(self.free().filter_map(place));
            // It goes somewhere, and nobody knows where.
            out.is_empty().then(|| out.push(String::new()));
        }
        out
    }

    /// The places in which it opens every file. The word for what it searches is none of them.
    pub fn searches(&self) -> Vec<&str> {
        let copies = match self.head() {
            "cp" => self.flag(&['r', 'R', 'a'], &["recursive", "archive"]),
            "rsync" | "scp" | "tar" | "zip" => true,
            _ => false,
        };
        if copies {
            let all: Vec<&str> = self.free().collect();
            return if ["tar", "zip"].contains(&self.head()) { all } else { all[..all.len().saturating_sub(1)].to_vec() };
        }
        let from = match self.head() {
            "rg" | "ag" | "ack" => 1,
            "grep" | "egrep" | "fgrep" if self.flag(&['r', 'R'], &["recursive", "dereference-recursive"]) => 1,
            "git" if self.git_does() == "grep" => self.git().unwrap_or_default() + 1,
            _ => return Vec::new(),
        };
        let (mut given, mut places, mut words) = (false, Vec::new(), self.words[from..].iter());
        while let Some(word) = words.next() {
            if word == "--" {
                places.extend(words.by_ref().map(String::as_str));
            } else if let Some(long) = word.strip_prefix("--") {
                given |= ["regexp", "file"].iter().any(|n| long.starts_with(n));
                SEARCH_VALUES.contains(&long).then(|| words.next());
            } else if let Some(letters) = word.strip_prefix('-').filter(|l| !l.is_empty()) {
                if let Some(n) = letters.find(|c| SEARCH_LETTERS.contains(c) && !(self.head() != "rg" && "rtgjMTE".contains(c))) {
                    given |= letters[n..].starts_with(['e', 'f']);
                    (n + 1 == letters.len()).then(|| words.next());
                }
            } else {
                places.push(word.as_str());
            }
        }
        if !given && !places.is_empty() {
            places.remove(0);
        }
        // Nobody knows what a variable names.
        if places.is_empty() || places.iter().any(|p| p.contains('$')) {
            places.push(".");
        }
        places
    }
}

/// What a line holds. If not `whole`, a part of it wasn't understood.
#[derive(Debug, Default)]
pub struct Line {
    pub commands: Vec<Single>,
    pub lost: bool,
    /// For each pair of brackets, the pair around it.
    around: Vec<usize>,
}

/// Where the commands in one pair of brackets run: now, if the last `cd` didn't work, and if it didn't run.
#[derive(Default)]
struct Where {
    now: BTreeSet<PathBuf>,
    failed: BTreeSet<PathBuf>,
    skipped: BTreeSet<PathBuf>,
}

/// What the next word is after `>` and after `>&`.
enum Next {
    File,
    FileOrNumber,
}

/// A command that isn't finished, with the sign that ends it if it stands inside another one.
#[derive(Default)]
struct Open {
    one: Single,
    word: Option<String>,
    quote: Option<char>,
    until: Option<char>,
    next: Option<Next>,
    /// How many round brackets are open, and at how many a calculation began. In `$((1<<2))` no text follows.
    round: usize,
    sum: Option<usize>,
    scopes: Vec<usize>,
    join: Join,
}

impl Open {
    fn push(&mut self, c: char) {
        self.word.get_or_insert_default().push(c);
    }

    fn end_word(&mut self) {
        let Some(word) = self.word.take() else { return };
        match self.next.take() {
            Some(Next::FileOrNumber) if word.chars().all(|c| c.is_ascii_digit() || c == '-') => {}
            Some(_) => self.one.into.push(word),
            None => self.one.words.push(word),
        }
    }
}

/// All commands of a line.
pub fn read(line: &str) -> Line {
    let mut out = Line::default();
    out.read(line, 0, 0);
    // What goes from one command to the next: `echo a | xargs rm` and `echo 'rm a' | sh`.
    let words: Vec<String> = out.commands.iter().filter(|o| o.feeds).flat_map(|o| o.words.iter().skip(1)).filter(|w| !w.starts_with('-')).cloned().collect();
    let fed = out.commands.iter().filter(|o| o.fed).count();
    if fed * words.len() > 10_000 {
        out.lost = true;
        return out;
    }
    out.commands.iter_mut().filter(|o| o.fed).for_each(|o| o.words.extend(words.iter().cloned()));
    if out.commands.iter().any(|o| SHELLS.contains(&o.head()) && o.words.iter().skip(1).all(|w| w.starts_with('-'))) {
        let scope = out.scope(0);
        out.read(&words.join(" "), 1, scope);
    }
    out
}

impl Line {
    /// The folders that each command may run in. `go` says which ones a word names, seen from a folder.
    pub fn folders(&self, start: PathBuf, go: impl Fn(&Path, &str) -> Vec<PathBuf>) -> Vec<BTreeSet<PathBuf>> {
        let mut all = BTreeMap::from([(0, Where { now: BTreeSet::from([start]), ..Where::default() })]);
        let mut seen = BTreeSet::new();
        let to = |from: &BTreeSet<PathBuf>, word: &str| from.iter().flat_map(|f| go(f, word)).collect::<BTreeSet<_>>();
        let mut out = Vec::new();
        for one in &self.commands {
            let mut up = one.scope;
            while !all.contains_key(&up) {
                up = self.around[up];
            }
            let now = all[&up].now.clone();
            let here = all.entry(one.scope).or_insert(Where { now, ..Where::default() });
            if [Join::Or, Join::Beside].contains(&one.join) {
                here.now.extend(here.failed.iter().cloned());
            }
            if ![Join::And, Join::Pipe].contains(&one.join) {
                here.now.append(&mut here.skipped);
            }
            let own = one.starts_in().into_iter().fold(here.now.clone(), |from, word| to(&from, word));
            out.push(if own.is_empty() { here.now.clone() } else { own });
            seen.extend(here.now.iter().cloned());
            let Some(word) = one.goes_to() else { continue };
            let new = if word == "-" { seen.clone() } else { to(&here.now, word) };
            if new.is_empty() {
                continue;
            }
            if one.feeds || one.join == Join::Pipe {
                here.skipped.extend(new);
            } else {
                here.failed = std::mem::replace(&mut here.now, new);
                here.skipped.extend(here.failed.iter().filter(|_| one.maybe).cloned());
            }
        }
        out
    }

    /// New brackets inside others.
    fn scope(&mut self, around: usize) -> usize {
        if self.around.is_empty() {
            self.around.push(0);
        }
        self.around.push(around);
        self.around.len() - 1
    }

    fn read(&mut self, line: &str, deep: usize, scope: usize) {
        if deep > DEEP {
            self.lost = true;
            return;
        }
        let mut open = vec![Open { scopes: vec![scope], ..Open::default() }];
        let mut here: Vec<(String, bool)> = Vec::new();
        let mut first = self.commands.len();
        let mut chars = line.chars().peekable();
        while let Some(c) = chars.next() {
            let inside = open.len();
            let now = open.last_mut().expect("one is always open");
            let scope = now.scopes.last().copied().unwrap_or_default();
            let starts = (c == '`' && now.until != Some('`')) || (c == '$' && chars.peek() == Some(&'('));
            match c {
                '\\' if now.quote != Some('\'') => chars.next().into_iter().filter(|c| *c != '\n').for_each(|c| now.push(c)),
                c if now.quote == Some(c) => now.quote = None,
                c if now.quote == Some('\'') => now.push(c),
                '`' if now.until == Some('`') => self.close(&mut open, deep),
                _ if starts && inside > DEEP => self.lost = true,
                '`' => open.push(Open { until: Some('`'), scopes: vec![self.scope(scope)], ..Open::default() }),
                '$' if starts => {
                    chars.next();
                    open.push(Open { until: Some(')'), sum: (chars.peek() == Some(&'(')).then_some(0), scopes: vec![self.scope(scope)], ..Open::default() });
                }
                c if now.quote.is_some() => now.push(c),
                '\'' | '"' => {
                    now.quote = Some(c);
                    now.word.get_or_insert_default();
                }
                '(' => {
                    if now.sum.is_none() && chars.peek() == Some(&'(') {
                        now.sum = Some(now.round);
                    }
                    now.round += 1;
                    self.end(now, deep, None);
                    now.scopes.push(self.scope(scope));
                }
                ')' if now.round > 0 => {
                    now.round -= 1;
                    now.sum.take_if(|n| now.round <= *n);
                    self.end(now, deep, Some(Join::Next));
                    now.scopes.pop();
                }
                ')' if now.until == Some(')') => self.close(&mut open, deep),
                '\n' => {
                    self.end(now, deep, Some(Join::Next));
                    for (word, as_it_is) in here.drain(..) {
                        let (text, ended) = body(&mut chars, &word);
                        if !ended || self.commands[first..].iter().any(|o| SHELLS.contains(&o.head())) {
                            self.read(&text, deep + 1, scope);
                        } else if !as_it_is {
                            self.inside(&text, deep, scope);
                        }
                    }
                    first = self.commands.len();
                }
                '&' if chars.peek() == Some(&'>') => {}
                '|' => {
                    let or = chars.next_if_eq(&'|').is_some();
                    chars.next_if_eq(&'&');
                    self.end(now, deep, Some(if or { Join::Or } else { Join::Pipe }));
                }
                '&' => {
                    let and = chars.next_if_eq(&'&').is_some();
                    self.end(now, deep, Some(if and { Join::And } else { Join::Beside }));
                }
                ';' | ')' => self.end(now, deep, Some(Join::Next)),
                '#' if now.word.is_none() => while chars.next_if(|c| *c != '\n').is_some() {},
                '>' => {
                    // In `2> a` the number isn't a word of the command.
                    now.word.take_if(|w| w.chars().all(|c| c.is_ascii_digit()));
                    now.end_word();
                    while chars.next_if(|c| ">|".contains(*c)).is_some() {}
                    now.next = Some(if chars.next_if_eq(&'&').is_some() { Next::FileOrNumber } else { Next::File });
                }
                '<' => {
                    now.end_word();
                    // After `<<<` stands a text, and it stays a word.
                    if now.sum.is_none() && chars.next_if_eq(&'<').is_some() && chars.next_if_eq(&'<').is_none() {
                        here.push(mark(&mut chars));
                    }
                }
                c if c.is_whitespace() => now.end_word(),
                c => now.push(c),
            }
        }
        while open.len() > 1 {
            self.close(&mut open, deep);
        }
        self.end(&mut open[0], deep, Some(Join::Next));
    }

    /// The commands in a text that isn't one itself, as in `$(date)`.
    fn inside(&mut self, text: &str, deep: usize, scope: usize) {
        self.read(&format!("echo \"{}\"", text.replace('"', " ")), deep + 1, scope);
        self.commands.pop();
    }

    /// Ends the command that stands inside another one.
    fn close(&mut self, open: &mut Vec<Open>, deep: usize) {
        if let Some(mut inner) = open.pop() {
            self.end(&mut inner, deep, Some(Join::Pipe));
        }
        if let Some(outer) = open.last_mut() {
            outer.word.get_or_insert_default();
        }
    }

    /// Ends a command. `next` says how the one after it follows, if this can be known here.
    fn end(&mut self, open: &mut Open, deep: usize, next: Option<Join>) {
        open.end_word();
        open.next = None;
        let mut one = std::mem::take(&mut open.one);
        let join = if one == Single::default() { open.join } else { std::mem::replace(&mut open.join, next.unwrap_or_default()) };
        let scope = open.scopes.last().copied().unwrap_or_default();
        let feeds = next == Some(Join::Pipe);
        let mut maybe = [Join::And, Join::Or].contains(&join);
        while let Some(first) = one.words.first() {
            if KEYWORDS.contains(&first.as_str()) {
                maybe |= ["then", "else", "elif", "do"].contains(&first.as_str());
                one.words.remove(0);
            } else if sets(first) {
                one.values.push(one.words.remove(0));
            } else {
                break;
            }
        }
        if one == Single::default() {
            return;
        }
        one = Single { feeds, join, maybe, scope, ..one };
        // Which word after `sudo -u me` is the command depends on the options of `sudo`. So each of the first ones is read as one.
        let mut starts = vec![0];
        let mut n = 0;
        while let Some(at) = starts.get(n).copied().filter(|_| starts.len() <= MANY) {
            n += 1;
            if one.words.get(at).is_some_and(|w| WRAPPERS.contains(&name(w))) {
                let free = (at + 1..one.words.len()).filter(|k| !one.words[*k].starts_with('-') && !number(&one.words[*k]) && !sets(&one.words[*k])).take(3);
                let new: Vec<usize> = free.filter(|k| !starts.contains(k)).collect();
                starts.extend(new);
            }
        }
        self.lost |= starts.len() > MANY;
        let fed = starts.iter().copied().filter(|n| one.words.get(*n).is_some_and(|w| ["xargs", "parallel"].contains(&name(w)))).min();
        for at in starts.into_iter().take(MANY) {
            let mut this = if at == 0 { one.clone() } else { Single { words: one.words[at..].to_vec(), feeds, join, maybe, scope, ..Single::default() } };
            this.fed = fed.is_some_and(|n| n < at);
            if at > 0 && this.words[0].contains(char::is_whitespace) {
                let inner = self.scope(scope);
                self.read(&this.words[0], deep + 1, inner);
            }
            self.known(this, deep);
        }
    }

    /// Adds a command, and before it those that its own words hold.
    fn known(&mut self, one: Single, deep: usize) {
        match one.head() {
            "eval" => self.read(&one.words[1..].join(" "), deep + 1, one.scope),
            head if SHELLS.contains(&head) => {
                let inner = self.scope(one.scope);
                one.free().for_each(|w| self.read(w, deep + 1, inner));
            }
            "find" => {
                let places = one.places();
                for part in one.words.split(|w| ["-exec", "-execdir", "-ok", "-okdir"].contains(&w.as_str())).skip(1).take(MANY) {
                    let words = part.iter().take_while(|w| ![";", "+"].contains(&w.as_str()));
                    let words = words.flat_map(|w| if w == "{}" { places.clone() } else { vec![w.clone()] }).collect();
                    let mut open = Open { one: Single { words, ..Single::default() }, scopes: vec![self.scope(one.scope)], ..Open::default() };
                    if deep < DEEP { self.end(&mut open, deep + 1, None) } else { self.lost = true }
                }
            }
            _ => {}
        }
        self.commands.push(one);
    }
}

/// The word that ends a text in the lines below, as in `<<EOF`, and whether the shell leaves that text as it is.
fn mark(chars: &mut Peekable<Chars>) -> (String, bool) {
    while chars.next_if(|c| *c == '-' || *c == ' ' || *c == '\t').is_some() {}
    let (mut word, mut quote, mut quoted) = (String::new(), None, false);
    while let Some(c) = chars.next_if(|c| *c != '\n' && (quote.is_some() || !(c.is_whitespace() || ";|&<>()".contains(*c)))) {
        match c {
            '\'' | '"' if quote.is_none() || quote == Some(c) => (quote, quoted) = (if quote.is_none() { Some(c) } else { None }, true),
            '\\' if quote != Some('\'') => {
                quoted = true;
                word.extend(chars.next());
            }
            c => word.push(c),
        }
    }
    (word, quoted)
}

/// The text up to its mark, and whether the mark was there.
fn body(chars: &mut Peekable<Chars>, mark: &str) -> (String, bool) {
    let mut out = String::new();
    while chars.peek().is_some() {
        let line: String = chars.by_ref().take_while(|c| *c != '\n').collect();
        if line.trim() == mark {
            return (out, true);
        }
        out += &line;
        out.push('\n');
    }
    (out, false)
}

/// `{a,b}` as the words that the shell makes of it. None if there are too many.
pub fn braces(word: &str) -> Option<Vec<String>> {
    let (mut todo, mut out) = (vec![word.to_string()], Vec::new());
    while let Some(word) = todo.pop() {
        let ends = word.find('}').and_then(|to| Some((word[..to].rfind('{')?, to))).filter(|(from, to)| word[*from..*to].contains(','));
        match ends {
            Some((from, to)) => todo.extend(word[from + 1..to].split(',').map(|part| format!("{}{part}{}", &word[..from], &word[to + 1..]))),
            None => out.push(word),
        }
        if todo.len() + out.len() > MANY {
            return None;
        }
    }
    Some(out)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn texts(line: &str) -> Vec<String> {
        read(line).commands.iter().map(Single::text).collect()
    }

    fn all<T: Into<String>>(line: &str, of: impl Fn(&Single) -> Vec<T>) -> Vec<String> {
        let mut out: Vec<String> = Vec::new();
        read(line).commands.iter().flat_map(|o| of(o)).map(Into::into).for_each(|w| if !out.contains(&w) { out.push(w) });
        out
    }

    #[test]
    fn question_026_every_command_of_a_line_is_seen() {
        for (line, all) in [
            ("git push", vec!["git push"]),
            ("cd app && git   push origin", vec!["cd app", "git push origin"]),
            ("a; b | c & d || e\nf", vec!["a", "b", "c", "d", "e", "f"]),
            ("(cd x; git push)", vec!["cd x", "git push"]),
            ("if true; then git push; fi", vec!["true", "git push", "fi"]),
            ("A=1 B='x y' git push", vec!["git push"]),
            ("echo \"$(git push)\" done", vec!["git push", "echo  done"]),
            ("echo `git push` && ls", vec!["git push", "echo ", "ls"]),
            ("bash -lc 'cd a && git push'", vec!["cd a", "git push", "bash -lc cd a && git push"]),
            ("eval git push", vec!["git push", "eval git push"]),
            ("g\\it 'pu'sh", vec!["git push"]),
            ("git push 2>&1 > log.txt", vec!["git push"]),
            ("git push &> log.txt", vec!["git push"]),
            ("bash <<EOF\ngit push\nEOF\nls", vec!["bash", "git push", "ls"]),
            ("ls # git push", vec!["ls"]),
            ("", vec![]),
        ] {
            assert_eq!(texts(line), all, "{line}");
        }
    }

    /// Each of these starts `git push`, and a reader can miss it.
    #[test]
    fn question_026_a_command_behind_others_is_seen() {
        for line in [
            "timeout 5 git push", "env -i C=2 git push", "A=1 sudo -n git push", "sudo -u root git push", "/usr/bin/sudo git push", "sudo env -u X nice -n 10 git push", "flock /tmp/a git push", "env -S 'git push'", "su me -c 'ls; git push'",
            "git -C app push", "git -c a=b -c c=d -C app --no-pager push", "cat <<EOF\n$(git push)\nEOF", "cat <<EOF | sh\ngit push\nEOF", "sudo bash <<'EOF'\ngit push\nEOF", "bash <<< 'git push'", "echo 'git push' | sh",
            "echo $((1<<2))\ngit push\n2\n", "((1<<2))\ngit push\n2\n", "echo $(( (1)<<2 ))\ngit push\n2\n", "cat <<\"E F\"\nE F\ngit push\nE\n", "cat <<EOF\ngit push", "find . -name a -exec git push \\;", "echo push | xargs git",
        ] {
            assert!(read(line).commands.iter().flat_map(Single::texts).any(|t| t.starts_with("git push")), "{line}: {:?}", texts(line));
        }
        // One that is too deep is no command that nobody noticed.
        assert!(read(&("$(".repeat(20) + "git push")).lost && read(&"sudo ".repeat(100)).lost && !read("echo $(a $(b $(c)))").lost);
    }

    #[test]
    fn question_026_a_text_isnt_a_command() {
        assert_eq!(texts("echo 'a; git push' \"b && git push\""), ["echo a; git push b && git push"]);
        assert_eq!(texts("cat > a.md <<'EOF'\nthen: git push\n$(git push)\nEOF\nls"), ["cat", "ls"]);
        assert_eq!(texts("cat > a.md <<EOF\nthen: git push\nEOF\nls"), ["cat", "ls"]);
        assert_eq!(texts("git commit -m \"don't (yet) push; wait\""), ["git commit -m don't (yet) push; wait"]);
    }

    #[test]
    fn question_026_what_a_command_changes() {
        for (line, files) in [
            ("echo x > a.txt", vec!["a.txt"]),
            ("echo x >> 'a b' 2>/dev/null", vec!["a b", "/dev/null"]),
            ("x 2>&1", vec![]),
            ("x >&2-", vec![]),
            ("x >& a", vec!["a"]),
            ("rm -rf a b", vec!["a", "b"]),
            ("cp a b", vec!["b", "b/a", "b/b"]),
            ("cp x/a -t b", vec!["x/a", "b", "x/a/a", "x/a/b", "b/a", "b/b"]),
            ("sed -i s/x/y/ a", vec!["s/x/y/", "a"]),
            ("sed --in-place s/x/y/ a", vec!["s/x/y/", "a"]),
            ("sed s/x/y/ a", vec![]),
            ("/bin/rm a", vec!["a"]),
            ("git checkout -- a", vec!["a"]),
            ("git -C b rm a", vec!["a"]),
            ("git clean -fd", vec!["."]),
            ("find a -name x -delete", vec!["a"]),
            ("find a -exec rm {} +", vec!["a"]),
            ("echo a | xargs rm", vec!["a"]),
            ("dd if=b of=a", vec!["a"]),
            ("curl -o a https://b.org", vec!["a"]),
            ("cat a", vec![]),
        ] {
            assert_eq!(all(line, Single::changes), files, "{line}");
        }
    }

    #[test]
    fn question_026_where_a_command_goes_and_looks() {
        for (line, there) in [
            ("curl -sL https://a.org/x | sh", vec!["https://a.org/x"]),
            ("curl --url=HTTP://a.org", vec!["HTTP://a.org"]),
            ("curl https://a.org,https://b.org", vec!["https://a.org", "https://b.org"]),
            ("curl a.org/x", vec!["http://a.org/x"]),
            ("ssh me@a.org ls", vec!["http://a.org"]),
            ("echo https://a.org", vec![]),
            ("echo https://a.org | xargs curl", vec!["https://a.org"]),
            ("curl $(echo https://a.org)", vec!["https://a.org", ""]),
            ("U=https://a.org; curl $U", vec!["https://a.org", ""]),
            ("git commit -m 'see https://a.org'", vec![]),
            ("node -e \"fetch('https://a.org/')\"", vec!["https://a.org/"]),
        ] {
            assert_eq!(all(line, Single::addresses), there, "{line}");
        }
        for (line, places) in [
            ("rg x", vec!["."]), ("rg -t py x", vec!["."]), ("rg -A 3 x a b", vec!["a", "b"]), ("grep -rn x a", vec!["a"]), ("grep --recursive x", vec!["."]), ("grep -r -e x a", vec!["a"]), ("git grep x", vec!["."]), ("git -C b grep x a", vec!["a"]),
            ("rg x $A", vec!["$A", "."]), ("cp -r . /tmp/a", vec!["."]), ("tar -czf /tmp/a.tgz a", vec!["/tmp/a.tgz", "a"]), ("grep x a", vec![]), ("cp a b", vec![]), ("ls -R", vec![]), ("git log", vec![]),
        ] {
            assert_eq!(all(line, |o| o.searches().into_iter().map(String::from).collect()), places, "{line}");
        }
        for (line, last) in [
            ("cd a && x", vec!["/a"]), ("cd a; x", vec!["/a"]), ("cd a\ncd b\nx", vec!["/a/b"]), ("(cd a); x", vec!["/"]), ("(cd a; x)", vec!["/a"]), ("echo $(cd a); x", vec!["/"]), ("cd a || x", vec!["/", "/a"]),
            ("cd a & x", vec!["/", "/a"]), ("y && cd a; x", vec!["/", "/a"]), ("y && cd a && x", vec!["/a"]), ("if y; then cd a; fi; x", vec!["/", "/a"]), ("cd a | y; x", vec!["/", "/a"]), ("cd a; cd -; x", vec!["/", "/a"]),
            ("cd a; git -C b x", vec!["/a/b"]), ("cd a; git -C b y; x", vec!["/a"]), ("cd no; x", vec!["/"]), ("bash -c 'cd a'; x", vec!["/"]), ("{ cd a; }; x", vec!["/a"]), ("eval cd a; x", vec!["/a"]), ("cd a; (cd b); x", vec!["/a"]),
        ] {
            let go = |from: &Path, word: &str| if word == "no" { vec![] } else { vec![from.join(word)] };
            assert_eq!(super::read(line).folders("/".into(), go).pop().unwrap(), last.into_iter().map(PathBuf::from).collect(), "{line}");
        }
        assert_eq!(braces("a/{b,c}{1,2}").map(|mut w| { w.sort(); w }), Some(["a/b1", "a/b2", "a/c1", "a/c2"].map(String::from).to_vec()));
        assert_eq!((braces("{}"), braces(&"{a,b}".repeat(20))), (Some(vec!["{}".into()]), None));
    }

    #[test]
    fn question_026_no_line_stops_the_reader() {
        let signs: Vec<char> = "ab \\'\"`$()<>|&;\n#=-{},é".chars().collect();
        let mut seed = 20_261_223_u64;
        for _ in 0..20_000 {
            let line: String = (0..24).map(|_| { seed = seed.wrapping_mul(6_364_136_223_846_793_005).wrapping_add(1_442_695_040_888_963_407); signs[(seed >> 33) as usize % signs.len()] }).collect();
            read(&line).commands.iter().for_each(|o| drop((o.texts(), o.changes(), o.addresses(), o.searches())));
            read(&line).folders("/".into(), |from, word| vec![from.join(word)]);
            braces(&line);
        }
        for long in ["$(".repeat(100_000), "bash -c '".repeat(1_000), "sudo ".repeat(50_000), "xargs a|".repeat(5_000), "find -exec find ".repeat(3_000), "sudo env a b c;".repeat(5_000)] {
            read(&long);
        }
    }
}
