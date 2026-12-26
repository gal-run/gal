//! Which words of a line can name a file that it opens. `cat .env` opens it. `ls .env`, `rm .env` and `echo "see .env"` only name it, and who forbids reading a
//! file wants to hear of the first one alone. Of a program that isn't known here, every word counts.

use super::search::options;
use super::{is_option, name, value, Join, Line, Search, Single, PROGRAMS, SHELLS, UNKNOWN};

/// These open nothing that their words name: they tell or change what is called so, or take their words for a text. `set` isn't one of them: what it gets can be
/// opened later, as `$1`.
const ONLY_NAME: &[&str] = &[
    "ls", "stat", "du", "df", "test", "[", "[[", "basename", "dirname", "realpath", "readlink", "pwd", "cd", "pushd", "popd", "which", "type", "touch", "chmod", "chown", "chgrp", "mkdir", "rm", "rmdir", "unlink", "trash", "truncate", "tee",
    "echo", "printf", "print", ":", "true", "false", "sleep", "date", "kill", "pkill", "pgrep", "wait", "exit", "return", "shift", "break", "continue", "unset", "umask", "case", "esac", "fi", "done", "}", "((", "eval", "trap", "man",
];
/// These too, but one of their options names a file that they read, with one letter or in long.
const LISTS: &[(&str, &str, &[&str])] = &[("du", "X", &["exclude-from", "files0-from"]), ("date", "f", &["file"]), ("pgrep", "F", &["pidfile"]), ("pkill", "F", &["pidfile"]), ("man", "l", &["local-file"])];
/// These take what comes in for a text, and open nothing that it names.
const TEXT: &[&str] = &[
    "cat", "tac", "head", "tail", "grep", "egrep", "fgrep", "rg", "ag", "sed", "cut", "tr", "sort", "uniq", "wc", "nl", "rev", "fold", "fmt", "column", "paste", "join", "comm", "diff", "cmp", "less", "more", "jq", "yq", "base64", "xxd", "od", "hexdump",
    "md5sum", "sha1sum", "sha256sum", "shasum", "cksum", "strings", "file", "iconv", "pbcopy", "xclip", "wl-copy", "awk", "gawk", "mawk",
];
/// What these of them say can stand in their own words.
const MAKES: &[&str] = &["sed", "awk", "gawk", "mawk", "jq", "yq"];
/// What `git` and `gh` do without telling or copying what is in a file.
const GIT: &[&str] = &[
    "status", "commit", "check-ignore", "ls-files", "ls-tree", "rm", "rev-parse", "rev-list", "branch", "tag", "fetch", "pull", "push", "remote", "init", "clone", "config", "worktree", "clean", "reset", "switch", "checkout", "restore", "merge", "merge-base", "rebase",
    "describe", "log", "shortlog", "reflog", "for-each-ref", "update-index",
];
/// Unless one of these options says so. A letter can stand behind others, but not behind one that takes the rest of its word.
const SHOWS: &[(&str, &str, &str, &[&str])] = &[
    ("log", "pucmWUL", "SGOnlMCB", &["patch", "unified", "word-diff", "color-words", "cc", "dd", "diff-m", "remerge-diff", "function-context", "binary"]),
    ("reflog", "pucmWUL", "SGOnlMCB", &["patch", "unified", "word-diff", "color-words", "cc", "dd", "diff-m", "remerge-diff", "function-context", "binary"]),
    ("status", "v", "u", &["verbose"]),
    ("commit", "pv", "mFCctuS", &["patch", "verbose", "interactive"]),
    ("checkout", "p", "bB", &["patch"]),
    ("restore", "p", "s", &["patch"]),
    ("reset", "p", "", &["patch"]),
];
const GH: &[&str] = &["auth", "browse", "cache", "discussion", "issue", "label", "org", "pr", "project", "repo", "ruleset", "run", "search", "status", "workflow"];

