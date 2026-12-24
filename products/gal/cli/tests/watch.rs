//! Was gal asked whenever an agent worked here? The lists of sessions are made up, in the form in which Claude Code and Codex write them. `agents.rs` has the same with the real agents.

mod common;

use common::takes;
use serde_json::{json, Value};
use std::fs;
use std::io::Write;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::time::{Duration, SystemTime, UNIX_EPOCH};

const RULES: &str = "[[control]]\nafter = { effect = \"read\", target = \"test/*\" }\non = { effect = \"run\", target = \"npm publish*\" }\ndecide = \"deny\"\n\n[end]\n";

struct Place {
    _kept: tempfile::TempDir,
    root: PathBuf,
    home: PathBuf,
}

/// A time so many seconds ago, as the agents write it.
fn at(ago: i64) -> String {
    let t = SystemTime::now().duration_since(UNIX_EPOCH).unwrap().as_secs() as i64 - ago;
    let (mut year, mut month, mut day) = (1970, 1, t / 86_400 + 1);
    let long = |y: i64, m: i64| match m {
        2 => 28 + i64::from(y % 4 == 0),
        4 | 6 | 9 | 11 => 30,
        _ => 31,
    };
    while day > long(year, month) {
        day -= long(year, month);
        month += 1;
        if month > 12 {
            (year, month) = (year + 1, 1);
        }
    }
    let s = t % 86_400;
    format!("{year}-{month:02}-{day:02}T{:02}:{:02}:{:02}.123Z", s / 3600, s / 60 % 60, s % 60)
}

fn earlier(file: &Path, seconds: u64) {
    fs::File::options().append(true).open(file).unwrap().set_modified(SystemTime::now() - Duration::from_secs(seconds)).unwrap();
}

impl Place {
    /// A project whose agents were given its rules an hour ago.
    fn new() -> Self {
        let kept = tempfile::tempdir().unwrap();
        let top = kept.path().canonicalize().unwrap();
        let it = Self { root: top.join("my shop"), home: top.join("home"), _kept: kept };
        it.put(&it.root.join(".agents/rules.gal"), RULES);
        it.put(&it.root.join("test/a.py"), "one case\n");
        fs::create_dir_all(it.root.join(".git")).unwrap();
        let (code, said) = it.gal(&["apply", "--for", "claude", "--for", "codex"]);
        assert_eq!(code, 0, "{said}");
        it.an_hour_ago();
        it
    }

    fn an_hour_ago(&self) {
        earlier(&self.root.join(".agents/applied.json"), 3600);
    }

    fn put(&self, file: &Path, text: &str) {
        fs::create_dir_all(file.parent().unwrap()).unwrap();
        fs::write(file, text).unwrap();
    }

    fn with(&self, args: &[&str], given: &str, more: &[(&str, &str)]) -> (i32, String) {
        fs::create_dir_all(&self.home).unwrap();
        let mut to = Command::new(env!("CARGO_BIN_EXE_gal"));
        to.args(args).env_clear().env("PATH", "/usr/bin:/bin").env("HOME", &self.home).env("GAL_TEST_MANAGED", self.home.join("managed")).envs(more.iter().copied()).current_dir(&self.root);
        let mut child = to.stdin(Stdio::piped()).stdout(Stdio::piped()).stderr(Stdio::piped()).spawn().unwrap();
        let _ = child.stdin.take().unwrap().write_all(given.as_bytes());
        let out = child.wait_with_output().unwrap();
        (out.status.code().unwrap(), String::from_utf8(out.stdout).unwrap() + &String::from_utf8(out.stderr).unwrap())
    }

    fn gal(&self, args: &[&str]) -> (i32, String) {
        self.with(args, "", &[])
    }

    /// The agent asks before it does something.
    fn asks(&self, agent: &str, session: &str, moment: &str, command: &str) {
        let call = json!({ "hook_event_name": moment, "session_id": session, "cwd": self.root, "tool_name": "Bash", "tool_input": { "command": command }, "tool_response": "" });
        self.with(&["follow", agent], &call.to_string(), &[]);
    }

    /// Claude Code's own list: each tool with what it gave back, or none if it is still at work.
    fn claude(&self, folder: &Path, session: &str, tools: &[(&str, i64, Option<bool>)]) {
        let name: String = folder.to_string_lossy().chars().map(|c| if c.is_ascii_alphanumeric() { c } else { '-' }).collect();
        let mut lines = vec!["not JSON".to_string(), json!({ "type": "user", "cwd": folder, "timestamp": at(9), "message": { "role": "user", "content": "do the work" } }).to_string()];
        for (n, (tool, ago, wrong)) in tools.iter().enumerate() {
            lines.push(json!({ "type": "assistant", "cwd": folder, "timestamp": at(*ago), "message": { "content": [{ "type": "tool_use", "id": format!("t{n}"), "name": tool, "input": { "command": "secret-word" } }] } }).to_string());
            lines.extend(wrong.map(|wrong| json!({ "type": "user", "cwd": folder, "timestamp": at(*ago), "message": { "content": [{ "type": "tool_result", "tool_use_id": format!("t{n}"), "is_error": wrong, "content": "x" }] } }).to_string()));
        }
        self.put(&self.home.join(format!(".claude/projects/{name}/{session}.jsonl")), &(lines.join("\n") + "\n"));
    }

