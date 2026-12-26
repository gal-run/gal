//! Lines that name what is gone. Git knows what the project had once, so this is no guess (question 011).
//!
//! It is shown as a question, and no fault is counted: a line may name on purpose what isn't there any more, or what lies in another project.

use crate::finish::asks_git;
use crate::portable;
use crate::second::heard;
use crate::walk::Walked;
use regex::Regex;
use serde::Serialize;
use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::path::Path;
use std::sync::OnceLock;
use std::time::Duration;

/// A line that names a file or a folder which isn't there any more.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct Gone {
    /// Where the line stands. A project often has the same text for two agents.
    pub files: Vec<String>,
    pub line: usize,
    pub name: String,
    /// Since this day, by this commit.
    pub day: String,
    pub commit: String,
    /// What it is called now, if git sees that it was renamed.
    pub now: Option<String>,
}

/// So long git may look. In 23,000 commits it takes 0.2 seconds.
const MOST: Duration = Duration::from_secs(1);
/// A longer text isn't read, and no more names are asked about.
const LONG: u64 = 1 << 20;
const NAMES: usize = 1_000;

fn once<'a>(at: &'a OnceLock<Regex>, pattern: &str) -> &'a Regex {
    at.get_or_init(|| Regex::new(pattern).expect("a pattern of ours"))
}

/// What a line names: words in backticks, and the places of its links.
fn names(line: &str) -> Vec<&str> {
    static WORDS: OnceLock<Regex> = OnceLock::new();
    static PLACE: OnceLock<Regex> = OnceLock::new();
    static END: OnceLock<Regex> = OnceLock::new();
    let words = once(&WORDS, r"`([^`\s]+)`|\]\(([^)\s]+)\)").captures_iter(line).filter_map(|c| Some(c.get(1).or(c.get(2))?.as_str()));
    // A line number or a part of a page can stand behind it.
    let plain = words.map(|w| &w[..once(&END, r"(:\d+(-\d+)?)?(#.*)?$").find(w).map_or(w.len(), |m| m.start())]);
    // With a folder in it, or an ending. `@a/b` is a package, and `/a` and `~/a` lie elsewhere.
    plain.filter(|w| w.len() < 300 && once(&PLACE, r"^(\.{0,2}/)*[\w.+-][\w.+@-]*(/[\w.+@-]+)*(/|\.[A-Za-z]\w{0,5}|/[\w.+@-]+)$").is_match(w) && !w.starts_with('/')).collect()
}

/// Does the line itself say why the name isn't there: it speaks of the past, of another project, or of what somebody makes?
fn says_why(line: &str) -> bool {
    static SAYS: OnceLock<Regex> = OnceLock::new();
    once(&SAYS, r"(?i)\b(remov|delet|gone\b|no longer|retire|old\b|older\b|legacy|former|previous|used to|was\b|were\b|re-?creat|re-?add|re-?introduc|restor|bring back|repos?\b|repositor|branch|commit|histor|archiv|generat|creat|output|untracked|ignore|renam|moved?\b|replac|deprecat|migrat|private|example|e\.g\.|such as|optional|if .{0,20}exists?\b)").is_match(line)
}

/// The place from the top of the project, without `.` and `..`. None if it leads out of it.
fn place(from: &str, name: &str) -> Option<String> {
    let mut out: Vec<&str> = Vec::new();
    for part in from.split('/').chain(name.split('/')) {
        match part {
            "" | "." => {}
            ".." => drop(out.pop()?),
            part => out.push(part),
        }
    }
    Some(out.join("/")).filter(|p| !p.is_empty())
}