impl Single {
    /// Its words that can name a file which it opens, and whether it can go into a folder that one of them names.
    fn opened(&self) -> (Vec<&str>, bool) {
        let words = || self.words.iter().map(String::as_str);
        let head = self.head();
        if ONLY_NAME.contains(&head) || self.starts_another() {
            let list = LISTS.iter().find(|l| l.0 == head);
            let given = list.into_iter().flat_map(|(_, letters, long)| options(self.rest(1), letters, long).into_iter().filter(|(n, _)| !n.is_empty()).map(|(_, value)| value));
            // `man ./a`
            return (given.chain(self.free().filter(|w| head == "man" && w.contains('/'))).collect(), false);
        }
        if let Some(how) = self.search() {
            // If it goes through folders, its places are looked through as it does that.
            let all = how.lists.iter().chain(how.places.iter().filter(|_| !how.deep));
            return (all.filter_map(|p| words().skip(1).find_map(|w| Some(&w[w.strip_suffix(p.as_str())?.len()..]))).collect(), false);
        }
        let all = match head {
            // What stands after `-c` is read as a line of its own.
            head if SHELLS.contains(&head) && self.words.iter().any(|w| value(w, "c").is_some()) => {
                let own = self.words.iter().skip(1).position(|w| !w.starts_with(['-', '+'])).map_or(0, |n| n + 1);
                words().enumerate().skip(1).filter(|(n, _)| *n != own).map(|(_, w)| w).collect()
            }
            "find" if self.hands || !self.words.iter().any(|w| ["-exec", "-execdir", "-ok", "-okdir"].contains(&w.as_str())) => self.after(|w| w == "-files0-from"),
            "fd" | "fdfind" if !self.words.iter().any(|w| w.starts_with("--exec") || value(w, "xX").is_some()) => Vec::new(),
            "git" if !self.git_tells() => self.texts_from(),
            "gh" if self.free().take(1 + usize::from(self.words.get(1).is_some_and(|w| is_option(w)))).any(|w| GH.contains(&w)) => self.texts_from(),
            "cp" | "mv" | "ln" | "install" => {
                let from = self.sources();
                words().skip(1).filter(|w| is_option(w) || from.iter().any(|f| f == w)).collect()
            }
            "sed" => self.sed_opens(),
            "jq" | "yq" | "gojq" => self.jq_opens(),
            _ => words().collect(),
        };
        (all, !TEXT.contains(&head) || head == "diff")
    }

    /// Does this command of `git` tell what is in a file, or copy it?
    fn git_tells(&self) -> bool {
        let shows = |(does, letters, others, long): &(&str, &str, &str, &[&str])| {
            let short = |w: &str| is_option(w) && w[1..].chars().take_while(|c| !others.contains(*c) && !c.is_ascii_digit()).any(|c| letters.contains(c));
            *does == self.git_does() && self.rest(self.git().unwrap_or_default() + 1).any(|w| w.strip_prefix("--").map_or_else(|| short(w), |l| long.iter().any(|n| l.starts_with(n))))
        };
        !GIT.contains(&self.git_does()) || SHOWS.iter().any(shows)
    }

    /// What says in the words of `git` and `gh` which file a text comes from, as in `-F a`, `--body-file=a` and `--field a=@b`. With `-` it comes from another
    /// command, or stands below the line.
    fn texts_from(&self) -> Vec<&str> {
        let letters = match self.git_does() {
            "config" => "f",
            "commit" => "Ft",
            _ => "F",
        };
        let long: Vec<&str> = self.words.iter().filter_map(|w| w.strip_prefix("--")).filter(|l| l.contains("file") || ["template", "field", "recover"].contains(l)).collect();
        let says = |(option, value): &(&str, &str)| !option.is_empty() && (letters.contains(option) || option.contains("file") || long.contains(option)) && *value != "-";
        options(self.rest(1), letters, &long).into_iter().filter(says).map(|(_, value)| value).collect()
    }

    /// The files of `sed`, those with more of its script, and the ones that it reads with `r`. All of its words, if not all of a script is understood.
    fn sed_opens(&self) -> Vec<&str> {
        let (files, (scripts, more)) = (self.edited(), self.sed());
        let all = scripts.iter().any(|script| script.unsure);
        let words = self.words.iter().skip(1).map(String::as_str).filter(|w| all || files.iter().any(|f| f == w));
        words.chain(more).chain(scripts.into_iter().flat_map(|script| script.reads)).collect()
    }

    /// The files that `jq` can read for `import` and `include`: the module here, in the folders of `-L`, and in those that the line itself names.
    pub fn modules(&self) -> Vec<String> {
        let mut folders: Vec<&str> = options(self.rest(1), "Lf", &[]).iter().filter(|(n, _)| *n == "L").map(|(_, folder)| *folder).collect();
        folders.push(".");
        let mut out = Vec::new();
        for (module, named) in self.words.iter().flat_map(|w| imports(w)) {
            for folder in folders.iter().copied().chain(named.iter().map(String::as_str)) {
                out.extend(["json", "jq"].map(|end| format!("{folder}/{module}.{end}")));
            }
        }
        out
    }

    /// The files of `jq`: not its filter `.env`, and not the texts that it gets. For `yq`, its first word is a file too, if there is one.
    fn jq_opens(&self) -> Vec<&str> {
        let (mut out, mut filter, mut texts, mut words) = (Vec::new(), false, false, self.words.iter().skip(1).map(String::as_str));
        while let Some(word) = words.next() {
            match word {
                "--arg" | "--argjson" => drop((words.next(), words.next())),
                "--slurpfile" | "--rawfile" => out.extend(words.nth(1)),
                "--indent" | "-L" => drop(words.next()),
                "-f" | "--from-file" => {
                    filter = true;
                    out.extend(words.next());
                }
                // After these, the other words are texts. Options still count.
                "--args" | "--jsonargs" => texts = true,
                w if is_option(w) => {}
                _ if filter && texts => {}
                w if filter || self.head() == "yq" => out.push(w),
                _ => filter = true,
            }
        }
        out
    }

