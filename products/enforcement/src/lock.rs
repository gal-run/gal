//! `gal lock`: closes a file or a folder of a project to its agents with one small settings file for each, and no program of ours.
//!
//! Question 007 showed that two boundaries hold such a rule: the agent's own rule for its file tools, and its own sandbox for every
//! command. Question 015 tests the two in this form: paths from the project's folder, so the file works for everybody who has the project.

use std::path::Path;

use serde_json::{json, Map, Value};

use crate::access;
use crate::claude::{add, object, sandbox};
use crate::rules::Document;

/// Where each agent's half of a lock is written.
pub const CLAUDE: &str = ".claude/settings.json";
pub const CODEX: &str = ".codex/config.toml";

/// Both tools' rules for one path: the path itself, and what is in it when it is a folder.
fn entries(path: &str) -> Vec<String> {
    ["Read", "Edit"].iter().flat_map(|tool| [format!("{tool}(/{path})"), format!("{tool}(/{path}/**)")]).collect()
}

/// The agent may not change the settings that hold the lock, its own or the other agent's: a lock that it can open isn't one.
const HELD: [&str; 3] = ["Edit(/.claude/settings.json)", "Edit(/.claude/settings.local.json)", "Edit(/.codex/config.toml)"];

/// The paths that Claude Code's settings close to every tool, as `gal lock` writes them.
pub fn locked_in_claude(settings: &Value) -> Vec<String> {
    let deny: Vec<&str> = settings["permissions"]["deny"].as_array().into_iter().flatten().filter_map(Value::as_str).collect();
    let path = |rule: &str| {
        let path = rule.strip_prefix("Read(")?.strip_suffix(')')?;
        let path = path.trim_end_matches("/**").trim_start_matches("./");
        // `//` starts a path of the computer, `~` one of the person's home: neither is in the project.
        let path = if path.starts_with("//") { return None } else { path.trim_start_matches('/') };
        (!path.is_empty() && !path.starts_with('~') && !path.contains('*')).then(|| path.to_string())
    };
    let mut out: Vec<String> = Vec::new();
    for path in deny.into_iter().filter_map(path) {
        if !out.contains(&path) {
            out.push(path);
        }
    }
    out
}

/// Is every command kept in the sandbox, so that a rule on a path also holds for what a command starts?
pub fn sandboxed(settings: &Value) -> bool {
    let sandbox = &settings["sandbox"];
    let mut strict = settings.as_object().cloned().unwrap_or_default();
    sandbox["enabled"] == true && self::sandbox(&mut strict).is_ok() && strict["sandbox"] == *sandbox
}

/// Claude Code's settings with `paths` closed. Keeps what is there.
pub fn claude(existing: &Value, paths: &[String]) -> Result<Value, String> {
    let mut out = existing.as_object().ok_or("the settings aren't a JSON object")?.clone();
    let permissions = object(&mut out, "permissions")?;
    for path in paths {
        for entry in entries(path) {
            add(permissions, "deny", entry.into())?;
        }
    }
    for entry in HELD {
        add(permissions, "deny", entry.into())?;
    }
    sandbox(&mut out)?;
    Ok(Value::Object(out))
}

/// The settings without the lock on `path`. The sandbox stays on: other locks may need it, and it closes nothing by itself.
pub fn open_claude(existing: &Value, path: &str) -> Result<Value, String> {
    let mut out = existing.as_object().ok_or("the settings aren't a JSON object")?.clone();
    let gone = entries(path);
    if let Some(deny) = out.get_mut("permissions").and_then(|p| p.get_mut("deny")).and_then(Value::as_array_mut) {
        deny.retain(|rule| !rule.as_str().is_some_and(|rule| gone.iter().any(|g| g == rule)));
    }
    Ok(Value::Object(out))
}

const FIRST: &str = "# written by gal lock\ndefault_permissions = \"gal\"\n";
const HEAD: &str = "\n# written by gal lock\n[permissions.gal]\nextends = \":workspace\"\n\n[permissions.gal.filesystem]\n\":workspace_roots\" = ";