/// The lines for agents in these files that name what git says is gone.
pub fn gone(root: &Path, files: &[Walked]) -> Vec<Gone> {
    // A short name such as `api/main.go` can mean `services/api/main.go`.
    let mut there: BTreeSet<&str> = BTreeSet::new();
    for path in files.iter().map(|f| f.path.as_str()) {
        for upto in path.match_indices('/').map(|(at, _)| at).chain([path.len()]) {
            let one = &path[..upto];
            there.extend(one.match_indices('/').map(|(at, _)| &one[at + 1..]).chain([one]));
        }
    }
    let texts: BTreeSet<String> = portable::found(files).into_iter().flat_map(|f| f.files).filter(|p| [".md", ".mdc", "rules"].iter().any(|end| p.ends_with(end))).collect();
    // Each line with the places that a name in it can mean.
    let mut open: Vec<(Gone, Vec<String>)> = Vec::new();
    let mut same: BTreeMap<(usize, String), usize> = BTreeMap::new();
    for path in texts {
        let file = root.join(&path);
        let Some(text) = file.metadata().ok().filter(|m| m.len() < LONG).and_then(|_| fs::read_to_string(&file).ok()) else { continue };
        let beside = path.rsplit_once('/').map_or("", |(folder, _)| folder);
        for (n, line) in text.lines().enumerate().filter(|(_, line)| !says_why(line)) {
            for name in names(line) {
                let places: Vec<String> = [beside, ""].into_iter().filter_map(|from| place(from, name)).collect();
                if places.is_empty() || places.iter().any(|p| there.contains(p.as_str()) || root.join(p).symlink_metadata().is_ok()) {
                    continue;
                }
                let at = *same.entry((n, format!("{name}\n{line}"))).or_insert(open.len());
                match open.get_mut(at) {
                    Some((one, all)) => {
                        one.files.push(path.clone());
                        all.extend(places);
                    }
                    None => open.push((Gone { files: vec![path.clone()], line: n + 1, name: name.into(), day: String::new(), commit: String::new(), now: None }, places)),
                }
            }
        }
    }
    let asked: BTreeSet<&str> = open.iter().flat_map(|(_, places)| places).map(String::as_str).take(NAMES).collect();
    let deleted = deleted(root, &asked);
    let mut renamed: BTreeMap<String, Vec<(String, String)>> = BTreeMap::new();
    let mut out: Vec<Gone> = Vec::new();
    for (one, places) in &open {
        let Some((place, (commit, day))) = places.iter().find_map(|p| Some((p, deleted.get(p.as_str())?))) else { continue };
        let moves = renamed.entry(commit.clone()).or_insert_with(|| renames(root, commit));
        let now = moves.iter().find_map(|(old, new)| new.strip_suffix(old.strip_prefix(place.as_str()).filter(|rest| rest.is_empty() || rest.starts_with('/'))?)).filter(|new| root.join(new).exists());
        out.push(Gone { day: day.clone(), commit: commit.clone(), now: now.map(String::from), ..one.clone() });
    }
    out
}

/// Which of these git deleted, with the commit and its day, the newest first. A folder is gone with its last file.
/// What git is told to ignore isn't here because nobody has built it yet.
fn deleted<'a>(root: &Path, names: &BTreeSet<&'a str>) -> BTreeMap<&'a str, (String, String)> {
    let mut out = BTreeMap::new();
    if names.is_empty() {
        return out;
    }
    let ask = [&["--literal-pathspecs", "log", "--no-show-signature", "--no-renames", "--diff-filter=D", "--name-only", "--relative", "--format=%x01%h %cs", "--"], &names.iter().copied().collect::<Vec<_>>()[..]].concat();
    let mut commit = None;
    for line in heard(&mut asks_git(root, &ask), String::new(), MOST).unwrap_or_default().lines() {
        if let Some((sum, day)) = line.strip_prefix('\u{1}').and_then(|l| l.split_once(' ')) {
            commit = Some((sum.to_string(), day.to_string()));
        } else if let Some(commit) = &commit {
            for upto in line.match_indices('/').map(|(at, _)| at).chain([line.len()]) {
                if let Some(name) = names.get(&line[..upto]) {
                    out.entry(*name).or_insert_with(|| commit.clone());
                }
            }
        }
    }
    let all: String = out.keys().map(|name| format!("{name}\n{name}/\n")).collect();
    for name in heard(&mut asks_git(root, &["check-ignore", "--stdin"]), all, MOST).unwrap_or_default().lines() {
        out.remove(name.trim_end_matches('/'));
    }
    out
}

/// What this commit renamed, from and to.
fn renames(root: &Path, commit: &str) -> Vec<(String, String)> {
    let said = heard(&mut asks_git(root, &["show", "--no-show-signature", "--format=", "--name-status", "--find-renames", "--diff-filter=R", "--relative", commit]), String::new(), MOST);
    said.unwrap_or_default().lines().filter_map(|line| line.split_once('\t')?.1.split_once('\t')).map(|(old, new)| (old.into(), new.into())).collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_line_names_places_and_other_things() {
        let line = "See `docs/setup.md:12-20`, [this](./a/b.ts#L5), `lib/`, `run.sh` and `../up.md`, not `foo()`, `@org/pkg`, `/etc/a.conf`, `npm run x`, `src/<name>.ts`, `src/*.ts`, `a`, https://a.org/b.md or [that](https://a.org/b.md).";
        assert_eq!(names(line), ["docs/setup.md", "./a/b.ts", "lib/", "run.sh", "../up.md"]);
        assert_eq!([place("web", "../a/./b.md"), place("", "../a.md"), place("web", "x/"), place("", "./")], [Some("a/b.md".into()), None, Some("web/x".into()), None]);
    }

    #[test]
    fn a_line_can_say_itself_why_a_name_is_gone() {
        for line in ["`lib/old.ts` was removed", "Never recreate `docs/content`.", "In the website repository: `site/a.md`", "`dist/` is generated"] {
            assert!(says_why(line), "{line}");
        }
        for line in ["Before you change prices, read `docs/prices.md`.", "- `src/limit.js`: how many can come", "Never edit `src/schema.sql` by hand."] {
            assert!(!says_why(line), "{line}");
        }
    }
}