    fn codex(&self, folder: &Path, session: &str, tools: &[(&str, i64)]) {
        let mut lines = vec![json!({ "timestamp": at(9), "type": "session_meta", "payload": { "id": session, "cwd": folder } }).to_string()];
        for (n, (tool, ago)) in tools.iter().enumerate() {
            let line = |payload: Value| json!({ "timestamp": at(*ago), "type": "response_item", "payload": payload }).to_string();
            lines.push(line(json!({ "type": "function_call", "name": tool, "call_id": format!("c{n}"), "arguments": "secret-word" })));
            lines.push(line(json!({ "type": "function_call_output", "call_id": format!("c{n}"), "output": "x" })));
        }
        self.put(&self.home.join(format!(".codex/sessions/2026/12/24/rollout-{session}.jsonl")), &(lines.join("\n") + "\n"));
    }

    /// Those that the scan names, as it says it.
    fn quiet(&self) -> Vec<String> {
        let (_, said) = self.gal(&["scan"]);
        assert!(!said.contains("secret-word"));
        said.lines().filter(|l| l.contains("without asking gal")).map(|l| l.trim().into()).collect()
    }

    fn watch(&self, agent: &str) -> Value {
        let (_, said) = self.gal(&["send", "--show"]);
        assert!(!said.contains("secret-word"));
        let proof: Value = serde_json::from_str(said.lines().find(|l| l.contains("/v1/proofs/")).unwrap()).unwrap();
        proof["body"]["watch"].as_array().unwrap().iter().find(|w| w["name"] == agent).unwrap().clone()
    }
}

#[test]
fn an_agent_that_asked_is_fine() {
    let it = Place::new();
    assert_eq!(it.watch("Claude Code"), json!({ "id": "claude-code", "name": "Claude Code", "asked": null, "refused": null, "refusals": 0, "alone": null }));
    it.asks("claude", "one", "PreToolUse", "cat test/a.py");
    it.asks("claude", "one", "PostToolUse", "cat test/a.py");
    it.asks("claude", "one", "PreToolUse", "npm publish");
    // Its list has the same work, some seconds before or after.
    it.claude(&it.root, "one", &[("Bash", 1, Some(false)), ("Bash", 0, Some(true))]);
    assert!(it.quiet().is_empty(), "{:?}", it.quiet());
    let watch = it.watch("Claude Code");
    assert!(watch["asked"].is_i64() && watch["refused"].is_i64() && watch["refusals"] == 1 && watch["alone"].is_null(), "{watch}");
    assert!(it.watch("Codex")["asked"].is_null());
}

#[test]
fn an_agent_that_worked_without_asking_is_named() {
    let it = Place::new();
    it.claude(&it.root, "one", &[("Bash", 300, Some(false))]);
    it.codex(&it.root, "two", &[("exec_command", 0)]);
    assert_eq!(it.quiet(), ["Claude Code worked here 5 minutes ago without asking gal about your rules.", "Codex worked here just now without asking gal about your rules."]);
    let alone = |agent: &str| it.watch(agent)["alone"].as_i64();
    assert!(alone("Claude Code").unwrap() + 299 <= alone("Codex").unwrap());
    // Another session that asks says nothing about this one.
    it.asks("claude", "three", "PreToolUse", "ls");
    assert_eq!(it.quiet().len(), 2);
    // The same session asked at first, and then no more.
    it.claude(&it.root, "one", &[]);
    let mark = |s: &str| fs::read_dir(it.home.join(".local/state/gal/asked")).unwrap().flatten().map(|f| f.path().join(s)).find(|f| f.exists()).unwrap();
    earlier(&mark("claude.three"), 600);
    it.claude(&it.root, "three", &[("Bash", 595, Some(false))]);
    assert_eq!(it.quiet().len(), 1);
    it.claude(&it.root, "three", &[("Bash", 595, Some(false)), ("Edit", 200, Some(false))]);
    assert_eq!(it.quiet().len(), 2);
    // Whoever gives the rules to the agents again has dealt with it.
    it.gal(&["apply", "--for", "claude", "--for", "codex"]);
    assert!(it.quiet().is_empty(), "{:?}", it.quiet());
}

