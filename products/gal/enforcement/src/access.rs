//! Rules about access: nobody reads, or nobody changes, one file or folder (question 007).
//!
//! A rule on the file tool alone doesn't hold: in question 007's test, Claude Code's own `Read` rule let a Python one-liner and a
//! script read the file in 10 of 10 runs. The study proved that two boundaries are enough: one for the tool call, and one for the
//! processes a shell command starts. Both agents here have the two, so nothing is built: one rule is written into each agent's own settings.

use std::collections::BTreeMap;
use std::fs::Metadata;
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

/// Git keeps a copy of what was committed, so `git show` prints a file past every rule on its path.
fn not_in_git(doc: &Document, root: &Path) -> Result<(), String> {
    // A repository's folder has a HEAD. In a worktree or a submodule it is a file that says where the folder is.
    let in_repository = |folder: &Path| folder.join(".git").is_file() || folder.join(".git/HEAD").exists();
    if !root.ancestors().any(in_repository) {
        return Ok(());
    }
    for (id, _, path) in rules(doc).filter(|(_, effect, _)| *effect == Effect::Read) {
        // What is staged, and what any commit ever had.
        for ask in [&["ls-files", "--cached"][..], &["rev-list", "--all", "--reflog", "--full-history", "-1"]] {
            let argv: Vec<String> =
                ["git", "--literal-pathspecs"].iter().chain(ask).chain(&["--"]).map(|s| s.to_string()).collect();
            let argv = [argv, vec![path.to_string()]].concat();
            let done = run(&argv, root, "", Duration::from_secs(60)).map_err(|e| format!("{id}: git {e}"))?;
            if !done.ok {
                return Err(format!("{id}: git can't say whether it has {path}: {}", done.said));
            }
            if !done.said.is_empty() {
                return Err(format!(
                    "{id}: git has a copy of {path}, and git show would print it: take it out of the repository's history first"
                ));
            }
        }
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
