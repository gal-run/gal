//! The settings that make Claude Code call the gate (E006, SPEC sections 5.3 and 8).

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

/// `existing` with the two hooks, the lifted limit, and the file tools kept away from the settings, the receipts and the
/// rules. `hook` is the command Claude Code runs, already quoted for a shell. A shell command can still reach those
/// files: only a process boundary or managed settings close that way.
pub fn settings(doc: &Document, existing: &Value, hook: &str, rules_in_workspace: Option<&str>) -> Result<Value, String> {
    let problems = [doc.problems(), unsupported(doc)].concat();
    if !problems.is_empty() {
        return Err(problems.join("\n"));
    }
    let mut out = existing.as_object().ok_or("the settings aren't a JSON object")?.clone();
    let entry = json!({"type": "command", "command": hook, "timeout": seconds(doc)});
    let hooks = object(&mut out, "hooks")?;
    add(hooks, "PreToolUse", json!({"matcher": "Bash", "hooks": [entry]}))?;
    add(hooks, "Stop", json!({"hooks": [entry]}))?;
    object(&mut out, "env")?.insert(LIMIT.into(), "0".into());
    let permissions = object(&mut out, "permissions")?;
    for path in [Some(".claude/**"), Some(".enforce/**"), rules_in_workspace].into_iter().flatten() {
        for tool in ["Edit", "Write"] {
            add(permissions, "deny", format!("{tool}(./{path})").into())?;
        }
    }
    Ok(Value::Object(out))
}

/// Longer than every check and judge together. Claude Code lets the turn end when a hook runs out of time.
fn seconds(doc: &Document) -> u64 {
    let one = |r: &crate::rules::Rule| match (&r.check, &r.judge) {
        (Some(Check::Command { timeout, .. }), _) => *timeout,
        (_, Some(judge)) => judge.timeout,
        _ => 0,
    };
    60 + doc.rules.iter().map(one).sum::<u64>()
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
