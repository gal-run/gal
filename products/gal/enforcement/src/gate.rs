//! The decisions: before a shell command, and at the end of a turn (E006, SPEC sections 5 to 7 and 9).

use std::fs::OpenOptions;
use std::io::Write;
use std::path::{Path, PathBuf};
use std::sync::mpsc;
use std::thread;
use std::time::{Duration, SystemTime, UNIX_EPOCH};

use regex::Regex;
use serde_json::{json, Value};

use crate::claude;
use crate::points::{place, Point};
use crate::rules::{listed, Check, Document, Object, OnError, Outcome, Rule};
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
///
/// `started` is the folder Claude Code was started in, from `CLAUDE_PROJECT_DIR`. It stays the same after `cd src`. The settings can
/// reach a second copy of the project, through git for example. There the gate would check the wrong copy, so it refuses.
///
/// `seconds` is the time limit in the settings, which [`claude::settings`] adds to the command as its last argument.
pub fn answer(rules: &Path, workspace: &Path, started: Option<&Path>, seconds: u64, event: &[u8]) -> Answer {
    match in_time(rules, workspace, started, seconds, event) {
        Ok(None) => Answer { stdout: String::new(), stderr: String::new(), code: 0 },
        Ok(Some(out)) => Answer { stdout: format!("{out}\n"), stderr: String::new(), code: 0 },
        Err(why) => {
            Answer { stdout: String::new(), stderr: format!("GAL can't check the rules, so it refuses: {why}\n"), code: 2 }
        }
    }
}

/// Claude Code lets the turn end when a hook runs out of time, so the gate stops itself [`SPARE`] seconds earlier.
const SPARE: u64 = 20;

fn in_time(rules: &Path, workspace: &Path, started: Option<&Path>, seconds: u64, event: &[u8]) -> Result<Option<Value>, String> {
    let (rules, workspace, event) = (rules.to_owned(), workspace.to_owned(), event.to_owned());
    let started = started.map(Path::to_owned);
    within(Duration::from_secs(seconds.saturating_sub(SPARE)), move || {
        let same = |s: PathBuf| matches!((s.canonicalize(), workspace.canonicalize()), (Ok(a), Ok(b)) if a == b);
        if !started.is_some_and(same) {
            return Err(format!("it was set up for {}, and Claude Code wasn't started there", workspace.display()));
        }
        let doc = Document::load(&rules)?;
        // The rules can change after the setup. The time limit in the settings doesn't change with them.
        if claude::seconds(&doc) > seconds {
            return Err("the rules now need more time than the settings give them: set the gate up again".into());
        }
        decide(&doc, &workspace, &event)
    })
}

/// Runs `work` on a thread of its own, so that a slow disk or a crash ends in a refusal and not in a hook that never answered.
fn within<T: Send + 'static>(limit: Duration, work: impl FnOnce() -> Result<T, String> + Send + 'static) -> Result<T, String> {
    let (send, receive) = mpsc::channel();
    thread::spawn(move || send.send(work()));
    receive.recv_timeout(limit).unwrap_or_else(|e| {
        Err(match e {
            mpsc::RecvTimeoutError::Timeout => "out of time".into(),
            mpsc::RecvTimeoutError::Disconnected => "the check crashed".into(),
        })
    })
}

