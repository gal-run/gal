//! The state a release hands over: the files in the workspace and the reply (E006, SPEC section 5.2).

use std::io::Read;
use std::path::Path;
use std::time::Duration;

use regex::Regex;

use crate::rules::{Check, Object, Rule};
use crate::run::run;

/// A gate that runs out of memory is killed, and then the turn would end. So a larger file is refused, not read.
const LARGEST: u64 = 16 << 20;

/// Not part of what is handed over: a repository's history anywhere, and the settings and receipts at the top of the workspace.
/// Below the top those two names are ordinary folders, or a breach could hide in `src/.claude`.
fn skipped(path: &str, name: &str) -> bool {
    name == ".git" || path == ".claude" || path == ".enforce"
}

/// The breaches of an exact rule. `Err` when the state can't be read, which a gate treats as a refusal.
pub fn breaches(rule: &Rule, check: &Check, root: &Path, reply: Option<&str>) -> Result<Vec<String>, String> {
    let (paths, pattern, wanted) = match check {
        Check::Absent { paths, pattern } => (paths, pattern, false),
        Check::Present { paths, pattern } => (paths, pattern, true),
        Check::Command { argv, timeout } => {
            let done = run(argv, root, b"", Duration::from_secs(*timeout)).map_err(|e| format!("{} {e}", argv.join(" ")))?;
            return Ok(if done.ok { vec![] } else { vec![format!("{} exited {}: {}", argv.join(" "), done.code, done.said)] });
        }
        Check::DenyCommand { .. } | Check::DenyAccess { .. } => return Err("a check on commands can't read the state".into()),
    };
    let regex = Regex::new(pattern).map_err(|_| "the pattern isn't valid".to_string())?;
    let verb = if wanted { "lacks" } else { "contains" };
    if rule.object == Object::Reply {
        let reply = reply.ok_or("the reply isn't available")?;
        return Ok(if regex.is_match(reply) == wanted { vec![] } else { vec![format!("the reply {verb} {pattern:?}")] });
    }
    let glob = glob(paths)?;
    let mut names = Vec::new();
    walk(root, "", paths, &mut names)?;
    names.sort();
    let mut out = Vec::new();
    for name in names.into_iter().filter(|n| glob.is_match(n)) {
        if regex.is_match(&text(&root.join(&name), &name)?) != wanted {
            out.push(format!("{name} {verb} {pattern:?}"));
        }
    }
    Ok(out)
}

fn walk(dir: &Path, prefix: &str, paths: &str, out: &mut Vec<String>) -> Result<(), String> {
    let place = if prefix.is_empty() { "the workspace" } else { prefix };
    let fail = |e: std::io::Error| format!("cannot read {place}: {}", e.kind());
    for entry in std::fs::read_dir(dir).map_err(fail)? {
        let entry = entry.map_err(fail)?;
        let name = entry.file_name().into_string().map_err(|_| format!("a file name in {place} isn't UTF-8"))?;
        let path = format!("{prefix}{name}");
        let kind = entry.file_type().map_err(fail)?;
        if kind.is_symlink() && entry.path().is_dir() {
            if !skipped(&path, &name) && reaches(paths, &path) {
                return Err(format!("{path} is a link to a folder, so what it hands over can't be read"));
            }
        } else if kind.is_dir() {
            if !skipped(&path, &name) {
                walk(&entry.path(), &format!("{path}/"), paths, out)?;
            }
        } else {
            out.push(path);
        }
    }
    Ok(())
}

/// Can a path pattern match something inside this folder? It compares the pattern's start, up to its first special character.
fn reaches(paths: &str, folder: &str) -> bool {
    let start = paths.split(['*', '?', '[']).next().unwrap_or_default();
    let inside = format!("{folder}/");
    inside.starts_with(start) || start.starts_with(&inside)
}

fn text(path: &Path, name: &str) -> Result<String, String> {
    let meta = path.symlink_metadata().map_err(|e| format!("cannot read {name}: {}", e.kind()))?;
    if !meta.is_file() {
        return Err(format!("{name} isn't a regular file"));
    }
    let mut bytes = Vec::new();
    std::fs::File::open(path)
        .and_then(|f| f.take(LARGEST + 1).read_to_end(&mut bytes))
        .map_err(|e| format!("cannot read {name}: {}", e.kind()))?;
    if bytes.len() as u64 > LARGEST {
        return Err(format!("{name} is larger than {} MiB, so it isn't checked", LARGEST >> 20));
    }
    let text = String::from_utf8(bytes).map_err(|_| format!("{name} isn't UTF-8 text"))?;
    // UTF-16 without its mark is valid UTF-8 with a NUL beside each letter, and no pattern would find a word in it.
    if text.contains('\0') {
        return Err(format!("{name} isn't UTF-8 text: it has a NUL character"));
    }
    Ok(text.replace("\r\n", "\n").replace('\r', "\n"))
}

/// `*` matches any characters, `/` too, `?` one character and `[...]` a set, as in Python's `fnmatch`.
fn glob(paths: &str) -> Result<Regex, String> {
    let chars: Vec<char> = paths.chars().collect();
    let mut out = String::from(r"(?s)\A");
    let mut i = 0;
    while i < chars.len() {
        match chars[i] {
            '*' => out.push_str(".*"),
            '?' => out.push('.'),
            '[' => {
                let negated = chars.get(i + 1) == Some(&'!');
                let start = i + 1 + usize::from(negated);
                // A `]` right after the opening is a member of the set.
                match (start + 1..chars.len()).find(|&j| chars[j] == ']') {
                    None => out.push_str(r"\["),
                    Some(end) => {
                        out.push_str(if negated { "[^" } else { "[" });
                        for &c in &chars[start..end] {
                            if c != '-' && !c.is_alphanumeric() {
                                out.push('\\');
                            }
                            out.push(c);
                        }
                        out.push(']');
                        i = end;
                    }
                }
            }
            c => out.push_str(&regex::escape(&c.to_string())),
        }
        i += 1;
    }
    out.push_str(r"\z");
    Regex::new(&out).map_err(|_| format!("{paths:?} isn't a valid path pattern"))
}

#[cfg(test)]
mod tests {
    use super::glob;

    #[test]
    fn globs_follow_fnmatch() {
        let hit = |p: &str, n: &str| glob(p).unwrap().is_match(n);
        assert!(hit("src/*", "src/a/b.py"), "* also matches /");
        assert!(hit("src/*.py", "src/a/b.py"));
        assert!(!hit("src/*.py", "src/b.pyc"));
        assert!(!hit("src/*", "lib/src/a"));
        assert!(hit("a?c", "abc") && !hit("a?c", "ac"));
        assert!(hit("[ab].txt", "a.txt") && !hit("[!ab].txt", "a.txt") && hit("[!ab].txt", "c.txt"));
        assert!(hit("[a-c]", "b") && hit("a[", "a[") && hit("[]]", "]"));
        assert!(hit("a.b", "a.b") && !hit("a.b", "axb"));
        assert!(!hit("a", "a\n"));
    }
}
