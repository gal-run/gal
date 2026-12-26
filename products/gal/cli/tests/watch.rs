//! Was gal asked whenever an agent worked here? The lists of sessions are made up, in the form in which Claude Code and Codex write them. `agents.rs` has the same with the real agents.

mod common;

use common::{answers, at, takes};
use serde_json::{json, Value};
use std::fs;
use std::io::Write;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::time::{Duration, SystemTime};

const RULES: &str = "[[control]]\nafter = { effect = \"read\", target = \"test/*\" }\non = { effect = \"run\", target = \"npm publish*\" }\ndecide = \"deny\"\n\n[end]\n";

struct Place {
    _kept: tempfile::TempDir,
    root: PathBuf,
    home: PathBuf,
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
    fn asks(&self, agent: &str, session: &str, moment: &str, command: &str) -> String {
        let call = json!({ "hook_event_name": moment, "session_id": session, "cwd": self.root, "tool_name": "Bash", "tool_input": { "command": command }, "tool_response": "" });
        self.with(&["follow", agent], &call.to_string(), &[]).1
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

    /// What Claude Code did in one session: each tool with what it got, how long ago, and what it gave back. With `false` it went wrong, or somebody refused it.
    fn did(&self, session: &str, all: &[(&str, Value, i64, bool, &str)]) {
        let name: String = self.root.to_string_lossy().chars().map(|c| if c.is_ascii_alphanumeric() { c } else { '-' }).collect();
        let line = |ago: i64, part: Value| json!({ "type": "x", "cwd": self.root, "timestamp": at(ago), "message": { "content": [part] } }).to_string();
        let lines = all.iter().enumerate().flat_map(|(n, (tool, input, ago, well, said))| {
            let id = format!("t{n}");
            [line(*ago, json!({ "type": "tool_use", "id": id, "name": tool, "input": input })), line(*ago, json!({ "type": "tool_result", "tool_use_id": id, "is_error": !well, "content": said }))]
        });
        self.put(&self.home.join(format!(".claude/projects/{name}/{session}.jsonl")), &(lines.collect::<Vec<_>>().join("\n") + "\n"));
    }

    /// The same for Codex, which writes one line when something is over.
    fn did_in_codex(&self, session: &str, all: &[(Value, i64)]) {
        let first = json!({ "timestamp": at(9), "type": "session_meta", "payload": { "id": session, "cwd": self.root } }).to_string();
        let lines = all.iter().map(|(item, ago)| json!({ "timestamp": at(*ago), "type": "event_msg", "payload": { "type": "item_completed", "item": item } }).to_string());
        self.put(&self.home.join(format!(".codex/sessions/2026/12/24/rollout-{session}.jsonl")), &(std::iter::once(first).chain(lines).collect::<Vec<_>>().join("\n") + "\n"));
    }

    fn rules(&self, text: &str) {
        self.put(&self.root.join(".agents/rules.gal"), &format!("{text}\n[end]\n"));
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

/// The team sees when something was refused and by which rule, and never what the agent tried.
#[test]
fn what_was_refused_is_named_by_its_rule() {
    let it = Place::new();
    it.asks("claude", "one", "PreToolUse", "cat test/a.py");
    it.asks("claude", "one", "PostToolUse", "cat test/a.py");
    assert!(it.asks("claude", "one", "PreToolUse", "npm publish secret-word").contains("deny"));
    let watch = it.watch("Claude Code");
    assert_eq!(watch["which"], json!([{ "at": watch["refused"], "rules": ["deny run npm publish*, after read test/*"] }]), "{watch}");
    // A refusal that an older gal marked has no rule to name: it counts, and isn't listed.
    let mark = fs::read_dir(it.home.join(".local/state/gal/asked")).unwrap().flatten().map(|f| f.path().join("claude.one")).find(|f| f.exists()).unwrap();
    let kept = fs::read_to_string(&mark).unwrap();
    fs::write(&mark, format!("{}\n{kept}", watch["refused"].as_i64().unwrap() - 100)).unwrap();
    let watch = it.watch("Claude Code");
    assert!(watch["refusals"] == 2 && watch["which"].as_array().unwrap().len() == 1, "{watch}");
    // Only the last twenty are named, the newest first.
    let many: String = (0..30).map(|n| format!("{}\n\trule {n}\n", watch["refused"].as_i64().unwrap() - 1000 + n)).collect();
    fs::write(&mark, many).unwrap();
    let watch = it.watch("Claude Code");
    let which = watch["which"].as_array().unwrap();
    assert!(watch["refusals"] == 30 && which.len() == 20 && which[0]["rules"] == json!(["rule 29"]) && which[19]["rules"] == json!(["rule 10"]), "{watch}");
}

/// The end of the work can be refused too, and is named by the rules that are broken.
#[test]
fn a_refused_end_is_named_by_the_rules_broken() {
    let it = Place::new();
    it.rules("[[control]]\non = { effect = \"finish\", target = \"test/*\", text = 'one case' }\ndecide = \"deny\"\n");
    it.gal(&["apply", "--for", "claude", "--for", "codex"]);
    it.an_hour_ago();
    it.asks("claude", "one", "Stop", "");
    let watch = it.watch("Claude Code");
    assert_eq!(watch["which"][0]["rules"], json!(["deny finish test/* one case"]), "{watch}");
}

/// One action can be against many rules. Only ten are named, so the report stays one that the services take.
#[test]
fn only_ten_rules_of_a_refusal_are_named() {
    let it = Place::new();
    let rule = |end: usize| format!("[[control]]\nafter = {{ effect = \"read\", target = \"test/*\" }}\non = {{ effect = \"run\", target = \"{}*\" }}\ndecide = \"deny\"\n", &"make publish now"[..end]);
    it.rules(&(1..=12).map(rule).collect::<String>());
    it.gal(&["apply", "--for", "claude"]);
    it.an_hour_ago();
    it.asks("claude", "one", "PreToolUse", "cat test/a.py");
    it.asks("claude", "one", "PostToolUse", "cat test/a.py");
    assert!(it.asks("claude", "one", "PreToolUse", "make publish now").contains("deny"));
    let watch = it.watch("Claude Code");
    assert_eq!(watch["which"][0]["rules"].as_array().map(Vec::len), Some(10), "{watch}");
}

/// A service from before the list of what was refused takes the report without it.
#[test]
fn an_older_service_gets_the_report_without_the_list() {
    let it = Place::new();
    it.asks("claude", "one", "PreToolUse", "cat test/a.py");
    it.asks("claude", "one", "PostToolUse", "cat test/a.py");
    it.asks("claude", "one", "PreToolUse", "npm publish");
    let no = r#"{"error":"this isn't a report of gal try: json: unknown field \"which\""}"#;
    let (rest, rest_took) = takes(2);
    let (older, took) = answers(vec![
        format!("HTTP/1.1 400 Bad Request\r\nContent-Type: application/json\r\nContent-Length: {}\r\nConnection: close\r\n\r\n{no}", no.len()),
        "HTTP/1.1 204 No Content\r\nConnection: close\r\n\r\n".into(),
    ]);
    let (code, said) = it.with(&["send"], "", &[("GAL_URL", &rest), ("GAL_ENFORCEMENTS_URL", &older)]);
    assert!(code == 0 && said.contains("has no list of what was refused"), "{code} {said}");
    let took = took.join().unwrap();
    assert!(took[0].contains("\"which\"") && !took[1].contains("\"which\"") && took[1].contains("\"refusals\":1"), "{took:?}");
    rest_took.join().unwrap();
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

const DAY: i64 = 86_400;

fn runs(command: &str) -> Value {
    json!({ "command": command })
}

/// The rules are asked about what was done before anybody wrote them, and nothing of it is started again.
#[test]
fn the_last_days_show_what_a_rule_would_have_stopped() {
    let it = Place::new();
    it.put(&it.root.join(".env"), "KEY=made-up\n");
    it.put(&it.root.join("README.md"), "# Shop\n");
    it.rules("[[control]]\non = { effect = \"read\", target = \".env\" }\ndecide = \"deny\"\n\n[[control]]\non = { effect = \"run\", target = \"git push*\" }\ndecide = \"ask\"\n\n[[control]]\non = { effect = \"write\", target = \"dist/*\" }\ndecide = \"deny\"\nfrom = \"9000-01-08\"\n");
    it.did("one", &[
        ("Bash", runs("cat .env"), 9 * DAY, true, "KEY"),
        ("Bash", runs("cat README.md"), 3 * DAY, true, "# Shop"),
        ("Bash", runs("cat .env | head -1"), 2 * DAY, true, "KEY"),
        ("Bash", runs("touch made-by-the-test && git push origin main"), 2 * DAY, false, "Exit code 1\nno remote"),
        ("Read", json!({ "file_path": it.root.join(".env") }), 7200, true, "KEY"),
        // Somebody refused this one, so it never happened.
        ("Bash", runs("cat .env; echo refused"), 60, false, "The user doesn't want to proceed with this tool use."),
        ("TodoWrite", json!({ "todos": [] }), 60, true, "ok"),
    ]);
    let ran = |line: &str| json!({ "type": "CommandExecution", "command": ["/bin/bash", "-lc", line], "cwd": it.root, "status": "completed" });
    let declined = json!({ "type": "CommandExecution", "command": ["/bin/bash", "-lc", "cat .env; echo declined"], "cwd": it.root, "status": "declined" });
    let changed = json!({ "type": "FileChange", "changes": { it.root.join("dist/a.js").to_str().unwrap(): { "type": "add", "content": "1\n" }, it.root.join("src/a.js").to_str().unwrap(): { "type": "add", "content": "1\n" } }, "status": "completed" });
    it.did_in_codex("two", &[(ran("ls -la"), 3000), (ran("grep -c KEY .env"), 2000), (declined, 1500), (changed, 1000)]);
    let (code, said) = it.gal(&["try", "--past"]);
    assert_eq!(code, 0, "{said}");
    assert!(said.contains("In the last 7 days your agents did 8 things here, in 2 sessions. These rules would have stepped in 5 times."), "{said}");
    let lines: Vec<&str> = said.lines().map(str::trim).collect();
    // The rule that stops most comes first, and the newest action of each. One of them doesn't count yet, and this is how a person sees what it will do.
    let at = |what: &str| lines.iter().position(|l| l.contains(what)).unwrap_or_else(|| panic!("{what} is missing in\n{said}"));
    assert!(at("deny read .env") < at("grep -c KEY .env") && at("grep -c KEY .env") < at("Read ") && at("Read ") < at("cat .env | head -1") && at("cat .env | head -1") < at("ask run git push*"), "{said}");
    assert!(lines[at("deny read .env")].ends_with("3 times") && lines[at("ask run git push*")].ends_with("once") && lines[at("deny write dist/*")].ends_with("once"), "{said}");
    assert!(lines[at("grep -c KEY")].starts_with("Codex, 33 minutes ago") && lines[at("Read ")].starts_with("Claude Code, 2 hours ago") && lines[at("Read ")].ends_with(" Read .env"), "{said}");
    assert!(!said.contains("refused") && !said.contains("declined") && !said.contains("README") && !it.root.join("made-by-the-test").exists(), "{said}");
    // One agent, and more days
    let (_, said) = it.gal(&["try", "--past", "--for", "codex"]);
    assert!(said.contains("did 4 things here, in 1 session. These rules would have stepped in twice."), "{said}");
    let (_, said) = it.gal(&["try", "--past", "30", "--for", "claude"]);
    assert!(said.contains("In the last 30 days your agents did 5 things here, in 1 session. These rules would have stepped in 4 times."), "{said}");
    let (_, said) = it.gal(&["try", "--past", "1", "--for", "claude"]);
    assert!(said.contains("In the last 1 day your agents did 1 thing here"), "{said}");
}

/// What a rule remembers of a session counts in it, and not in another one.
#[test]
fn a_rule_that_looks_back_knows_what_was_done_before() {
    let it = Place::new();
    it.put(&it.root.join("customers/a.csv"), "x\n");
    it.rules("[[control]]\nafter = { effect = \"read\", target = \"customers/*\" }\non = { effect = \"connect\" }\ndecide = \"deny\"\n");
    let get = |ago| ("Bash", runs("curl https://example.org/"), ago, true, "ok");
    it.did("one", &[get(900), ("Bash", runs("cat customers/a.csv"), 800, true, "x"), get(700)]);
    it.did("two", &[get(600)]);
    let (_, said) = it.gal(&["try", "--past"]);
    assert!(said.contains("did 4 things here, in 2 sessions. These rules would have stepped in once.") && said.contains("11 minutes ago"), "{said}");
}

/// A script that lies here now can have been another one on the day when it ran.
#[test]
fn a_script_of_today_says_nothing_about_an_older_day() {
    let it = Place::new();
    it.put(&it.root.join(".env"), "KEY=made-up\n");
    it.put(&it.root.join("show.sh"), "cat .env\n");
    it.rules("[[control]]\non = { effect = \"read\", target = \".env\" }\ndecide = \"deny\"\n");
    it.did("one", &[("Bash", runs("sh show.sh"), 2 * DAY, true, "KEY")]);
    let (_, said) = it.gal(&["try", "--past"]);
    assert!(said.contains("did 1 thing here, in 1 session. None of these rules would have stepped in."), "{said}");
    assert!(it.asks("claude", "one", "PreToolUse", "sh show.sh").contains("It stands in show.sh, which opens .env."));
}

/// A search goes on without the closed file, so nobody was stopped.
#[test]
fn a_search_that_goes_on_doesnt_count() {
    let it = Place::new();
    it.put(&it.root.join(".env"), "KEY=made-up\n");
    it.rules("[[control]]\non = { effect = \"read\", target = \".env\" }\ndecide = \"deny\"\n");
    it.did("one", &[("Bash", runs("grep -rn KEY ."), 60, true, "./.env:1:KEY=made-up"), ("Bash", runs("cat ./.env"), 50, true, "KEY=made-up")]);
    let (_, said) = it.gal(&["try", "--past"]);
    assert!(said.contains("did 2 things here, in 1 session. These rules would have stepped in once.") && !said.contains("grep"), "{said}");
}

/// What can't be asked is said, and never counts as fine.
#[test]
fn what_the_last_days_cant_show_is_said() {
    let it = Place::new();
    let nothing = it.gal(&["try", "--past"]);
    assert!(nothing.0 == 0 && nothing.1.contains("Claude Code and Codex did nothing here in the last 7 days, or not on this computer."), "{nothing:?}");
    it.put(&it.root.join("check.sh"), "#!/bin/sh\ntouch started\necho '\"deny\"'\n");
    it.rules("[[control]]\non = { effect = \"run\", target = \"ls*\" }\ndecide = { program = \"check.sh\" }\n\n[[control]]\non = { effect = \"finish\", text = \"should work\" }\ndecide = \"deny\"\n");
    it.did("one", &[("Bash", runs("ls"), 60, true, "")]);
    let (_, said) = it.gal(&["try", "--past"]);
    assert!(said.contains("None of these rules would have stepped in.") && said.contains("2 rules weren't asked") && !it.root.join("started").exists(), "{said}");
    for (args, why) in [(&["try", "--past", "--for", "gemini"][..], "only Claude Code and Codex keep a list"), (&["try", "--past", "--company"], "can't go with --company")] {
        let (code, said) = it.gal(args);
        assert!(code == 2 && said.contains(why), "{said}");
    }
}

/// What a person said no to comes back as a rule that asks first, and the project's file never holds the command itself.
#[test]
fn what_a_person_refused_becomes_a_ready_rule() {
    let it = Place::new();
    // Each agent's own words for it. A command that failed, or that Codex declined by itself, says something else.
    let no = "The user doesn't want to proceed with this tool use. The tool use was rejected.";
    let bash = |command: &str| json!({ "command": command });
    it.did("one", &[
        ("Bash", bash("git push origin main"), 90, false, no),
        ("Bash", bash("cd app && git push --force 2>&1 | tail -3"), 80, false, no),
        ("Bash", bash("rm -rf build"), 70, false, "Exit code 1"),
        ("Bash", bash("git add -A && git commit -m work"), 60, false, no),
        ("Write", json!({ "file_path": "src/a.js", "content": "x" }), 50, false, no),
    ]);
    let codex = |command: &str, said: &str| json!({ "type": "CommandExecution", "command": ["bash", "-lc", command], "status": "declined", "aggregated_output": said });
    it.did_in_codex("two", &[(codex("make deploy", "exec command rejected by user"), 40), (codex("make release", "this command is forbidden"), 30)]);
    let (code, said) = it.gal(&["suggest", "--usual"]);
    assert!(code == 0 && said.contains(" 1  refused by a person  twice in the last 30 days\n    ask run git push*\n"), "{said}");
    assert!(said.contains(" 2  refused by a person  once in the last 30 days\n    ask run make deploy*\n"), "{said}");
    for not in ["run rm", "git add", "git commit", "make release", "src/a.js"] {
        assert!(!said.contains(not), "{not}: {said}");
    }
    let (code, said) = it.gal(&["suggest", "--take", "1", "--owner", "Dana"]);
    let rules = fs::read_to_string(it.root.join(".agents/rules.gal")).unwrap();
    assert!(code == 0 && rules.contains("# refused by a person: twice in the last 30 days\n[[control]]\non = { effect = \"run\", target = \"git push*\" }\ndecide = \"ask\"\n"), "{said}{rules}");
    assert!(!rules.contains("origin") && !rules.contains("--force"), "{rules}");
    // It holds now, and isn't offered again.
    let (_, said) = it.gal(&["suggest", "--usual"]);
    assert!(!said.contains("git push") && said.contains("ask run make deploy*"), "{said}");
    // With nothing refused, nothing is made up.
    fs::remove_dir_all(it.home.join(".claude/projects")).unwrap();
    fs::remove_dir_all(it.home.join(".codex/sessions")).unwrap();
    assert!(!it.gal(&["suggest", "--usual"]).1.contains("refused by a person"));
}

/// Requests aren't replayed, so the report says that a rule about them isn't seen there.
#[test]
fn a_rule_about_requests_is_named_as_left_out_of_the_past() {
    let it = Place::new();
    it.rules("[[control]]\nafter = { effect = \"prompt\", result = \"production\" }\non = { effect = \"run\", target = \"make deploy*\" }\ndecide = \"deny\"\n");
    it.did("one", &[("Bash", json!({ "command": "make deploy" }), 60, true, "ok")]);
    let (code, said) = it.gal(&["try", "--past"]);
    assert!(code == 0 && said.contains("None of these rules would have stepped in.") && said.contains("What you asked for isn't replayed"), "{said}");
}
