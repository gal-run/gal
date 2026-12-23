//! The settings that make Claude Code call the gate (E006, SPEC sections 5.3 and 8), and those that make its own sandbox hold a rule
//! about access (007, SPEC section 9).

use std::io::ErrorKind;
use std::path::{Path, PathBuf};

use serde_json::{json, Map, Value};

use crate::access;
use crate::gate::implemented;
use crate::points::{agents, Point, Points};
use crate::rules::{Check, Document, Effect, Outcome, Settles};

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
/// shell). The time limit in seconds is added as the last argument, for [`crate::gate::answer`]. Keeps what the file already
/// holds. Refuses when the personal settings next to it would undo the gate.
pub fn install(doc: &Document, workspace: &Path, gate: &str) -> Result<PathBuf, String> {
    let workspace = workspace.canonicalize().map_err(|e| format!("cannot read the workspace: {}", e.kind()))?;
    let folder = workspace.join(".claude");
    let personal = read(&folder.join("settings.local.json"))?;
    if switched_off(&personal) || personal["env"].get(LIMIT).is_some_and(|v| v != "0") {
        return Err(format!("settings.local.json would undo the gate: take disableAllHooks and {LIMIT} out of it"));
    }
    if access::rules(doc).next().is_some() {
        keeps_sandbox(&personal)?;
    }
    let path = folder.join("settings.json");
    let out = settings(doc, &read(&path)?, gate, &workspace)?;
    access::ready(doc, &workspace)?;
    // A sandbox covers only what exists, so the folder with the receipts is made now.
    std::fs::create_dir_all(&folder)
        .and_then(|()| std::fs::create_dir_all(workspace.join(".enforce")))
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
/// rules. A shell command can still reach those files, unless there is a rule about access: that turns on Claude Code's own
/// sandbox, which applies the same `Read` and `Edit` rules to every shell command and to every program it starts.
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
    let seconds = seconds(doc);
    let entry = json!({"type": "command", "command": format!("{gate} {seconds} || exit 2"), "timeout": seconds});
    let hooks = object(&mut out, "hooks")?;
    // Every tool: more than one can run a command.
    add(hooks, "PreToolUse", json!({"matcher": "*", "hooks": [entry]}))?;
    add(hooks, "Stop", json!({"hooks": [entry]}))?;
    object(&mut out, "env")?.insert(LIMIT.into(), "0".into());
    let permissions = object(&mut out, "permissions")?;
    for path in [workspace.join(".claude/**"), workspace.join(".enforce/**"), doc.path.clone()] {
        deny(permissions, EVERY_EDIT, &path)?;
    }
    hold_access(doc, &mut out, workspace)?;
    Ok(Value::Object(out))
}

/// Claude Code applies a rule on `Edit` to every tool that changes a file. It warns at each start about a path in a rule on `Write`.
const EVERY_EDIT: &str = "Edit";

/// The sandbox settings that can't open a file: the four written here, those that only close more, and those about hosts.
/// Any other setting is refused, so one that Claude Code adds later can't open a way unnoticed.
const HARMLESS: [&str; 10] = [
    "enabled",
    "failIfUnavailable",
    "allowUnsandboxedCommands",
    "autoAllowBashIfSandboxed",
    "filesystem.denyRead",
    "filesystem.denyWrite",
    "network.allowedDomains",
    "network.deniedDomains",
    "network.strictAllowlist",
    "network.allowManagedDomainsOnly",
];

/// What a rule about access needs in the settings: Claude Code's own rules for its file tools, and its own sandbox, which applies
/// those rules to every shell command. The sandbox is always on: Claude Code doesn't start without one, and no command may ask to run
/// outside it. Refuses settings that open a way around it.
fn hold_access(doc: &Document, settings: &mut Map<String, Value>, workspace: &Path) -> Result<(), String> {
    if access::rules(doc).next().is_none() {
        return Ok(());
    }
    let permissions = object(settings, "permissions")?;
    for (_, effect, path) in access::rules(doc) {
        let tool = if effect == Effect::Read { "Read" } else { EVERY_EDIT };
        // The path itself, and what is in it when it is a folder.
        deny(permissions, tool, &workspace.join(path))?;
        deny(permissions, tool, &workspace.join(path).join("**"))?;
    }
    sandbox(settings)
}