    /// Does nothing that it is told, in its words or by another command, name a file for it?
    fn only_names(&self) -> bool {
        self.opened().0.is_empty() && !SHELLS.contains(&self.head())
    }

    fn takes_text(&self) -> bool {
        !self.takes_a_list() && (self.only_names() || TEXT.contains(&self.head()) && !(self.head().ends_with("awk") && self.words.iter().any(|w| w.contains("system") || w.contains("getline") || w.contains('|'))))
    }

    /// With `wc --files0-from=-` names come in, and with `sed -f -` its program.
    fn takes_a_list(&self) -> bool {
        let comes_in = |w: &str| w == "-" || w.ends_with("/stdin") || w.ends_with("/fd/0");
        let given = |names: &[&str]| self.after(|w| names.contains(&w)).into_iter().any(comes_in) || self.words.iter().any(|w| names.iter().any(|n| w.strip_prefix(n).is_some_and(|rest| comes_in(rest.trim_start_matches('=')))));
        match self.head() {
            "wc" | "sort" => given(&["--files0-from"]),
            "file" => given(&["-f", "--files-from"]),
            head if MAKES.contains(&head) => given(&["-f", "--file", "--from-file"]),
            "zip" => self.words.iter().any(|w| w == "-@"),
            head if head.ends_with("sum") => self.flag(&['c'], &["check"]),
            _ => false,
        }
    }

    /// Does it say how many lines came in, or whether any did, and none of them?
    fn counts(&self) -> bool {
        let says = || options(self.rest(1), "ABCDdefm", &[]).iter().any(|(n, _)| ["c", "q", "count", "quiet", "silent"].contains(n));
        !self.handed && !self.takes_a_list() && (self.head() == "wc" || self.head().ends_with("sum") || self.head().ends_with("grep") && says())
    }

    /// Can what another command says be a name or a command for this one? For `xargs cat` it can.
    fn takes_names(&self) -> bool {
        let gets = self.join == Join::Pipe || self.handed || self.listens || ["read", "mapfile", "readarray"].contains(&self.head());
        gets && !if self.handed { self.only_names() } else { self.takes_text() }
    }
}

/// The words that can name a file which a command opens.
#[derive(Debug, Default)]
pub struct Opens<'a> {
    /// They can name a folder too, and all that is in it.
    pub any: Vec<&'a str>,
    /// Of these, a folder isn't opened.
    pub files: Vec<&'a str>,
    /// In these, a name can stand anywhere, as in a program.
    pub texts: Vec<&'a str>,
    /// What these commands find, by their numbers in the line, goes on to a program that can open it.
    pub found: Vec<(usize, Search)>,
}

impl Line {
    /// What each command opens, and behind them what one command names and any other one of the line can open.
    pub fn opened(&self) -> Vec<Opens<'_>> {
        // What a loop or `A=k` gives is only named too, if the line does nothing else.
        let names = |one: &Single| one.from.is_empty() && !one.handed && (["", "for"].contains(&one.head()) || one.only_names());
        if self.commands.iter().all(names) {
            return Vec::new();
        }
        let (mut out, mut line) = (Vec::new(), Opens::default());
        for (n, one) in self.commands.iter().enumerate() {
            let mut own = Opens { any: one.from.iter().map(String::as_str).collect(), ..Opens::default() };
            // What `F=.env` and `for F in .env` give stands in each word with `$F` already, if all of them were followed.
            let alone = one.words.is_empty();
            line.texts.extend(one.values.iter().filter(|v| !(alone && v.split_once('=').is_some_and(|(name, _)| self.follows(name)))).map(String::as_str));
            if one.head() == "for" && one.words.get(1).is_some_and(|name| self.follows(name)) {
                out.push(own);
                continue;
            }
            // `ls .env | xargs cat`, `cat $(echo .env)`, and `echo 'cat .env' > a; sh a`
            let goes_on = self.goes_on(n) || one.changes().iter().any(|file| self.starts_file(file, one));
            let (words, folders) = one.opened();
            match one.speaks_of().filter(|_| goes_on) {
                Some(how) => line.found.push((n, how)),
                // What a search passes on was judged as it looked for it, without what it leaves out. So its words don't count again.
                None if goes_on && one.search().is_none() && (MAKES.contains(&one.head()) || !TEXT.contains(&one.head())) => line.any.extend(one.words.iter().map(String::as_str)),
                None => {}
            }
            if folders { &mut own.any } else { &mut own.files }.extend(words);
            // A script that the line starts is read like the line itself.
            let texts = || one.told.iter().chain(one.hears.iter().filter_map(|n| self.below.get(n))).filter(|_| !self.scripts.contains_key(&n)).map(String::as_str);
            line.texts.extend(goes_on.then(texts).into_iter().flatten());
            own.texts.extend((!goes_on && !one.takes_text()).then(texts).into_iter().flatten());
            out.push(own);
        }
        out.push(line);
        out
    }

    /// Do the names that this command says come to one that can open them?
    fn goes_on(&self, n: usize) -> bool {
        let one = &self.commands[n];
        let after = || self.commands[n + 1..].iter().take_while(|c| c.scope != one.scope || c.join == Join::Pipe);
        let counted = one.feeds && after().any(|c| c.scope == one.scope && c.counts());
        !one.followed && !counted && (one.taken || one.feeds && after().any(Single::takes_names) || self.together && self.commands.iter().any(Single::takes_names))
    }

    /// Does a command of the line start the file that this one makes, or give it to a program that can?
    fn starts_file(&self, file: &str, made_by: &Single) -> bool {
        // `-` isn't a file: it is what comes in or goes out. After `>` it is one.
        if file == "-" && !made_by.into.iter().any(|f| f == "-") {
            return false;
        }
        let file = name(file);
        let stem = file.split('.').next().unwrap_or(file);
        let is = |w: &String| w.split(['=', ':', ',']).any(|w| name(w) == file || w == stem);
        !file.is_empty() && file != UNKNOWN && self.commands.iter().filter(|one| !std::ptr::eq(*one, made_by)).any(|one| (PROGRAMS.contains(&one.program()) || !one.is_quiet()) && !one.takes_text() && one.words.iter().chain(&one.from).any(is))
    }
}