/// A false alarm would teach people to look away. So these are none.
#[test]
fn what_says_nothing_is_no_alarm() {
    let it = Place::new();
    // Before the rules were given to it, for another project whose name begins the same way, what a person refused or stopped, and a tool that no rule can be about.
    it.claude(&it.root, "before", &[("Bash", 4000, Some(false))]);
    it.claude(&it.root.with_file_name("my shop 2"), "other", &[("Bash", 60, Some(false))]);
    it.claude(&it.root, "refused", &[("Bash", 60, Some(true)), ("Bash", 50, None), ("TodoWrite", 40, Some(false))]);
    it.codex(&it.root, "before", &[("exec_command", 4000)]);
    it.codex(&it.root.with_file_name("my shop 2"), "other", &[("exec_command", 60)]);
    it.codex(&it.root, "plan", &[("update_plan", 60)]);
    assert!(it.quiet().is_empty(), "{:?}", it.quiet());
    // Where nothing was given to the agents, nobody has to ask.
    let none = Place::new();
    none.claude(&none.root, "one", &[("Bash", 60, Some(false))]);
    assert_eq!(none.quiet().len(), 1);
    none.put(&none.root.join(".agents/rules.gal"), "[end]\n");
    none.gal(&["apply", "--for", "claude", "--for", "codex"]);
    none.an_hour_ago();
    assert!(none.quiet().is_empty(), "{:?}", none.quiet());
    // Work in a folder of the project counts.
    it.claude(&it.root.join("api"), "inside", &[("Write", 60, Some(false))]);
    assert_eq!(it.quiet().len(), 1);
}

/// What a session calls itself comes from outside, and a file is named after it.
#[test]
fn a_name_of_a_session_leads_nowhere_else() {
    let it = Place::new();
    it.asks("claude", "../../../../evil", "PreToolUse", "ls");
    assert!(!it.home.join("evil").exists() && !it.home.join(".local/evil").exists());
    assert!(it.watch("Claude Code")["asked"].is_i64());
}

/// What a person asked for once goes out while the agents work, and not more often than said.
#[test]
fn reports_go_out_by_themselves() {
    let it = Place::new();
    let (to, got) = takes(6);
    let (code, said) = it.with(&["send", "--keep", "--to", &to], "", &[("GAL_TOKEN", "made-up-key"), ("GAL_COMPUTER", "laptop")]);
    assert!(code == 0 && said.contains("goes out by itself") && !said.contains("made-up-key"), "{said}");
    let keep = fs::read_dir(it.home.join(".local/state/gal/keep")).unwrap().next().unwrap().unwrap().path();
    #[cfg(unix)]
    assert_eq!(std::os::unix::fs::PermissionsExt::mode(&fs::metadata(&keep).unwrap().permissions()) & 0o777, 0o600);
    // It was just sent, so this one waits.
    it.asks("claude", "one", "PreToolUse", "ls");
    earlier(&keep, 700);
    it.asks("claude", "one", "PreToolUse", "ls");
    it.asks("claude", "one", "PreToolUse", "ls");
    for _ in 0..200 {
        if got.is_finished() {
            break;
        }
        std::thread::sleep(Duration::from_millis(50));
    }
    assert!(got.is_finished(), "it wasn't sent again: {:?}", fs::read_to_string(keep.with_extension("problem")));
    let sent = got.join().unwrap();
    let count = |what: &str| sent.iter().filter(|s| s.starts_with(&format!("PUT {what}"))).count();
    assert_eq!((count("/v1/projects/"), count("/v1/decisions/"), count("/v1/proofs/")), (2, 2, 2));
    assert!(sent.iter().all(|s| s.contains("Bearer made-up-key")));
    let last: Value = serde_json::from_str(sent[5].split_once("\r\n\r\n").unwrap().1).unwrap();
    assert!(last["computer"] == "laptop" && last["watch"][0]["asked"].is_i64() && last["agents"] == json!([]), "{last}");
    // When it doesn't arrive any more, the scan says so.
    assert!(!it.gal(&["scan"]).1.contains("isn't up to date"));
    earlier(&keep, 700);
    it.asks("claude", "one", "PreToolUse", "ls");
    let mut said = String::new();
    for _ in 0..100 {
        said = it.gal(&["scan"]).1;
        if said.contains("isn't up to date") {
            break;
        }
        std::thread::sleep(Duration::from_millis(50));
    }
    assert!(said.contains("What your team sees isn't up to date: no service answers at"), "{said}");
    let (code, said) = it.gal(&["send", "--stop"]);
    assert!(code == 0 && said.contains("Nothing goes out by itself any more."), "{said}");
    assert!(!keep.exists() && !it.gal(&["scan"]).1.contains("isn't up to date"));
    assert!(it.gal(&["send", "--stop"]).1.contains("Nothing went out by itself."));
    assert_eq!(it.gal(&["send", "--stop", "--keep"]).0, 2);
}