/// Turns the sandbox on for every command, and refuses settings that open a way around it.
pub(crate) fn sandbox(settings: &mut Map<String, Value>) -> Result<(), String> {
    let sandbox = object(settings, "sandbox")?;
    for (key, value) in [("enabled", true), ("failIfUnavailable", true), ("allowUnsandboxedCommands", false)] {
        sandbox.insert(key.into(), json!(value));
    }
    // Before 2.1.324 the sandbox also approved every command. Whether a person is asked stays their choice.
    sandbox.entry("autoAllowBashIfSandboxed").or_insert(json!(false));
    for (key, value) in sandbox.iter() {
        // `filesystem` and `network` hold settings of their own.
        let inner = value.as_object().map(|o| o.iter().map(|(k, v)| (format!("{key}.{k}"), v)).collect());
        for (key, value) in inner.unwrap_or_else(|| vec![(key.clone(), value)]) {
            if !HARMLESS.contains(&key.as_str()) && value != &json!([]) && value != &json!(false) {
                return Err(format!("\"{key}\" in the sandbox settings could undo a rule about access: take it out"));
            }
        }
    }
    Ok(())
}

/// Do the settings, as they are now, hold the rules about access? The rules, the settings and the paths can all change after the setup.
pub(crate) fn holds_access(doc: &Document, workspace: &Path) -> Result<(), String> {
    if access::rules(doc).next().is_none() {
        return Ok(());
    }
    let folder = workspace.join(".claude");
    keeps_sandbox(&read(&folder.join("settings.local.json"))?)?;
    let now = read(&folder.join("settings.json"))?;
    let mut wanted = now.as_object().ok_or("the settings aren't a JSON object")?.clone();
    hold_access(doc, &mut wanted, workspace)?;
    if Value::Object(wanted) != now {
        return Err("the settings don't hold the rules about access: set the gate up again".into());
    }
    access::holdable(doc, workspace)
}

/// Personal settings win over the project's.
fn keeps_sandbox(personal: &Value) -> Result<(), String> {
    if personal.get("sandbox").is_some() {
        return Err(
            "settings.local.json has sandbox settings, which could undo a rule about access: take \"sandbox\" out of it".into()
        );
    }
    Ok(())
}

fn deny(permissions: &mut Map<String, Value>, tool: &str, path: &Path) -> Result<(), String> {
    let text = path.to_str().ok_or("a path isn't UTF-8")?;
    if !path.is_absolute() || text.trim_end_matches("/**").contains(['*', '?', '[', ']', '(', ')', '\\']) {
        return Err(format!("{text:?} can't be protected by Claude Code's settings: use a full path without * ? [ ] ( ) \\"));
    }
    add(permissions, "deny", format!("{tool}(/{text})").into())
}

/// The time limit in the settings: what the checks may take, and a minute more.
pub(crate) fn seconds(doc: &Document) -> u64 {
    let one = |r: &crate::rules::Rule| match (&r.check, &r.judge) {
        (Some(Check::Command { timeout, .. }), _) => *timeout,
        (_, Some(judge)) => judge.timeout,
        _ => 0,
    };
    60 + doc.rules.iter().map(one).sum::<u64>()
}

pub(crate) fn object<'a>(map: &'a mut Map<String, Value>, key: &str) -> Result<&'a mut Map<String, Value>, String> {
    let value = map.entry(key).or_insert_with(|| json!({}));
    value.as_object_mut().ok_or(format!("\"{key}\" in the settings isn't an object"))
}

pub(crate) fn add(map: &mut Map<String, Value>, key: &str, item: Value) -> Result<(), String> {
    let list = map.entry(key).or_insert_with(|| json!([]));
    let list = list.as_array_mut().ok_or(format!("\"{key}\" in the settings isn't a list"))?;
    if !list.contains(&item) {
        list.push(item);
    }
    Ok(())
}
