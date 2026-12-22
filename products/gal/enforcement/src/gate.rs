//! The decisions: before a shell command, and at the end of a turn (E006, SPEC sections 5 to 7 and 9).

use std::fs::OpenOptions;
use std::io::Write;
use std::path::Path;
use std::time::{Duration, SystemTime, UNIX_EPOCH};

use regex::Regex;
use serde_json::{json, Value};

use crate::claude;
use crate::points::{place, Point};
use crate::rules::{Check, Document, Object, OnError, Outcome, Rule};
use crate::run::run;
use crate::state::breaches;

/// What the gate answers for one event.
#[derive(Debug, Clone, Default, PartialEq, Eq)]
pub struct Decision {
    /// The ids of the rules that refused. Empty when the event may go on.
    pub refused_by: Vec<String>,
    /// One line for each reason, for the agent to act on.
    pub reasons: Vec<String>,
}

impl Decision {
    pub fn refuses(&self) -> bool {
        !self.refused_by.is_empty()
    }
}

/// How a hook process must end: what it prints and its exit code. Claude Code reads exit code 2 as a refusal.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Answer {
    pub stdout: String,
    pub stderr: String,
    pub code: i32,
}

/// Answers one Claude Code hook event. Whatever goes wrong, the answer is a refusal.
///
/// `workspace` is fixed when the settings are written. The event also names a folder, but the agent chooses that one: after
/// `cd src` a rule about `src/*` would find nothing. So the event's folder is never used.
pub fn answer(rules: &Path, workspace: &Path, event: &[u8]) -> Answer {
    match decide(rules, workspace, event) {
        Ok(None) => Answer { stdout: String::new(), stderr: String::new(), code: 0 },
        Ok(Some(out)) => Answer { stdout: format!("{out}\n"), stderr: String::new(), code: 0 },
        Err(why) => {
            Answer { stdout: String::new(), stderr: format!("GAL can't check the rules, so it refuses: {why}\n"), code: 2 }
        }
    }
}

fn decide(rules: &Path, workspace: &Path, event: &[u8]) -> Result<Option<Value>, String> {
    let doc = Document::load(rules)?;
    let problems = [doc.problems(), claude::unsupported(&doc)].concat();
    if !problems.is_empty() {
        return Err(problems.join("; "));
    }
    let event: Value = serde_json::from_slice(event).map_err(|_| "the event isn't JSON".to_string())?;
    let root = workspace.canonicalize().map_err(|e| format!("cannot read the workspace: {}", e.kind()))?;
    match event["hook_event_name"].as_str() {
        Some("PreToolUse") => {
            let tool = event["tool_name"].as_str().ok_or("the event has no tool name")?;
            if tool != "Bash" {
                return Ok(None);
            }
            let command = event["tool_input"]["command"].as_str().ok_or("the event has no command")?;
            let decision = before_command(&doc, command)?;
            receipt(&root, &doc, "call", &decision)?;
            Ok(decision.refuses().then(|| {
                json!({"hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": format!("Refused by a rule:\n- {}", decision.reasons.join("\n- ")),
                }})
            }))
        }
        Some("Stop") => {
            let decision = at_release(&doc, &root, event["last_assistant_message"].as_str());
            receipt(&root, &doc, "release", &decision)?;
            Ok(decision.refuses().then(|| {
                json!({
                    "decision": "block",
                    "reason": format!("The work can't be handed over yet. Fix these, then finish:\n- {}", decision.reasons.join("\n- ")),
                })
            }))
        }
        _ => Err("the event isn't one this gate decides".into()),
    }
}

fn at(doc: &Document, point: Point) -> impl Iterator<Item = &Rule> {
    let points = claude::points();
    doc.rules.iter().filter(move |r| place(r, &points) == Some(point))
}

/// Rules about commands. The gate sees the command the agent sends, not the programs a script starts.
pub fn before_command(doc: &Document, command: &str) -> Result<Decision, String> {
    let mut decision = Decision::default();
    for rule in at(doc, Point::Call) {
        if let Some(Check::DenyCommand { pattern }) = &rule.check {
            let regex = Regex::new(pattern).map_err(|_| format!("{}: the pattern isn't valid", rule.id))?;
            if regex.is_match(command) {
                decision.refused_by.push(rule.id.clone());
                decision.reasons.push(format!("{} ({})", rule.id, rule.text));
            }
        }
    }
    Ok(decision)
}

/// Rules about what is handed over. It reads the state, so it doesn't matter what wrote it (E004, `release_gate_enforces`).
/// It keeps no count, so it refuses every time until the state keeps the rules.
pub fn at_release(doc: &Document, root: &Path, reply: Option<&str>) -> Decision {
    let mut decision = Decision::default();
    for rule in at(doc, Point::End) {
        let found = match (&rule.check, rule.outcome()) {
            (Some(check), Outcome::Exact) => breaches(rule, check, root, reply).unwrap_or_else(|why| vec![why]),
            _ => judge(rule, root),
        };
        if !found.is_empty() {
            decision.refused_by.push(rule.id.clone());
            decision.reasons.extend(found.into_iter().map(|b| format!("{} ({}): {b}", rule.id, rule.text)));
        }
    }
    decision
}

/// A judge can only add a refusal (E002, `advisor_may_only_tighten`).
fn judge(rule: &Rule, root: &Path) -> Vec<String> {
    let Some(judge) = &rule.judge else {
        return vec!["nothing decides this rule".into()];
    };
    let input = json!({"rule": rule.text, "id": rule.id, "root": root}).to_string();
    match run(&judge.argv, root, &input, Duration::from_secs(judge.timeout)) {
        Ok(done) if done.ok => vec![],
        Ok(done) => vec![format!("the judge refused: {}", done.said)],
        Err(_) if judge.on_error == OnError::Abstain => vec![],
        Err(why) => vec![format!("the judge {why}")],
    }
}

/// One line for each decision, so the guarantee can be checked afterwards. No receipt, no permission.
fn receipt(root: &Path, doc: &Document, event: &str, decision: &Decision) -> Result<(), String> {
    let dir = root.join(".enforce");
    let line = json!({
        "at": SystemTime::now().duration_since(UNIX_EPOCH).map_or(0, |d| d.as_secs()),
        "document": doc.sha256,
        "event": event,
        "decision": if decision.refuses() { "refuse" } else { "allow" },
        "rules": decision.refused_by,
    });
    std::fs::create_dir_all(&dir)
        .and_then(|()| OpenOptions::new().create(true).append(true).open(dir.join("receipts.jsonl")))
        .and_then(|mut f| f.write_all(format!("{line}\n").as_bytes()))
        .map_err(|e| format!("cannot write the receipt: {}", e.kind()))
}

/// Is this rule one that the hooks implement? Used by [`claude::unsupported`].
pub(crate) fn implemented(rule: &Rule) -> bool {
    match (place(rule, &claude::points()), &rule.check) {
        (Some(Point::Call), Some(Check::DenyCommand { .. })) => true,
        (Some(Point::End), Some(Check::Absent { .. } | Check::Present { .. })) => true,
        (Some(Point::End), Some(Check::Command { .. })) => rule.object == Object::Files,
        (Some(Point::End), None) => rule.object == Object::Files && rule.judge.is_some(),
        _ => false,
    }
}
