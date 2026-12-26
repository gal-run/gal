//! A script that a line makes and then starts itself, as in `cat > a.sh <<'E'` and `bash a.sh`. All of it stands in the line, so it is read like one. And a line that
//! does the same as a script which was there before.

use super::program::{find, once};
use super::{has_sign, read_in, shown, Line, Single, PROGRAMS, SHELLS, UNKNOWN};
use regex::{Captures, Regex};
use std::collections::hash_map::RandomState;
use std::collections::BTreeMap;
use std::hash::{BuildHasher, Hasher};
use std::path::Path;
use std::sync::LazyLock;

/// So many scripts can make one another.
pub const NESTED: usize = 3;

#[derive(Debug)]
pub struct Script {
    /// The commands that start it, by their numbers in the line.
    pub by: Vec<usize>,
    pub text: String,
    pub line: Line,
}

/// A line with the folders written out that a shell tells for sure: the one where it starts, the top of the repository, and what `mktemp` makes. What stands behind a `cd` can be
/// another one, and so can what stands in a loop. There `$PWD` is the folder of its command, and a name that keeps it, as in `D=$PWD`, isn't known.
pub fn written_out(line: &str, start: &str, top: impl FnOnce() -> Option<String>, temporary: &str) -> String {
    let odd = once!(r"\(\s*\)\s*(?:[{(\[]|(?:if|for|while|until|case|select)\b)|(?:^|[;&|({`\n]|\b(?:do|then|else|builtin|command)\s)\s*\\?(?:function|alias|eval|source|trap|hash|enable|\.)\s");
    if !["pwd", "PWD", "--show-toplevel", "mktemp"].iter().any(|word| line.contains(word)) || odd.is_match(line) {
        return line.into();
    }
    // A name with a sign in it that means something to the shell stays as it is.
    let is_plain = |folder: &str| folder.chars().all(|c| c.is_alphanumeric() || "/._-+@,:=".contains(c));
    let mut line = line.to_string();
    if line.contains("mktemp") && !line.contains("TMPDIR") && !line.contains("PATH=") && is_plain(temporary) {
        let asks = once!(r"(?:\$\(|`)\s*mktemp((?:\s+(?:-[dqt]+|--directory|--quiet))*)(?:\s+([\w./+@-]+))?(?:\s+2>\s*/dev/null)?\s*(?:\)|`)");
        line = asks.replace_all(&line, |one: &Captures| filled_in(&one[1], one.get(2).map_or("tmp.XXX", |m| m.as_str()), temporary).unwrap_or(one[0].into())).into_owned();
    }
    let goes = once!(r"\b(?:cd|pushd|popd)\b");
    let is_first = |line: &str, at: usize| !goes.is_match(&line[..at]) && !once!(r"\b(?:for|while|until|select)\b").is_match(&line[..at]);
    if line.contains("--show-toplevel") && !once!(r"\b(?:init|clone|worktree|submodule|GIT_\w+|PATH=)").is_match(&line) {
        let asks = once!(r#"(?:\b(cd|pushd)\s+"?)?(?:\$\(|`)\s*git\s+rev-parse\s+--show-toplevel(?:\s+2>\s*/dev/null)?(?:\s*\|\|\s*(?:pwd|echo\s+"?(?:\.|\$PWD)"?))?\s*(?:\)|`)"#);
        if let Some(top) = top().filter(|top| is_plain(top)) {
            let whole = line.clone();
            let put = |one: &Captures| {
                let (at, all) = (one.get(0).map_or(0, |m| m.start()), &one[0]);
                if is_first(&whole, at) { format!("{}{top}", &all[..all.find(['$', '`']).unwrap_or(0)]) } else { all.into() }
            };
            line = asks.replace_all(&whole, put).into_owned();
        }
    }
    if line.contains("pwd") || line.contains("PWD") {
        let (whole, stays) = (line.clone(), !goes.is_match(&line));
        let put = |one: &Captures| {
            let keeps = one.get(1).map_or("", |m| m.as_str());
            let folder = match is_first(&whole, one.get(0).map_or(0, |m| m.start())) {
                _ if stays => "$PWD",
                true if is_plain(start) => start,
                _ if keeps.is_empty() => "$PWD",
                _ => UNKNOWN,
            };
            format!("{keeps}{folder}")
        };
        line = once!(r#"(\b[A-Za-z_]\w*="?)?(?:\$\(\s*pwd(?:\s+-[LP])?\s*\)|`\s*pwd(?:\s+-[LP])?\s*`|\$PWD\b|\$\{PWD\})"#).replace_all(&whole, put).into_owned();
    }
    line
}

/// What `mktemp` makes with these options from this name. Without `X` in it, or in a folder of the project, it can be anything.
fn filled_in(options: &str, name: &str, temporary: &str) -> Option<String> {
    let has = |letter: char, long: &str| options.split_whitespace().any(|o| o == long || !o.starts_with("--") && o.contains(letter));
    let at = Path::new(name).parent().filter(|at| name.starts_with('/') && [temporary.trim_end_matches('/'), "/tmp", "/var/tmp", "/dev/shm"].iter().any(|t| Path::new(t) == *at));
    let folder = if name == "tmp.XXX" || has('t', "-t") && !name.contains('/') { Path::new(temporary) } else { at? };
    let (called, signs, end) = (Path::new(name).file_name()?.to_str()?, once!("X{3,}"), if has('d', "--directory") { new_folder() } else { "XXX" });
    signs.is_match(called).then(|| folder.join(signs.replace(called, end).as_ref()).to_string_lossy().into_owned())
}

/// Stands in the name of each folder that `mktemp -d` makes. Nobody can have written it before.
fn new_folder() -> &'static str {
    static NAME: LazyLock<String> = LazyLock::new(|| format!("XXX{:016x}", RandomState::new().build_hasher().finish()));
    &NAME
}

/// Is this a folder that `mktemp -d` makes?
pub fn is_temporary(path: &Path) -> bool {
    path.file_name().is_some_and(|name| name.to_string_lossy().contains(new_folder()))
}

/// A word with `*` for each part that nobody knows before the command runs.
pub fn starred(word: &str) -> String {
    once!(r"\$(?:_|[A-Za-z0-9]\w*)?").replace_all(word, "*").into_owned()
}

impl Single {
    /// The file that it starts as a script or as a program: `bash a.sh`, `. a.sh`, `./a` and `python3 a.py`.
    pub fn starts_file(&self) -> Option<&str> {
        let program = || self.words.iter().skip(1).filter(|_| self.starts_a_file()).find(|word| !word.starts_with('-') && word.contains(['.', '/']));
        self.script.as_ref().or_else(program).map(String::as_str).filter(|file| !file.contains(['$', '*', '?', '[']) && !has_sign(file))
    }

    /// The program that reads this text of a file which it starts, if it is no shell.
    pub fn reader(&self, text: &str) -> Option<&str> {
        let first = text.lines().next().filter(|line| line.starts_with("#!")).unwrap_or_default();
        // `bash a.py` reads it as a shell does, whatever it says itself.
        let said = || PROGRAMS.iter().copied().find(|program| first.contains(program));
        if self.script.is_none() { Some(self.program()) } else { said().filter(|_| !SHELLS.contains(&self.head()) && ![".", "source"].contains(&self.head())) }
    }

    /// A line that does the same as this text of a file in that folder.
    pub fn as_a_line(&self, text: &str, folder: &str) -> String {
        if let Some(program) = self.reader(text) {
            // What it gets can be the folder that it goes through.
            let quoted = |word: &String| if word.contains('$') || has_sign(word) { format!(" \"{UNKNOWN}\"") } else { format!(" '{}'", word.replace('\'', "'\\''")) };
            let gets: String = self.words.iter().skip_while(|word| Some(word.as_str()) != self.starts_file()).skip(1).map(quoted).collect();
            return format!("{program} -{gets} <<'GAL_END_OF_A_PROGRAM'\n{text}\nGAL_END_OF_A_PROGRAM\n");
        }
        if !folder.chars().all(|c| c.is_alphanumeric() || "/._-+@".contains(c)) {
            return text.into();
        }
        // A script often looks where it lies, as in `cd "$(dirname "$0")"` and `A=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)`.
        let own = once!(r#"\$\(dirname (?:-- )?"?\$(?:0|\{0\}|BASH_SOURCE|\{BASH_SOURCE(?:\[0\])?\})"?\)|\$\{(?:0|BASH_SOURCE(?:\[0\])?)%/\*\}"#).replace_all(text, folder);
        once!(r#"\$\((?:CDPATH= ?)?cd (?:-P )?(?:-- )?"?(/[\w./+@-]*)"?(?: ?&?>\s?/dev/null)?(?: 2>&1)? && pwd(?: -P)?\)"#).replace_all(&own, "$1").into_owned()
    }
}

impl Line {
    /// The scripts that the line starts, each by the number of the command that makes it. One that gal can't read isn't among them.
    pub(super) fn find_scripts(&self, deep: usize) -> BTreeMap<usize, Script> {
        let mut out: BTreeMap<usize, Script> = BTreeMap::new();
        let starts = self.commands.iter().enumerate().filter(|_| deep < NESTED).filter_map(|(by, one)| Some((by, one, one.script.as_deref()?)));
        for (by, one, file) in starts {
            let Some((made, text)) = self.made(file, by) else { continue };
            if let Some(script) = out.get_mut(&made) {
                script.by.push(by);
                continue;
            }
            // `./a.py` says itself which program reads it.
            let is_other = !SHELLS.contains(&one.head()) && text.starts_with("#!") && !text.lines().next().is_some_and(|first| first.contains("sh"));
            let line = read_in(&text, &text, deep + 1);
            if !is_other && !line.lost {
                out.insert(made, Script { by: vec![by], text, line });
            }
        }
        out
    }

    /// What a command before this one wrote into a file, and which one it is. None if several did, or if nobody knows what it wrote.
    fn made(&self, file: &str, before: usize) -> Option<(usize, String)> {
        let way = |word: &str| shown(word).trim_start_matches("./").to_string();
        let mut all = self.commands[..before].iter().enumerate().filter(|(_, one)| one.puts() && one.changes().iter().any(|to| way(to) == way(file)));
        let (Some((n, one)), None) = (all.next(), all.next()) else { return None };
        let told: Vec<&String> = one.told.iter().chain(one.hears.iter().filter_map(|n| self.below.get(n))).collect();
        match (one.head(), &told[..]) {
            ("cat", [text]) if one.words.len() == 1 && one.from.is_empty() => Some((n, text.to_string())),
            ("tee", [text]) if one.from.is_empty() => Some((n, text.to_string())),
            ("echo", []) => Some((n, one.words[1..].iter().filter(|w| *w != "-e" && *w != "-n").map(|w| shown(w)).collect::<Vec<_>>().join(" "))),
            _ => None,
        }
    }
}

#[cfg(test)]
mod tests {
    use super::super::read;
    use super::*;

    /// The commands of the scripts in a line, those of a script in a script too.
    fn started(line: &Line) -> Vec<String> {
        line.scripts.values().flat_map(|script| script.line.commands.iter().map(|one| one.words.join(" ")).chain(started(&script.line))).collect()
    }

    #[test]
    fn what_a_line_writes_and_then_starts_is_read() {
        for (line, commands) in [
            ("cat > a.sh <<'E'\nx 1\ny\nE\nbash a.sh", vec!["x 1", "y"]),
            ("cat > /tmp/a.sh <<'E'\nx\nE\nchmod +x /tmp/a.sh && timeout 5 /tmp/a.sh b", vec!["x"]),
            ("cat > a.sh <<'E'\nx\nE\nsh -ex ./a.sh | tail -1", vec!["x"]),
            ("cat > ./a.sh <<'E'\n#!/usr/bin/env bash\nx\nE\n./a.sh", vec!["x"]),
            ("tee a.sh <<< 'x' && . ./a.sh", vec!["x"]),
            ("echo 'x 1' > a.sh; source a.sh", vec!["x 1"]),
            ("cat > a.sh <<E\nx \\$1\nE\nsh a.sh b", vec!["x $1"]),
            ("cat > a.sh <<'E'\ncat > b.sh <<'F'\nx\nF\nbash b.sh\nE\nbash a.sh; bash a.sh", vec!["cat", "bash b.sh", "x"]),
            // Another one than the line made, or one that it changed again
            ("cat > a.sh <<'E'\nx\nE\nbash b.sh", vec![]),
            ("cat > a.sh <<'E'\nx\nE\necho y >> a.sh; bash a.sh", vec![]),
            ("bash a.sh; cat > a.sh <<'E'\nx\nE", vec![]),
            ("sed s/a/b/ c > a.sh; bash a.sh", vec![]),
            // It is no script of a shell, or gal can't read it.
            ("cat > a <<'E'\n#!/usr/bin/env python3\nx\nE\n./a", vec![]),
            ("cat > a.py <<'E'\nx\nE\npython3 a.py", vec![]),
            ("cat > a.sh <<'E'\neval \"$(x)\"\nE\nbash a.sh", vec![]),
            ("cat > a.sh <<'E'\nx\nE\ncat a.sh", vec![]),
        ] {
            let read = read(line);
            assert!(!read.lost, "{line}");
            assert_eq!(started(&read), commands, "{line}");
        }
    }

    #[test]
    fn what_a_file_holds_that_a_command_starts_is_a_line() {
        const PYTHON: &str = "#!/usr/bin/env python3\nx";
        let program = |start: &str, text: &str| format!("{start} <<'GAL_END_OF_A_PROGRAM'\n{text}\nGAL_END_OF_A_PROGRAM\n");
        for (command, text, file, line) in [
            ("bash -e a.sh b", "x", Some("a.sh"), "x".into()),
            (". ./a.sh", "x", Some("./a.sh"), "x".into()),
            ("./a b", "#!/bin/sh\nx", Some("./a"), "#!/bin/sh\nx".into()),
            ("./a", PYTHON, Some("./a"), program("python -", PYTHON)),
            ("./a 'b c' $D", PYTHON, Some("./a"), program("python - 'b c' \"$_\"", PYTHON)),
            ("bash ./a", PYTHON, Some("./a"), PYTHON.into()),
            ("python3 -u /tmp/a.py b.txt", "x", Some("/tmp/a.py"), program("python - 'b.txt'", "x")),
            ("deno run -A a.ts", "x", Some("a.ts"), program("deno -", "x")),
            ("python3 -m pytest a.py", "x", None, String::new()),
            ("python3 -c 'x' a.py", "x", None, String::new()),
            ("bash \"$F\"", "x", None, String::new()),
            ("cat a.sh", "x", None, String::new()),
            // Where it lies
            ("sh a.sh", "cd \"$(dirname \"$0\")\" && x", Some("a.sh"), "cd \"/p/q\" && x".into()),
            ("sh a.sh", "cd $(dirname $0)/..; x", Some("a.sh"), "cd /p/q/..; x".into()),
            ("sh a.sh", "A=\"$(cd \"$(dirname \"${BASH_SOURCE[0]}\")/..\" && pwd)\"\nx", Some("a.sh"), "A=\"/p/q/..\"\nx".into()),
            ("sh a.sh", "A=$(cd -- \"$(dirname -- \"$0\")\" >/dev/null 2>&1 && pwd -P); x \"${0%/*}\"", Some("a.sh"), "A=/p/q; x \"/p/q\"".into()),
            ("sh a.sh", "cd \"$(dirname \"$1\")\" && x", Some("a.sh"), "cd \"$(dirname \"$1\")\" && x".into()),
        ] {
            let read = read(command);
            let one = &read.commands[0];
            assert_eq!(one.starts_file(), file, "{command}");
            assert_eq!(file.map_or(String::new(), |_| one.as_a_line(text, "/p/q")), line, "{command}");
        }
        // A folder that would be several words
        assert_eq!(read("sh a.sh").commands[0].as_a_line("cd \"$(dirname \"$0\")\"", "/p q"), "cd \"$(dirname \"$0\")\"");
    }
}