/// The modules that a program of `jq` asks for before it starts, each with the other texts of that line, where its folders stand.
fn imports(program: &str) -> Vec<(String, Vec<String>)> {
    let (mut out, mut left) = (Vec::new(), blank(program));
    while let Some(word) = ["import", "include", "module"].into_iter().find(|word| left.starts_with(word)) {
        let mut texts = Vec::new();
        left = blank(&left[word.len()..]);
        while !left.is_empty() && !left.starts_with(';') {
            left = blank(match quoted(left) {
                Some((text, rest)) => {
                    texts.push(text);
                    rest
                }
                None => &left[left.chars().next().map_or(0, char::len_utf8)..],
            });
        }
        left = blank(left.get(1..).unwrap_or_default());
        if word != "module" && !texts.is_empty() {
            out.push((texts.remove(0), texts));
        }
    }
    out
}

/// The text in quotes at the start of `text`, written as in JSON, and what follows it.
fn quoted(text: &str) -> Option<(String, &str)> {
    let mut signs = text.strip_prefix('"')?.char_indices();
    while let Some((at, c)) = signs.next() {
        match c {
            '\\' => drop(signs.next()),
            '"' => {
                // A raw tab or line end, which `jq` takes, is written as JSON wants it.
                let literal: String = text[..at + 2].chars().map(|c| if c.is_control() { format!("\\u{:04x}", u32::from(c)) } else { c.into() }).collect();
                let said = serde_json::from_str(&literal).unwrap_or_else(|_| text[1..at + 1].to_string());
                return Some((said, &text[at + 2..]));
            }
            _ => {}
        }
    }
    None
}

/// `text` without the blanks and comments at its start.
fn blank(mut text: &str) -> &str {
    loop {
        text = text.trim_start();
        match text.strip_prefix('#') {
            Some(comment) => text = comment.split_once('\n').map_or("", |(_, rest)| rest),
            None => return text,
        }
    }
}

#[cfg(test)]
mod tests {
    use super::super::read;
    use super::*;

    /// How the names of what lies in a place begin.
    fn inside(how: &Search, place: &str) -> String {
        if how.is_alone() { String::new() } else { how.lead(place) }
    }

    /// All that the line opens, as far as its words say it.
    fn opened(line: &str) -> Vec<String> {
        let read = read(line);
        assert!(!read.lost, "{line}");
        opened_in(&read)
    }

    fn opened_in(read: &Line) -> Vec<String> {
        let all = read.opened();
        let texts = all.iter().flat_map(|one| &one.texts).flat_map(|t| t.split(|c: char| c.is_whitespace() || "'\"()=;".contains(c)));
        // As if a `.env` lay in each place that is looked through.
        let finds = |how: &Search| how.places.iter().any(|p| p.contains(".env") && how.sees(p, 'f', 0).takes || how.sees(&(inside(how, p) + ".env"), 'f', 1).takes);
        let looks = read.commands.iter().filter_map(Single::search).filter(|how| how.deep && finds(how)).map(|_| ".env");
        let told = all.iter().flat_map(|one| &one.found).filter(|(_, how)| finds(how)).map(|_| ".env");
        let given = all.iter().flat_map(|one| one.any.iter().chain(&one.files)).copied().chain(texts).map(|w| if read.found(w).is_some_and(|(how, ..)| finds(how)) { ".env" } else { w });
        let started = read.scripts.values().flat_map(|script| opened_in(&script.line));
        let mut out: Vec<String> = given.chain(looks).chain(told).filter(|w| w.contains(".env")).map(String::from).chain(started).collect();
        out.sort();
        out.dedup();
        out
    }