fn decide(doc: &Document, workspace: &Path, event: &[u8]) -> Result<Option<Value>, String> {
    let problems = [doc.problems(), claude::unsupported(doc)].concat();
    if !problems.is_empty() {
        return Err(problems.join("; "));
    }
    let event: Value = serde_json::from_slice(event).map_err(|_| "the event isn't JSON".to_string())?;
    let root = workspace.canonicalize().map_err(|e| format!("cannot read the workspace: {}", e.kind()))?;
    claude::holds_access(doc, &root)?;
    match event["hook_event_name"].as_str() {
        Some("PreToolUse") => {
            let tool = event["tool_name"].as_str().ok_or("the event has no tool name")?;
            let (commands, access) = (at(doc, Point::Call).next().is_some(), at(doc, Point::Process).next().is_some());
            if !RUN.contains(&tool) {
                // The agent's own rules decide its file tools, so the gate has nothing to add about access there.
                if NEVER_RUN.contains(&tool) {
                    return Ok(None);
                }
                if commands && !listed(&doc.tools_without_commands, tool) {
                    return Err(format!(
                        "it can't tell what {tool} runs. If that tool never runs a command, a person can add it to tools_without_commands in the rules"
                    ));
                }
                if access && !listed(&doc.tools_without_files, tool) {
                    return Err(format!(
                        "it can't tell which files {tool} opens. If that tool never opens a file here, a person can add it to tools_without_files in the rules"
                    ));
                }
                return Ok(None);
            }
            if access && event["tool_input"].get("dangerouslyDisableSandbox").is_some_and(|v| v != &json!(false)) {
                return Err("a rule about access needs the sandbox, and this command asks to run outside it".into());
            }
            let command = event["tool_input"]["command"].as_str().ok_or("the event has no command that can be read")?;
            let decision = before_command(doc, command)?;
            receipt(&root, doc, "call", &decision)?;
            Ok(decision.refuses().then(|| {
                json!({"hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": format!("Refused by a rule:\n- {}", decision.reasons.join("\n- ")),
                }})
            }))
        }
        Some("Stop") => {
            let decision = at_release(doc, &root, event["last_assistant_message"].as_str());
            receipt(&root, doc, "release", &decision)?;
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

/// Claude Code's tools that run the text in `command`, and nothing else.
const RUN: [&str; 3] = ["Bash", "Monitor", "PowerShell"];

/// Claude Code's tools that never run a command. What an agent it starts runs is asked about when that agent runs it.
/// Any other tool could run one, and only the tool knows how it reads its input. So the gate doesn't guess: it refuses.
/// That includes the tools that ask an MCP server for a resource, because the server decides what that does.
const NEVER_RUN: [&str; 15] = [
    "Agent",
    "AskUserQuestion",
    "Edit",
    "EnterPlanMode",
    "ExitPlanMode",
    "Glob",
    "Grep",
    "NotebookEdit",
    "Read",
    "Task",
    "TodoWrite",
    "ToolSearch",
    "WebFetch",
    "WebSearch",
    "Write",
];

fn at(doc: &Document, point: Point) -> impl Iterator<Item = &Rule> {
    let points = claude::points();
    doc.rules.iter().filter(move |r| place(r, &points) == Some(point))
}

/// Rules about commands. The gate reads the text the agent sends, not the programs a script starts. A command that goes on in the
/// next line, after a backslash or PowerShell's backtick, is also read as one line.
pub fn before_command(doc: &Document, command: &str) -> Result<Decision, String> {
    let joined = ["\\\n", "`\r\n", "`\n"].iter().fold(command.to_owned(), |text, end| text.replace(end, ""));
    let mut decision = Decision::default();
    for rule in at(doc, Point::Call) {
        if let Some(Check::DenyCommand { pattern }) = &rule.check {
            let regex = Regex::new(pattern).map_err(|_| format!("{}: the pattern isn't valid", rule.id))?;
            if regex.is_match(command) || regex.is_match(&joined) {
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
    match run(&judge.argv, root, input.as_bytes(), Duration::from_secs(judge.timeout)) {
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
        (Some(Point::Process), Some(Check::DenyAccess { .. })) => true,
        (Some(Point::End), Some(Check::Absent { .. } | Check::Present { .. })) => true,
        (Some(Point::End), Some(Check::Command { .. })) => rule.object == Object::Files,
        (Some(Point::End), None) => rule.object == Object::Files && rule.judge.is_some(),
        _ => false,
    }
}

#[cfg(test)]
mod tests {
    use super::within;
    use std::time::Duration;

    #[test]
    fn a_decision_that_is_late_or_crashes_is_a_refusal() {
        let limit = Duration::from_millis(200);
        assert_eq!(within(limit, || Ok(1)), Ok(1));
        let late = within(limit, || {
            std::thread::sleep(Duration::from_secs(2));
            Ok(1)
        });
        assert_eq!(late, Err("out of time".into()));
        assert_eq!(within::<i32>(limit, || panic!("on purpose")), Err("the check crashed".into()));
    }
}
