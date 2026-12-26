//! `gal time` on made-up lists of sessions. Every text in them holds the word SECRET, which must never be printed.

use serde_json::{json, Value};
use std::fs;
use std::path::Path;
use std::process::Command;
use std::time::{SystemTime, UNIX_EPOCH};
use tempfile::TempDir;

const BIN: &str = env!("CARGO_BIN_EXE_gal");

/// A time so many minutes before `now`, as the agents write it.
fn at(now: u64, minutes: u64) -> String {
    let seconds = now - minutes * 60;
    let (days, rest) = (seconds / 86_400, seconds % 86_400);
    // The calendar by the method of Howard Hinnant.
    let z = days + 719_468;
    let (era, of_era) = (z / 146_097, z % 146_097);
    let year = (of_era - of_era / 1460 + of_era / 36_524 - of_era / 146_096) / 365;
    let of_year = of_era - (365 * year + year / 4 - year / 100);
    let part = (5 * of_year + 2) / 153;
    let (day, month) = (of_year - (153 * part + 2) / 5 + 1, if part < 10 { part + 3 } else { part - 9 });
    format!("{:04}-{month:02}-{day:02}T{:02}:{:02}:{:02}.000Z", year + era * 400 + u64::from(month <= 2), rest / 3600, rest % 3600 / 60, rest % 60)
}

fn write(path: &Path, lines: &[Value]) {
    fs::create_dir_all(path.parent().unwrap()).unwrap();
    fs::write(path, lines.iter().map(|line| format!("{line}\n")).collect::<String>()).unwrap();
}

/// A home with sessions of each agent, `ago` minutes back. Claude Code: waiting 30, programs 60, model 50, stopped 600, and a session that was resumed in a new list,
/// with 2 more of the model and 10 more stopped. Codex: 5, 20, 16, 60. GAL Raptor: 30 of the model.
fn home(ago: u64) -> TempDir {
    let dir = tempfile::tempdir().unwrap();
    let now = SystemTime::now().duration_since(UNIX_EPOCH).unwrap().as_secs();
    let t = |minute: u64| at(now, ago + 1000 - minute);
    let shop = dir.path().join("work/shop").display().to_string();
    let api = dir.path().join("work/api").display().to_string();
    let claude = |minute: u64, who: &str, content: Value| json!({"type": who, "uuid": format!("line-{minute}"), "timestamp": t(minute), "cwd": shop, "message": {"role": who, "content": content}});
    let used = |id: &str, name: &str| json!([{"type": "tool_use", "id": id, "name": name, "input": {"command": "SECRET-COMMAND"}}]);
    let back = |id: &str| json!([{"type": "tool_result", "tool_use_id": id, "content": "SECRET-OUTPUT"}]);
    let mut helper = claude(15, "assistant", used("helper", "Bash"));
    helper["isSidechain"] = json!(true);
    let first = [
        claude(0, "user", json!("SECRET-REQUEST")),
        claude(10, "assistant", json!([{"type": "text", "text": "SECRET-ANSWER"}])),
        helper,
        claude(20, "assistant", used("a", "Bash")),
        claude(80, "user", back("a")),
        claude(90, "assistant", used("b", "AskUserQuestion")),
        claude(120, "user", back("b")),
        claude(130, "assistant", json!([{"type": "text", "text": "SECRET-ANSWER"}])),
        json!({"type": "system", "timestamp": t(400), "content": "SECRET-NOTE"}),
        claude(730, "user", json!("SECRET-REQUEST")),
        claude(740, "assistant", json!([{"type": "thinking", "thinking": "SECRET-THOUGHT"}])),
    ];
    write(&dir.path().join(".claude/projects/-work-shop/one.jsonl"), &first);
    let more = [claude(750, "user", json!("SECRET-REQUEST")), claude(752, "assistant", json!([{"type": "text", "text": "SECRET-ANSWER"}]))];
    write(&dir.path().join(".claude/projects/-work-shop/two.jsonl"), &[first.as_slice(), &more].concat());
    let codex = |minute: u64, kind: &str, mut payload: Value| {
        payload["type"] = json!(kind);
        let of = if matches!(kind, "task_started" | "task_complete" | "token_count") { "event_msg" } else { "response_item" };
        json!({"timestamp": t(minute), "type": of, "payload": payload})
    };
    let meta = |folder: &str, source: &str| json!({"timestamp": t(0), "type": "session_meta", "payload": {"cwd": folder, "thread_source": source, "base_instructions": "SECRET-RULES"}});
    let call = |id: &str, name: &str| json!({"call_id": id, "name": name, "arguments": "SECRET-COMMAND"});
    let output = |id: &str| json!({"call_id": id, "output": "SECRET-OUTPUT"});
    let turns = [
        codex(0, "task_started", json!({})),
        codex(10, "function_call", call("q", "request_user_input")),
        codex(15, "function_call_output", output("q")),
        codex(16, "custom_tool_call", call("c", "exec")),
        codex(36, "custom_tool_call_output", output("c")),
        codex(40, "task_complete", json!({"last_agent_message": "SECRET-ANSWER"})),
        codex(70, "token_count", json!({})),
        codex(100, "task_started", json!({})),
        codex(101, "task_complete", json!({})),
    ];
    write(&dir.path().join(".codex/sessions/2026/12/26/rollout-one.jsonl"), &[vec![meta(&api, "user")], turns.to_vec()].concat());
    write(&dir.path().join(".codex/sessions/2026/12/26/rollout-helper.jsonl"), &[vec![meta(&api, "subagent")], turns.to_vec()].concat());
    write(&dir.path().join(".local/share/gal-raptor/engine-home/sessions/2026/12/26/rollout-two.jsonl"), &[meta(&shop, "user"), codex(0, "task_started", json!({})), codex(30, "task_complete", json!({}))]);
    fs::create_dir_all(dir.path().join("work/api")).unwrap();
    fs::create_dir_all(dir.path().join("work/shop")).unwrap();
    dir
}