    #[test]
    fn a_name_that_nothing_opens_isnt_read() {
        for line in [
            "ls -la .env", "[ -f .env ] && echo yes", "test -f .env || echo 'no .env here'", "[[ -e .env ]] && cat README.md", "echo 'put it into .env'", "git commit -m 'read .env at the start'", "git check-ignore -v .env", "touch .env", "chmod 600 .env", "rm -f .env",
            "find . -name .env", "find . -name '.env*' -not -path './a/*' | head", "find . -name .env | xargs ls -la", "echo A=b >> .env", "cp .env.example .env.local && cat .env.local.example | head -0; stat .env", "F=.env; [ -f \"$F\" ] && echo there",
            "for f in .env .env.local; do [ -f $f ] && echo \"$f\"; done", "cat > notes.md <<'EOF'\nput it into .env\nEOF", "cat > notes.md <<'EOF'\nput it into .env\nEOF\ngit add notes.md", "git commit -F - <<'EOF'\nread .env\nEOF", "tee .env <<< A=b",
            "grep -n '\\.env' .gitignore", "grep -rn .env lib --include=*.ts", "rg -n '\\.env' lib", "sed -n 's/.env/x/p' README.md", "jq .env package.json", "jq --arg a .env '.scripts' package.json", "gh pr create --title 'read .env' --body 'from .env'", "git log --oneline -- .env",
            "ls .env | wc -l", "bash -c 'ls .env'", "time ls .env", "timeout 5 ls .env", "echo \"$(basename .env)\"", "cd a && cat README.md # not .env", "git status --short .env; git diff --stat | cat", "eval 'ls .env'; cat README.md",
            "cp .env.example .env", "mv .env.example .env", "ln -sf .env.local .env", "install -m 600 .env.example .env", "rsync -t --exclude=.env a .env", "rsync -a --exclude .env a /tmp/b",
        ] {
            let mut got = opened(line);
            got.retain(|w| !w.contains(".env.") && w != ".gitignore");
            assert_eq!(got, [""; 0], "{line}");
        }
    }

    /// Where nobody knows it, the name counts.
    #[test]
    fn a_name_that_something_can_open_is_read() {
        for line in [
            "cat .env", "head -5 .env | wc -l", "cat < .env", "while read l; do echo \"$l\"; done < .env", "python3 -c \"print(open('.env').read())\"", "python3 - <<'E'\nprint(open('.env').read())\nE", "node -e \"fs.readFileSync('.env')\"", "mytool .env",
            "ls .env | xargs cat", "find . -name .env | xargs cat", "find . -name .env | xargs -I{} sh -c 'cat {}'", "find . -name .env -exec cat {} +", "cat $(ls .env)", "cat `ls .env`", "echo .env | xargs cat", "{ echo .env; } | xargs cat", "ls .env | while read f; do cat \"$f\"; done",
            "bash -c 'ls .env' | xargs cat", "mapfile -t a < <(ls .env); cat \"${a[0]}\"", "sh -c 'cat .env'", "sh -c 'cat \"$1\"' _ .env", "eval 'cat .env'", "sudo cat .env", "env -S 'cat .env'", "xargs -a .env echo", "source .env", ". .env", "cp .env a", "cp -t a .env", "mv .env a; cat a",
            "echo 'cat .env' > a.sh; bash a.sh", "cat > a.py <<'E'\nopen('.env')\nE\npython3 a.py", "cat > a.sh <<'E'\ncat .env\nE\nchmod +x a.sh && ./a.sh", "tee a.sh <<< 'cat .env' && sh ./a.sh", "echo 'cat .env' | sh", "cat <<'E' | python3 -\nopen('.env')\nE",
            "grep KEY .env", "grep -f .env README.md", "grep -rn KEY . .env", "git show HEAD:.env", "git diff .env", "git log -p -- .env", "git add .env", "git commit -F .env", "gh pr create --body-file .env", "gh gist create .env", "sed -n 1,5p .env", "sed '1r .env' README.md", "sed -f .env a",
            "jq . .env", "jq --rawfile a .env . b", "awk '{print}' .env", "awk 'BEGIN { while ((getline l < \".env\") > 0) print l }'", "F=.env; cat $F", "F=.env; ls $F; cat $F", "for f in a .env; do cat $f; done", "export F=.env; python3 a.py", "docker run --env-file=.env a", "curl -d @.env b",
            "ls .env && cat .env", "diff .env a", "wc -l .env", "s=a/b; cat $s:h/.env", "s=a/b; cat \"$s:h/.env\"", "s=.env.b; cat $s:r", "s=a/.env; cat $s:t", "cat $(echo .env)", "$(echo cat) .env", "tar czf a.tgz .env", "zip a.zip .env", "scp .env a:", "ln -s .env a; cat a", "mv .env a", "mv -t ../a .env", "cp -t ../a .env", "install -t ../a .env", "rsync -t .env a:",
        ] {
            assert!(!opened(line).is_empty(), "{line}: {:?}", read(line).opened());
        }
    }

