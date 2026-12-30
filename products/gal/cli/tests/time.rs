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

/// A new folder under its real name, which is what an agent writes down. On macOS, the temporary folder stands behind a link.
fn folder() -> TempDir {
    tempfile::tempdir_in(std::env::temp_dir().canonicalize().unwrap()).unwrap()
}

/// A home with sessions of each agent, `ago` minutes back. Claude Code: waiting 30, programs 60, model 50, stopped 600, and a session that was resumed in a new list,
/// with 2 more of the model and 10 more stopped. Codex: 5, 20, 16, 60. GAL Raptor: 30 of the model.
fn home(ago: u64) -> TempDir {
    let dir = folder();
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
fn stdin_uses_one_open_file_and_never_discovers_other_sessions() {
    let dir = home(0);
    let path = ".claude/projects/-work-shop/one.jsonl";
    let input = fs::File::open(dir.path().join(path)).unwrap();
    let output = Command::new(BIN).args(["time","--json","--stdin"]).env_clear().env("HOME",dir.path()).stdin(input).output().unwrap();
    assert!(output.status.success());
    let (_, expected) = time(dir.path(), &["--json",path]);
    assert_eq!(output.stdout, expected.as_bytes());
    assert!(output.stderr.is_empty());
    assert_eq!(time(dir.path(), &["--stdin"]).0,2);
    assert_eq!(time(dir.path(), &["--json",path,"--stdin"]).0,2);
}

#[test]
fn json_uses_the_same_times_without_parents_or_messages() {
    let dir = home(0);
    let (code, said) = time(dir.path(), &["--json"]);
    assert_eq!(code, 0);
    assert!(!said.contains("work"));
    assert_eq!(serde_json::from_str::<Value>(&said).unwrap(), json!({
        "schema":"gal.time/1", "days":7,
        "rows":[
            {"group":1,"folder":"api","agent":"Codex","sessions":1,"ms":[300000,1200000,960000,3600000]},
            {"group":2,"folder":"shop","agent":"Claude Code","sessions":2,"ms":[1800000,3600000,3120000,36600000]},
            {"group":2,"folder":"shop","agent":"GAL Raptor","sessions":1,"ms":[0,0,1800000,0]}
        ]
    }));
    let (_, one) = time(dir.path(), &[".codex/sessions/2026/12/26/rollout-one.jsonl","--json"]);
    let report: Value = serde_json::from_str(&one).unwrap();
    assert!(report["days"].is_null());
    assert_eq!(report["rows"][0]["agent"],"Codex format");
    assert_eq!(report["rows"].as_array().unwrap().len(),1);
    let aged = home(9 * 24 * 60);
    let (_, out) = time(aged.path(), &["--days","1","--json"]);
    assert_eq!(serde_json::from_str::<Value>(&out).unwrap(),json!({"schema":"gal.time/1","days":1,"rows":[]}));
    assert_eq!(time(dir.path(), &["--json","--json"]).0,2);
}

#[test]
fn reports_keep_namesakes_separate_even_after_sanitizing_the_labels() {
    let dir = folder();
    let start = SystemTime::now().duration_since(UNIX_EPOCH).unwrap().as_secs();
    for (i, path) in ["/SECRET-A/design","C:\\SECRET-B\\design","/SECRET-C/de\u{202e}sign"].iter().enumerate() {
        write(&dir.path().join(format!(".codex/sessions/2026/12/26/rollout-{i}.jsonl")), &[
            json!({"type":"session_meta","payload":{"cwd":path}}),
            json!({"type":"event_msg","timestamp":at(start,5),"payload":{"type":"task_started"}}),
            json!({"type":"event_msg","timestamp":at(start,3),"payload":{"type":"task_complete"}}),
        ]);
    }
    let (_, out) = time(dir.path(), &["--json"]);
    let report: Value = serde_json::from_str(&out).unwrap();
    let rows = report["rows"].as_array().unwrap();
    assert_eq!(rows.len(),3);
    for (i, row) in rows.iter().enumerate() {
        assert_eq!(row["group"],i+1);
        assert_eq!(row["folder"],"design");
        assert_eq!(row["ms"],json!([0,0,120000,0]));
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

/// What each model read and wrote is added up: an answer once, also from a resumed list, helpers too, and Codex's sums by what each answer added.
#[test]
fn the_tokens_of_each_model_are_counted_once() {
    let dir = folder();
    let now = SystemTime::now().duration_since(UNIX_EPOCH).unwrap().as_secs();
    let t = |minute: u64| at(now, 100 - minute);
    let shop = dir.path().join("work/shop").display().to_string();
    let said = |minute: u64, id: &str, model: &str, [input, written, read, out]: [u64; 4]| {
        json!({"type": "assistant", "uuid": format!("line-{id}-{minute}"), "timestamp": t(minute), "cwd": shop, "message": {"role": "assistant", "id": id, "model": model,
            "content": [{"type": "text", "text": "SECRET-ANSWER"}], "usage": {"input_tokens": input, "cache_creation_input_tokens": written, "cache_read_input_tokens": read, "output_tokens": out}}})
    };
    let asked = json!({"type": "user", "uuid": "asked", "timestamp": t(0), "cwd": shop, "message": {"role": "user", "content": "SECRET-REQUEST"}});
    // One answer in two lines, an answer of another model, and one that Claude Code wrote itself.
    let list = [asked, said(1, "m1", "claude-opus-test", [10, 90, 900, 50]), said(2, "m1", "claude-opus-test", [10, 90, 900, 50]),
        said(3, "m2", "claude-haiku-test", [5, 0, 0, 7]), said(4, "m4", "<synthetic>", [0, 0, 0, 900])];
    write(&dir.path().join(".claude/projects/-work-shop/one.jsonl"), &list);
    write(&dir.path().join(".claude/projects/-work-shop/resumed.jsonl"), &list);
    let mut helper = said(5, "m3", "claude-opus-test", [0, 0, 2000, 100]);
    helper["isSidechain"] = json!(true);
    write(&dir.path().join(".claude/projects/-work-shop/one/subagents/agent-a.jsonl"), &[helper]);
    let line = |minute: u64, of: &str, payload: Value| json!({"timestamp": t(minute), "type": of, "payload": payload});
    let count = |minute: u64, total: u64, input: u64, cached: u64, out: u64| {
        line(minute, "event_msg", json!({"type": "token_count", "info": {"total_token_usage": {"total_tokens": total},
            "last_token_usage": {"input_tokens": input, "cached_input_tokens": cached, "output_tokens": out}}}))
    };
    let meta = |source: &str| line(0, "session_meta", json!({"cwd": shop, "thread_source": source}));
    let model = |name: &str| line(0, "turn_context", json!({"model": name}));
    write(&dir.path().join(".codex/sessions/2026/12/26/rollout-one.jsonl"),
        &[meta("user"), model("gpt-x"), line(0, "event_msg", json!({"type": "task_started"})), count(1, 100, 80, 40, 20), count(2, 100, 80, 40, 20), count(3, 250, 120, 60, 30),
            line(4, "event_msg", json!({"type": "task_complete"}))]);
    write(&dir.path().join(".codex/sessions/2026/12/26/rollout-helper.jsonl"), &[meta("subagent"), model("gpt-y"), count(1, 1_512_000, 1_500_000, 0, 12_000)]);
    fs::create_dir_all(dir.path().join("work/shop")).unwrap();

    let (code, out) = time(dir.path(), &[]);
    assert_eq!(code, 0, "{out}");
    has(&out, &[
        "Tokens, by model   answers     read  from cache    wrote\n\
         gpt-y                    1    1.5 M         0 %     12 k\n\
         claude-opus-test         2    3.0 k        97 %      150\n\
         gpt-x                    2      200        50 %       50\n\
         claude-haiku-test        1        5         0 %        7\n",
        // Neither the helpers nor the copy of a list add a session.
        "2 sessions (Claude Code 1, Codex 1)",
    ]);
    // One session, with its helpers.
    let (_, out) = time(dir.path(), &[".claude/projects/-work-shop/one.jsonl"]);
    has(&out, &["claude-opus-test         2    3.0 k        97 %      150"]);
    let (_, out) = time(dir.path(), &[".codex/sessions/2026/12/26/rollout-helper.jsonl"]);
    has(&out, &["These are only lists of helpers, so there is no time of yours to add up. Their tokens in this session:", "gpt-y"]);
}
