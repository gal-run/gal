//! The settings that make Claude Code call the gate (E006, SPEC sections 5.3 and 8).

use std::io::ErrorKind;
use std::path::{Path, PathBuf};
use std::time::Duration;

use serde_json::{json, Map, Value};

use crate::gate::implemented;
use crate::points::{agents, Point, Points};
use crate::rules::{Check, Document, Outcome, Settles};

/// Claude Code ends a turn after a `Stop` hook has refused 8 times in a row. `0` lifts that limit. With the limit on, the
/// study saw 1 of 20 breaches handed over. With it lifted, 0 of 20.
const LIMIT: &str = "CLAUDE_CODE_STOP_HOOK_BLOCK_CAP";

/// Claude Code's points once its limit is lifted, as [`settings`] does.
pub fn points() -> Points {
    let mut points = agents()["claude-code"].points.clone();
    points.extend([Point::End, Point::Host]);
    points
}

/// The rules that need something other than these two hooks. A rule listed here is not enforced.
pub fn unsupported(doc: &Document) -> Vec<String> {
    doc.rules
        .iter()
        .filter(|r| r.outcome() != Outcome::Guidance)
        .filter(|r| !implemented(r) || (r.settles == Settles::Order))
        .map(|r| match crate::points::place(r, &points()) {
            Some(p) => format!("{}: needs a check at \"{}\", which these hooks don't have", r.id, p.name()),
            None => format!("{}: no place in Claude Code can enforce it", r.id),
        })
        .collect()
}

/// Writes the project's `.claude/settings.json`, so that Claude Code calls `gate` (a program and its arguments, quoted for a
/// shell). Keeps what the file already holds. Refuses when the personal settings next to it would undo the gate.
pub fn install(doc: &Document, workspace: &Path, gate: &str) -> Result<PathBuf, String> {
    let workspace = workspace.canonicalize().map_err(|e| format!("cannot read the workspace: {}", e.kind()))?;
    let folder = workspace.join(".claude");
    let personal = read(&folder.join("settings.local.json"))?;
    if switched_off(&personal) || personal["env"].get(LIMIT).is_some_and(|v| v != "0") {
        return Err(format!("settings.local.json would undo the gate: take disableAllHooks and {LIMIT} out of it"));
    }
    let path = folder.join("settings.json");
    let out = settings(doc, &read(&path)?, gate, &workspace)?;
    std::fs::create_dir_all(&folder)
        .and_then(|()| std::fs::write(&path, format!("{out:#}\n")))
        .map_err(|e| format!("cannot write {}: {}", path.display(), e.kind()))?;
    Ok(path)
}

fn read(path: &Path) -> Result<Value, String> {
    match std::fs::read(path) {
        Ok(bytes) => serde_json::from_slice(&bytes).map_err(|_| format!("{} isn't JSON", path.display())),
        Err(e) if e.kind() == ErrorKind::NotFound => Ok(json!({})),
        Err(e) => Err(format!("cannot read {}: {}", path.display(), e.kind())),
    }
}

fn switched_off(settings: &Value) -> bool {
    settings.get("disableAllHooks").is_some_and(|v| v != &json!(false))
}

/// `existing` with the two hooks, the lifted limit, and the file tools kept away from the settings, the receipts and the
/// rules. A shell command can still reach those files: only a process boundary or managed settings close that way.
///
/// `workspace` is an absolute path. The paths in the settings are absolute too, so they mean the same files wherever the agent is.
pub fn settings(doc: &Document, existing: &Value, gate: &str, workspace: &Path) -> Result<Value, String> {
    let problems = [doc.problems(), unsupported(doc)].concat();
    if !problems.is_empty() {
        return Err(problems.join("\n"));
    }
    if switched_off(existing) {
        return Err("the settings switch all hooks off (disableAllHooks)".into());
    }
    let mut out = existing.as_object().ok_or("the settings aren't a JSON object")?.clone();
    // A person's own settings may switch hooks off for every project. The project's settings win over those.
    out.insert("disableAllHooks".into(), json!(false));
    // Claude Code goes on when a hook ends with any code but 2. So a missing or crashed gate must end with 2.
    let entry = json!({"type": "command", "command": format!("{gate} || exit 2"), "timeout": seconds(doc)});
    let hooks = object(&mut out, "hooks")?;
    // Every tool: more than one can run a command.
    add(hooks, "PreToolUse", json!({"matcher": "*", "hooks": [entry]}))?;
    add(hooks, "Stop", json!({"hooks": [entry]}))?;
    object(&mut out, "env")?.insert(LIMIT.into(), "0".into());
    let permissions = object(&mut out, "permissions")?;
    for path in [workspace.join(".claude/**"), workspace.join(".enforce/**"), doc.path.clone()] {
        let text = path.to_str().ok_or("a path isn't UTF-8")?;
        if !path.is_absolute() || text.trim_end_matches("/**").contains(['*', '?', '[', ']', '(', ')', '\\']) {
            return Err(format!("{text:?} can't be protected by Claude Code's settings: use a full path without * ? [ ] ( ) \\"));
        }
        for tool in ["Edit", "Write"] {
            add(permissions, "deny", format!("{tool}(/{text})").into())?;
        }
    }
    Ok(Value::Object(out))
}

/// The time limit in the settings. Claude Code lets the turn end when a hook runs out of time, so the gate stops itself
/// [`SPARE`] seconds earlier and refuses.
fn seconds(doc: &Document) -> u64 {
    let one = |r: &crate::rules::Rule| match (&r.check, &r.judge) {
        (Some(Check::Command { timeout, .. }), _) => *timeout,
        (_, Some(judge)) => judge.timeout,
        _ => 0,
    };
    60 + doc.rules.iter().map(one).sum::<u64>()
}

const SPARE: u64 = 20;

pub(crate) fn own_limit(doc: &Document) -> Duration {
    Duration::from_secs(seconds(doc) - SPARE)
}

fn object<'a>(map: &'a mut Map<String, Value>, key: &str) -> Result<&'a mut Map<String, Value>, String> {
    let value = map.entry(key).or_insert_with(|| json!({}));
    value.as_object_mut().ok_or(format!("\"{key}\" in the settings isn't an object"))
}

fn add(map: &mut Map<String, Value>, key: &str, item: Value) -> Result<(), String> {
    let list = map.entry(key).or_insert_with(|| json!([]));
    let list = list.as_array_mut().ok_or(format!("\"{key}\" in the settings isn't a list"))?;
    if !list.contains(&item) {
        list.push(item);
    }
    Ok(())
}