    /// Which of these files a command opens, by their numbers from 1, in a project that holds nothing else.
    fn opens(line: &str, files: &[&str]) -> String {
        let read = read(line);
        let behind = read.commands.iter().flat_map(|one| &one.words).find_map(|word| read.found(word)).map(|(how, ..)| how.clone());
        let how = behind.or_else(|| read.commands.iter().find_map(Single::search)).unwrap_or_else(|| panic!("{line}"));
        // `p` is the project itself, seen from the folder around it.
        let way = |place: &str, file: &str| match place.trim_start_matches("./").trim_end_matches('/') {
            "" | "." | "p" => Some(file.to_string()),
            top if top == file => Some(String::new()),
            top => file.strip_prefix(top)?.strip_prefix('/').map(String::from),
        };
        let met = |place: &str, way: &str| {
            let lead = inside(&how, place);
            let (mut called, parts) = (lead.trim_end_matches('/').to_string(), way.split('/').filter(|p| !p.is_empty()).count());
            for depth in 0..parts {
                if !how.sees(&called, 'd', depth).enters {
                    return false;
                }
                called = lead.clone() + &way.split('/').take(depth + 1).collect::<Vec<_>>().join("/");
            }
            how.sees(if parts == 0 { place } else { &called }, 'f', parts).takes
        };
        (1..).zip(files).filter(|(_, file)| how.places.iter().any(|place| way(place, file).is_some_and(|way| met(place, &way)))).map(|(n, _)| n.to_string()).collect()
    }

    /// What the programs themselves opened: GNU tar 1.35, rsync 3.2.8, git 2.43, GNU grep 3.11, ripgrep 14.1 and GNU find, each with these patterns.
    #[test]
    fn each_program_leaves_out_what_it_really_does() {
        let files = [".env", "a/.env", "a/secrets/b.json", "secrets/bank.json"];
        let lines = [
            "tar czf /tmp/a.tgz --exclude='{}' .",
            "tar czf /tmp/a.tgz --exclude='{}' secrets a .env lib",
            "rsync -a --exclude='{}' ./ /tmp/b/",
            "rsync -a --exclude='{}' p /tmp/b/",
            "git grep -l k -- ':!{}'",
            "grep -rl k . --exclude='{}'",
            "grep -rl k . --exclude-dir='{}'",
            "rg --hidden -l k -g '!{}'",
            "rg --hidden -l k a secrets .env lib -g '!{}'",
            "find . -type f -not -path '{}' | xargs cat",
            "find . -type f -not -name '{}' | xargs cat",
            "find a secrets .env lib -path '{}' -prune -o -type f -print | xargs cat",
        ];
        // A Mac has another `tar`, `grep` and `ls`, and gal reads them with more care. Its `tar` reads a pattern such as `*/.env`
        // otherwise, and its `grep` takes no `/` at the end of a folder: gal counts on neither, so all of it is read.
        let mac = cfg!(target_os = "macos");
        let tar = |linux| if mac { "1234" } else { linux };
        for (pattern, opened) in [
            ("./.env", ["234", "1234", "1234", "1234", "234", "1234", "1234", "1234", "1234", "234", "1234", "1234"]),
            (".env", ["34", "34", "34", "34", "234", "34", "1234", "34", "134", "1234", "34", "234"]),
            ("/.env", ["1234", "1234", "234", "1234", "234", "1234", "1234", "234", "1234", "1234", "1234", "1234"]),
            ("*.env", ["34", "34", "34", "34", "34", "34", "1234", "34", "134", "34", "34", "34"]),
            ("*/.env", [tar("34"), tar("134"), "134", "34", "134", "1234", "1234", "134", "134", "34", "1234", "134"]),
            ("**/.env", [tar("34"), tar("134"), "34", "34", "134", "1234", "1234", "34", "134", "34", "1234", "134"]),
            ("secrets", ["12", "12", "12", "12", "123", "1234", "12", "12", "124", "1234", "1234", "123"]),
            ("secrets/", ["1234", "1234", "12", "12", "123", "1234", if mac { "1234" } else { "12" }, "12", "124", "1234", "1234", "1234"]),
            ("./secrets", ["123", "1234", "1234", "1234", "123", "1234", "1234", "1234", "1234", "1234", "1234", "1234"]),
            ("/secrets", ["1234", "1234", "123", "1234", "123", "1234", "1234", "123", "1234", "1234", "1234", "1234"]),
            ("secrets/*", ["12", "12", "12", "12", "123", "1234", "1234", "123", "123", "1234", "1234", "123"]),
            ("./secrets/*", ["123", "1234", "1234", "1234", "123", "1234", "1234", "1234", "1234", "123", "1234", "1234"]),
            ("secrets/**", ["12", "12", "12", "12", "123", "1234", "1234", "123", "123", "1234", "1234", "123"]),
            ("**/secrets/**", [tar("12"), tar("124"), "12", "12", "124", "1234", "1234", "12", "12", "12", "1234", "124"]),
            ("*/secrets/*", [tar("12"), tar("124"), "124", "12", "124", "1234", "1234", "124", "124", "12", "1234", "124"]),
            ("a/secrets", ["124", "124", "124", "124", "124", "1234", "1234", "124", "124", "1234", "1234", "124"]),
            ("./a/*", ["14", "1234", "1234", "1234", "14", "1234", "1234", "1234", "1234", "14", "1234", "1234"]),
            ("bank.json", ["123", "123", "123", "123", "1234", "123", "1234", "123", "123", "1234", "123", "1234"]),
            ("*bank.json", ["123", "123", "123", "123", "123", "123", "1234", "123", "123", "123", "123", "123"]),
            ("secrets/bank.json", ["123", "123", "123", "123", "123", "1234", "1234", "123", "123", "1234", "1234", "123"]),
        ] {
            for (line, opened) in lines.iter().zip(opened) {
                let line = line.replace("{}", pattern);
                // `:!/a` begins at the top of the repository, and gal doesn't know where that is.
                let opened = if line.contains(":!/") { "1234" } else { opened };
                assert_eq!(opens(&line, &files), opened, "{line}");
            }
        }
    }

