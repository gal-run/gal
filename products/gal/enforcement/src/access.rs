//! Rules about access: nobody reads, or nobody changes, one file or folder (question 007).
//!
//! A rule on the file tool alone doesn't hold: in question 007's test, Claude Code's own `Read` rule let a Python one-liner and a
//! script read the file in 10 of 10 runs. The study proved that two boundaries are enough: one for the tool call, and one for the
//! processes a shell command starts. Both agents here have the two, so nothing is built: one rule is written into each agent's own settings.

use std::collections::BTreeMap;
use std::fs::{self, Metadata};
use std::path::{Path, PathBuf};
use std::time::Duration;

use crate::rules::{Check, Document, Effect, Outcome};
use crate::run::run;

/// The rules about access: the id, what is denied, and the path from the project folder.
pub(crate) fn rules(doc: &Document) -> impl Iterator<Item = (&str, Effect, &str)> {
    doc.rules.iter().filter_map(|r| match &r.check {
        Some(Check::DenyAccess { effect, path }) => Some((r.id.as_str(), *effect, path.as_str())),
        _ => None,
    })
}

/// Can these rules start to hold here? What is asked before every action, and that git doesn't have the file. `root` has no links in it.
pub(crate) fn ready(doc: &Document, root: &Path) -> Result<(), String> {
    holdable(doc, root)?;
    not_in_git(doc, root)
}

/// Git keeps a copy of what was committed, so `git show` prints a file past every rule on its path. Each repository around the file is
/// asked by its path and by its content, because it may have been committed under another name.
///
/// An agent can write a repository's settings, and git starts programs that they name, outside the sandbox. The two that these
/// questions reach are switched off here. Still, only a setup asks, and not every action.
pub(crate) fn not_in_git(doc: &Document, root: &Path) -> Result<(), String> {
    // A repository's folder has a HEAD. In a worktree or a submodule it is a file that says where the folder is.
    let is_repository = |folder: &&Path| folder.join(".git").is_file() || folder.join(".git/HEAD").exists();
    for (id, _, path) in rules(doc).filter(|(_, effect, _)| *effect == Effect::Read) {
        let full = root.join(path);
        let mut files = Vec::new();
        with_content(&full, &mut files).map_err(|e| format!("{id}: {e}"))?;
        for repository in full.ancestors().skip(1).filter(is_repository) {
            let inside = |file: &Path| match file.strip_prefix(repository).ok().and_then(Path::to_str) {
                // In a list of names, git reads a quote at the start and a line end as signs.
                Some(name) if !name.starts_with('"') && !name.contains(char::is_control) => Ok(name.to_string()),
                _ => Err(format!("{id}: git can't be asked about {}, because of its name", file.display())),
            };
            let ask = |args: &[&str], input: &[u8]| {
                let git = ["git", "-c", "core.fsmonitor=false", "--literal-pathspecs"];
                let argv: Vec<String> = git.iter().chain(args).map(|s| s.to_string()).collect();
                run(&argv, repository, input, Duration::from_secs(60)).map_err(|e| format!("{id}: git {e}"))
            };
            let git = |args: &[&str], input: &[u8]| {
                let done = ask(args, input)?;
                if done.ok {
                    Ok(done.out)
                } else {
                    Err(format!("{id}: git can't say whether it has {path}: {}", done.said))
                }
            };
            // Such a repository fetches what it doesn't have, with a program that its settings can name.
            let partial = r"^(extensions\.partialclone|remote\..*\.(promisor|partialclonefilter))$";
            if ask(&["config", "--get-regexp", partial], b"")?.ok {
                return Err(format!("{id}: git can't say whether it has {path}, because only a part of its history is here"));
            }
            let name = inside(&full)?;
            let names = files.iter().map(|f| inside(f)).collect::<Result<Vec<_>, _>>()?.join("\n");
            // What is staged, what any commit ever had there, and the text of each file as it is now.
            let staged = git(&["ls-files", "--cached", "--", &name], b"")?;
            let committed = git(&["rev-list", "--all", "--reflog", "--full-history", "-1", "--", &name], b"")?;
            let mut texts = git(&["hash-object", "--no-filters", "--stdin-paths"], names.as_bytes())?;
            for file in &files {
                let text = fs::read(file).map_err(|e| format!("{id}: cannot read {}: {}", file.display(), e.kind()))?;
                // Git can store a Windows line end as a plain one.
                let plain: Vec<u8> = (0..text.len()).filter(|&i| !text[i..].starts_with(b"\r\n")).map(|i| text[i]).collect();
                if plain.len() < text.len() {
                    texts += &git(&["hash-object", "--stdin"], &plain)?;
                }
            }
            let known = git(&["cat-file", "--batch-check"], texts.as_bytes())?;
            if !staged.is_empty() || !committed.is_empty() || known.lines().any(|line| !line.ends_with(" missing")) {
                return Err(format!(
                    "{id}: git has a copy of {path}, and git show would print it: take it out of the repository's history first"
                ));
            }
        }
    }
    Ok(())
}