/// What `gal time` says, with these arguments, in this home.
fn time(home: &Path, args: &[&str]) -> (i32, String) {
    let out = Command::new(BIN).arg("time").args(args).env_clear().env("HOME", home).current_dir(home).output().unwrap();
    let said = String::from_utf8(out.stdout).unwrap() + &String::from_utf8(out.stderr).unwrap();
    assert!(!said.contains("SECRET"), "a text of a session was printed:\n{said}");
    (out.status.code().unwrap(), said)
}

fn has(said: &str, lines: &[&str]) {
    for line in lines {
        assert!(said.contains(line), "{line:?} isn't in:\n{said}");
    }
}

#[test]
fn the_time_of_all_three_agents_is_added_up_by_folder() {
    let dir = home(0);
    let (code, said) = time(dir.path(), &[]);
    assert_eq!(code, 0, "{said}");
    has(&said, &[
        "Where the time of your agents went in the last 7 days\n",
        "4 sessions (Claude Code 2, Codex 1, GAL Raptor 1), 14:43 added up (hours:minutes)",
        "  waiting for your answer     0:35    4 %",
        "  programs running            1:20    9 %",
        "  the model at work           1:38   11 %",
        "  the agent had stopped      11:10   76 %",
        "You were asked 2 questions. The longest waited 0:30 for your answer, the middle one 0:18.",
        "~/work/shop     13:02         0:30      1:00     1:22    10:10",
        "~/work/api       1:41         0:05      0:20     0:16     1:00",
    ]);
}

#[test]
fn a_folder_or_one_session_can_be_asked_about() {
    let dir = home(0);
    let (_, said) = time(dir.path(), &["work/api"]);
    has(&said, &["1 session (Codex 1), 1:41 added up", "Started in ~/work/api", "You were asked one question. It waited 0:05 for your answer."]);
    let (_, said) = time(dir.path(), &[".claude/projects/-work-shop/one.jsonl"]);
    has(&said, &["went in this session\n", "1 session (Claude Code 1), 12:20 added up", "Started in ~/work/shop"]);
    let (code, said) = time(dir.path(), &["work/nothing-here"]);
    assert_eq!(code, 2, "{said}");
}

#[test]
fn only_the_days_that_were_asked_for_count() {
    let dir = home(20 * 24 * 60);
    let (code, said) = time(dir.path(), &[]);
    assert_eq!((code, said.as_str()), (0, "There is no session of Claude Code, Codex or GAL Raptor here in the last 7 days.\n"));
    let (_, said) = time(dir.path(), &["--days", "30"]);
    has(&said, &["in the last 30 days", "14:43 added up"]);
    let (code, said) = time(dir.path(), &["--days", "many"]);
    assert_eq!(code, 2, "{said}");
}