    #[test]
    fn a_search_leaves_out_what_its_words_say() {
        let files = ["a.ts", "a.js", "a.py", ".env", "lib/b.ts", "lib/.env", "node_modules/c.ts", ".git/d.js"];
        let mut wrong = Vec::new();
        // On a Mac, a `/` at the end names no folder to `grep`, and `ls -I` takes no pattern.
        let mac = cfg!(target_os = "macos");
        for (line, opened) in [
            ("grep -rn a . --include=*.ts --include '*.js' --exclude=.env --exclude-dir node_modules --exclude-dir=.git/", if mac { "1258" } else { "125" }), ("grep -rn --exclude .env -e a --exclude-dir={node_modules,.git} --include=*.{ts,js} .", "1235"),
            ("grep -rn --include=*.{ts,js} --exclude .env -e a --exclude-dir={node_modules,.git} .", "125"), ("grep -rn a --exclude='*.ts' --include='*.ts' .", "12345678"), ("grep -rn a --include='*.ts' --exclude='*.ts' .", ""),
            ("grep -d recurse a . --exclude=.env", "123578"), ("grep --directories=recurse a . --exclude=.env", "123578"), ("grep -rIl a . --exclude-from=ignored", "12345678"), ("grep -r --files-with-matches a", "12345678"),
            ("rg a", "12357"), ("rg --hidden a", "12345678"), ("rg -. a", "12345678"), ("rg -u a", "12357"), ("rg -uu a", "12345678"), ("rg --no-ignore a lib", "5"), ("rg -nuuu a", "12345678"),
            ("rg -g '*.{ts,js}' -g '!*.env' a", "1257"), ("rg --glob=!lib/ a lib", "5"), ("rg --hidden --glob=!lib/ a", "123478"), ("rg -g 'lib/*.ts' a", "5"), ("rg -g '*.env' a", "46"), ("rg -g '!*.env' -g '*.env' a", "46"), ("rg -g '*.env' -g '!*.env' a", ""),
            ("rg --hidden -g '!*.ENV' a", "12345678"), ("rg --hidden --iglob '!*.ENV' a", "123578"), ("rg --iglob '*.ENV' a", "46"), ("rg --glob-case-insensitive -g '*.ENV' a", "46"), ("rg --hidden -g '!lib/**' -g '!.env' a", "12378"),
            ("git grep -n a -- '*.ts'", "157"), ("git grep a -- lib", "56"), ("git grep a -- 'lib/*.ts' ':!*.env'", "5"), ("git grep a -- . ':!*.env'", "123578"), ("git grep a -- ':(exclude)lib' ':^a.*'", "478"), ("git grep a -- './lib/'", "56"),
            ("ag --ignore lib a", "1237"), ("ag -u --ignore-dir=lib a", "123478"), ("ag a", "12357"), ("ag --hidden a", "12345678"),
            ("tar cz --exclude=a.py --exclude 'lib*' .", "12478"), ("tar -c --exclude=.env -f /tmp/a.tar --exclude='*.ts' .", "238"), ("tar -cf /tmp/a.tar . --exclude=.env", "12345678"), ("tar czf /tmp/a.tgz --exclude={.env,node_modules,.git} .", "1235"), ("tar czfC /tmp/a.tgz lib --exclude=.env .", "123578"),
            ("tar --anchored --exclude=.env -czf /tmp/a.tgz .", "12345678"),
            ("zip -r /tmp/a.zip . -x '*.env' './.git/*'", "123578"), ("zip -r /tmp/a.zip . -x '*.env' '.git/*' 'node_modules/*'", "1235"), ("zip -r /tmp/a.zip lib -x lib", "56"), ("zip -r /tmp/a.zip . -i '*.ts' -x 'lib/*'", "17"), ("zip -qr /tmp/a.zip . -x@ignored", "12345678"), ("zip /tmp/a.zip a.ts .env", "14"),
            ("cp -r a.py lib /tmp/c", "356"), ("cp -at /tmp/c lib", "56"), ("scp -r lib a.py me:", "356"), ("diff -r --exclude=.env lib lib", "5"),
            ("rsync -a --exclude=.env --exclude='lib/' ./ /tmp/b", "12378"), ("rsync -a --include=.env --exclude='.*' ./ /tmp/b", "1234567"), ("rsync -a --exclude='.*' --include=.env ./ /tmp/b", "12357"), ("rsync -a --include='*/' --include='*.ts' --exclude='*' ./ /tmp/b", "157"),
            ("rsync -a --filter='- .env' --filter='- /lib/***' ./ /tmp/b", "12378"), ("rsync -a -f '. rules' --exclude=.env ./ /tmp/b", "12345678"), ("rsync -a --exclude-from=ignored ./ /tmp/b", "12345678"), ("rsync -aR --exclude=/lib ./lib /tmp/b", ""), ("rsync -a --exclude=/lib lib /tmp/b", ""), ("rsync -a --exclude=/lib lib/ /tmp/b", "56"),
            ("find . -name '*.ts' -o -name '*.js' | xargs cat", "12578"), ("find . -name '*.ts' -not -path '*/node_modules/*' | xargs cat", "15"), ("find . \\( -name node_modules -o -name .git \\) -prune -o -type f -print | xargs cat", "123456"), ("find . -name node_modules -prune -o -name .git -prune -o -type f | xargs cat", "123456"),
            ("find . -maxdepth 1 -type f | xargs cat", "1234"), ("ls | xargs cat", "123"), ("ls -A | xargs cat", "1234"), ("ls -a lib | xargs cat", "56"), ("ls -A -I '*.env' | xargs cat", if mac { "" } else { "123" }), ("find . -maxdepth 0 -exec cat {} +", ""), ("find . -type f | sed 's|^\\./||' | grep -v '^lib/' | xargs cat", "123478"), ("find . -type f | awk '!/env/' | xargs cat", "123578"), ("find . -mindepth 2 -name .env | xargs cat", "6"), ("find lib -type f ! -name '.*' | xargs cat", "5"), ("find . -iname '*.ENV' | xargs cat", "46"), ("find . -type d | xargs ls", ""), ("find . -type f -size +1k | xargs cat", "12345678"), ("find . -type f -newer a.ts | xargs cat", "12345678"),
            ("find . -type f | grep -v '\\.env$' | xargs cat", "123578"), ("find . -type f | grep '\\.ts$' | xargs cat", "157"),
        ] {
            let got = opens(line, &files);
            wrong.extend((got != opened).then(|| format!("{line}: {got}, not {opened}")));
        }
        assert!(wrong.is_empty(), "{wrong:#?}");
        let search = |line: &str| read(line).commands.iter().find_map(Single::search).unwrap();
        for (line, ignored, new) in [("grep -rn a .", true, true), ("rg a", false, true), ("rg -u a", true, true), ("rg --no-ignore a lib", true, true), ("git grep a", true, false), ("git grep --untracked a", false, true), ("git grep --no-index a", true, true), ("ag a", false, true), ("ag -u a", true, true), ("tar c .", true, true)] {
            let s = search(line);
            assert_eq!((s.ignored, s.new), (ignored, new), "{line}");
        }
        for line in ["tar xf a.tgz -C lib", "tar -tzf a.tgz", "ls -R lib", "cp a b", "git log"] {
            assert!(read(line).commands.iter().all(|o| o.search().is_none()), "{line}");
        }
        assert!(!search("rg --files lib").deep && !search("grep a b").deep);
        // Nobody knows what `$A` is. `$A/lib` is taken for a folder outside.
        assert!(search("rg a $A").anywhere && search("grep -rn a lib $(b)").anywhere);
        assert!(!search("rg a $A/lib").anywhere && !search("A=lib; rg a $A").anywhere && !search("grep a $A").anywhere);
        // `cp -tr a` copies `a` into the folder `r`.
        assert!(search("cp -at b a").deep && read("cp -tr a").commands[0].search().is_none());
    }
}