/// The files here that have something in them. An empty one tells nothing, and most repositories have one.
fn with_content(path: &Path, out: &mut Vec<PathBuf>) -> Result<(), String> {
    let cannot = |e: std::io::Error| format!("cannot read {}: {}", path.display(), e.kind());
    let meta = path.symlink_metadata().map_err(cannot)?;
    let repository = path.file_name().is_some_and(|name| name == ".git");
    // A worktree or a submodule has a file here, and a shared clone has a list of other folders.
    let shares = path.join("HEAD").exists() && ["commondir", "objects/info/alternates"].iter().any(|f| path.join(f).exists());
    if repository && meta.is_file() || shares {
        return Err(format!("the history of {} is kept in another folder, which no rule covers", path.display()));
    }
    if meta.is_dir() && !repository {
        for entry in path.read_dir().map_err(cannot)? {
            with_content(&entry.map_err(cannot)?.path(), out)?;
        }
    } else if meta.is_file() && meta.len() > 0 {
        out.push(path.to_owned());
    }
    Ok(())
}

/// Refuses a path that a sandbox can't hold, because the file isn't there or could be reached another way.
pub(crate) fn holdable(doc: &Document, root: &Path) -> Result<(), String> {
    let mut seen: Vec<(Effect, PathBuf)> = Vec::new();
    for (id, effect, path) in rules(doc) {
        let full = root.join(path);
        let refuse = |why: String| Err(format!("{id}: {why}"));
        match full.canonicalize() {
            Err(_) => {
                return refuse(format!("{path} doesn't exist yet, and a sandbox can only cover what exists: create it first"))
            }
            Ok(real) if real != full => return refuse(format!("{path} is reached through a link: write the path it leads to")),
            Ok(_) => {}
        }
        // Two rules, one inside the other, end in the weaker one in an agent where the longer path wins.
        if seen.iter().any(|(other, p)| *other != effect && (p.starts_with(&full) || full.starts_with(p))) {
            return refuse(format!("{path} and another rule's path are one inside the other: give each its own folder"));
        }
        if let Some(name) = other_name(&full)? {
            let name = name.strip_prefix(root).unwrap_or(&name).display().to_string();
            return refuse(format!(
                "{name} is a link, so the same file has a second name that no rule covers: make it a file of its own"
            ));
        }
        seen.push((effect, full));
    }
    Ok(())
}

/// A file here that has a second name: a symbolic link, or a hard link. A rule on a path doesn't cover the other name.
fn other_name(path: &Path) -> Result<Option<PathBuf>, String> {
    let cannot = |e: std::io::Error| format!("cannot read {}: {}", path.display(), e.kind());
    let meta = path.symlink_metadata().map_err(cannot)?;
    if meta.is_symlink() || (meta.is_file() && names(&meta) > 1) {
        return Ok(Some(path.to_owned()));
    }
    if meta.is_dir() {
        for entry in path.read_dir().map_err(cannot)? {
            if let Some(found) = other_name(&entry.map_err(cannot)?.path())? {
                return Ok(Some(found));
            }
        }
    }
    Ok(None)
}

#[cfg(unix)]
fn names(meta: &Metadata) -> u64 {
    std::os::unix::fs::MetadataExt::nlink(meta)
}

/// Not known here, so it counts as more than one: what can't be decided is refused.
#[cfg(not(unix))]
fn names(_: &Metadata) -> u64 {
    2
}

/// The rules as a permission profile for Codex's own sandbox, as TOML for `~/.codex/config.toml`.
///
/// Only rules about access: Codex would not hold the others, so a document that has them is refused.
pub fn codex(doc: &Document, workspace: &Path) -> Result<String, String> {
    let mut problems = doc.problems();
    let others =
        doc.rules.iter().filter(|r| r.outcome() != Outcome::Guidance && !matches!(r.check, Some(Check::DenyAccess { .. })));
    problems.extend(others.map(|r| format!("{}: this profile holds rules about access only", r.id)));
    if !problems.is_empty() {
        return Err(problems.join("\n"));
    }
    let root = workspace.canonicalize().map_err(|e| format!("cannot read the workspace: {}", e.kind()))?;
    ready(doc, &root)?;
    let word = |effect| if effect == Effect::Read { "deny" } else { "read" };
    let mut paths = BTreeMap::from([(".", "write")]);
    paths.extend(rules(doc).map(|(_, effect, path)| (path, word(effect))));
    // A JSON string is a TOML string too. Rust's own escapes aren't, for a letter with its accent apart.
    let paths: Vec<String> = paths.iter().map(|(path, word)| format!("{} = {word:?}", serde_json::json!(path))).collect();
    Ok(format!(
        "default_permissions = \"gal\"\n\n[permissions.gal]\nextends = \":workspace\"\n\n[permissions.gal.filesystem]\n\":workspace_roots\" = {{ {} }}\n",
        paths.join(", ")
    ))
}