/// The paths that Codex's project settings close. `Err` when Codex can't use the file.
pub fn locked_in_codex(text: &str) -> Result<Vec<String>, String> {
    let all: toml::Table = text.parse().map_err(|e: toml::de::Error| format!("it isn't TOML: {}", e.message().lines().next().unwrap_or_default()))?;
    let Some(name) = all.get("default_permissions").and_then(toml::Value::as_str) else {
        // Codex 0.179 then stops before it asks anything, unless the person's own settings choose a profile.
        let nothing_to_choose = !all.contains_key("permissions");
        return if nothing_to_choose { Ok(Vec::new()) } else { Err("it has permission profiles and default_permissions chooses none, so Codex doesn't start here".into()) };
    };
    let files = all.get("permissions").and_then(|p| p.get(name)).and_then(|p| p.get("filesystem"));
    let roots = files.and_then(|f| f.get(":workspace_roots")).and_then(toml::Value::as_table);
    Ok(roots.into_iter().flatten().filter(|(_, word)| word.as_str() == Some("deny")).map(|(path, _)| path.clone()).collect())
}

/// Codex's project settings with exactly `paths` closed, and `fixed` closed to changes. Codex keeps its own settings closed to changes by itself.
/// Every other line stays as it is.
pub fn codex(existing: &str, paths: &[String], fixed: &[&str]) -> Result<String, String> {
    let rest = without_ours(existing);
    let theirs: toml::Table = rest.parse().map_err(|e: toml::de::Error| format!("{CODEX} isn't TOML: {}", e.message()))?;
    if theirs.contains_key("default_permissions") || theirs.get("permissions").is_some_and(|p| p.get("gal").is_some()) {
        return Err(format!("{CODEX} already chooses permissions of its own: add the path there"));
    }
    if paths.is_empty() {
        return Ok(rest);
    }
    let mut words = vec!["\".\" = \"write\"".to_string()];
    // A JSON string is a TOML string too.
    words.extend(paths.iter().map(|path| format!("{} = \"deny\"", json!(path))));
    words.extend(fixed.iter().map(|path| format!("{} = \"read\"", json!(path))));
    Ok(format!("{FIRST}{rest}{HEAD}{{ {} }}\n", words.join(", ")))
}

fn without_ours(text: &str) -> String {
    let text = text.strip_prefix(FIRST).unwrap_or(text);
    match text.split_once(HEAD) {
        // Our last line ends the block; what somebody wrote after it stays.
        Some((before, after)) => format!("{before}{}", after.split_once('\n').map_or("", |(_, rest)| rest)),
        None => text.to_string(),
    }
}

/// Why a path can't be closed: it isn't there, or it has a second name that no rule covers.
pub fn refused(workspace: &Path, path: &str) -> Option<String> {
    let (doc, root) = asked(workspace, path)?;
    access::holdable(&doc, &root).err().map(plain)
}

/// Git keeps a copy of what was committed, and no rule on a path covers that copy. Says so, or that git can't tell.
pub fn copy_in_git(workspace: &Path, path: &str) -> Option<String> {
    let (doc, root) = asked(workspace, path)?;
    access::not_in_git(&doc, &root).err().map(plain)
}

fn asked(workspace: &Path, path: &str) -> Option<(Document, std::path::PathBuf)> {
    let root = workspace.canonicalize().ok()?;
    let rule = format!(
        "[[rule]]\nid = \"lock\"\ntext = \"closed\"\nsettles = \"action\"\nobject = \"access\"\ncheck = {{ kind = \"deny-access\", effect = \"read\", path = {} }}",
        json!(path)
    );
    Some((Document::parse(rule.as_bytes(), root.join("lock")).ok()?, root))
}

/// Without the name of the rule, which a person who typed a path has never seen.
fn plain(why: String) -> String {
    why.strip_prefix("lock: ").unwrap_or(&why).to_string()
}

/// A JSON object, or why not. An empty file is one that says nothing.
pub fn parse(text: &str) -> Result<Value, String> {
    if text.trim().is_empty() {
        return Ok(Value::Object(Map::new()));
    }
    let value: Value = serde_json::from_str(text).map_err(|e| format!("line {} isn't valid JSON", e.line()))?;
    value.is_object().then_some(value).ok_or("it isn't a JSON object".into())
}
