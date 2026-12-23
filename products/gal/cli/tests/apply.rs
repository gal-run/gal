//! `gal apply` and `gal follow`, run as programs on made-up projects. What the real agents do with it is in `tests/agents.rs`.
//!
//! Three promises are tested here. What a person wrote stays as it was. What gal wrote goes when its item goes. And whatever is wrong, nothing gets looser.

use serde_json::{json, Value};
use std::fs;
use std::io::Write;
use std::path::PathBuf;
use std::process::{Command, Output, Stdio};
use tempfile::TempDir;

const FILE: &str = ".agents/rules.gal";
const SETTINGS: &str = "{\n    \"model\": \"opus\",\n    \"permissions\": {\n        \"deny\": [\n            \"Read(./.env)\"\n        ]\n    },\n    \"hooks\": {\n        \"PreToolUse\": [\n            {\n                \"hooks\": [\n                    {\n                        \"type\": \"command\",\n                        \"command\": \"mine\"\n                    }\n                ]\n            }\n        ]\n    }\n}\n";
const CONFIG: &str = "# My own words.\nmodel = \"gpt-6.3-astra\"   # the good one\n\n[features]\n# keep this\nweb = true\n";
const ITEMS: &str = r#"
[[guidance]]
say = "Use pnpm."

[[guidance]]
after = { effect = "read", target = "test/*" }
say = "The tests are slow."

[[control]]
on = { effect = "read", target = "secrets/*" }
decide = "deny"

[[control]]
on = { effect = "run", target = "git push *" }
decide = "ask"

[[control]]
just = { effect = "write", target = "*.py" }
perform = "format"

[end]
"#;

struct Project {
    _kept: TempDir,
    root: PathBuf,
}

impl Project {
    fn new(items: &str) -> Self {
        let kept = tempfile::tempdir().unwrap();
        let root = kept.path().canonicalize().unwrap().join("shop");
        let it = Project { _kept: kept, root };
        for (name, text) in [(".git/HEAD", ""), ("AGENTS.md", "Hello.\n"), ("test/a.py", "x\n"), ("secrets/k", "x\n"), ("secrets.txt", "x\n"), (".agents/skills/deploy/SKILL.md", "---\nname: deploy\ndescription: how\n---\nx\n"), (FILE, items)] {
            it.put(name, text);
        }
        it.program("format", "echo \"$1\" >> \"$(dirname \"$0\")/../../formatted\"");
        it
    }

    fn put(&self, name: &str, text: &str) {
        let path = self.root.join(name);
        fs::create_dir_all(path.parent().unwrap()).unwrap();
        fs::write(path, text).unwrap();
    }

    fn program(&self, name: &str, does: &str) {
        let name = format!(".agents/programs/{name}");
        self.put(&name, &format!("#!/bin/sh\n{does}\n"));
        #[cfg(unix)]
        fs::set_permissions(self.root.join(name), std::os::unix::fs::PermissionsExt::from_mode(0o755)).unwrap();
    }

    fn read(&self, name: &str) -> String {
        fs::read_to_string(self.root.join(name)).unwrap_or_else(|_| format!("{name} isn't there"))
    }

    /// Every file with its text, and every link with where it leads.
    fn all(&self) -> Vec<(PathBuf, String)> {
        let (mut out, mut open) = (Vec::new(), vec![self.root.clone()]);
        while let Some(folder) = open.pop() {
            for path in fs::read_dir(folder).unwrap().map(|e| e.unwrap().path()) {
                if path.is_symlink() {
                    out.push((path.clone(), fs::read_link(path).unwrap().display().to_string()));
                } else if path.is_dir() {
                    open.push(path);
                } else {
                    out.push((path.clone(), fs::read_to_string(path).unwrap()));
                }
            }
        }
        out.sort();
        out
    }

    fn gal(&self, args: &[&str], given: Option<&Value>) -> Output {
        let home = self.root.join("../home");
        fs::create_dir_all(&home).unwrap();
        let mut child = Command::new(env!("CARGO_BIN_EXE_gal")).args(args).env_clear().env("PATH", "/usr/bin:/bin").env("HOME", &home).current_dir(&self.root).stdin(Stdio::piped()).stdout(Stdio::piped()).stderr(Stdio::piped()).spawn().unwrap();
        child.stdin.take().unwrap().write_all(given.map(Value::to_string).unwrap_or_default().as_bytes()).unwrap();
        child.wait_with_output().unwrap()
    }

    fn apply(&self, more: &[&str]) -> String {
        let out = self.gal(&[&["apply", "--for", "claude", "--for", "codex"], more].concat(), None);
        assert!(out.status.success(), "{}", String::from_utf8_lossy(&out.stderr));
        String::from_utf8(out.stdout).unwrap()
    }

    fn refuses(&self, args: &[&str]) -> String {
        let before = self.all();
        let out = self.gal(args, None);
        assert_eq!(out.status.code(), Some(1), "{}", String::from_utf8_lossy(&out.stdout));
        assert_eq!(self.all(), before, "something was changed");
        String::from_utf8(out.stderr).unwrap()
    }

    /// What `gal follow` says to a call of the agent, or the reason for a refusal of everything.
    fn follow(&self, agent: &str, session: &str, moment: &str, tool: &str, input: Value) -> Result<Value, String> {
        let call = json!({ "hook_event_name": moment, "session_id": session, "cwd": self.root, "tool_name": tool, "tool_input": input, "tool_response": "ok" });
        let out = self.gal(&["follow", agent], Some(&call));
        match out.status.code() {
            Some(0) => Ok(serde_json::from_slice(&out.stdout).unwrap()),
            code => {
                assert_eq!(code, Some(2), "only 2 refuses in both agents");
                Err(String::from_utf8(out.stderr).unwrap())
            }
        }
    }

    /// Does the agent, and what comes of it: allowed (and then done), ask or deny.
    fn does(&self, agent: &str, tool: &str, input: Value) -> String {
        let before = self.follow(agent, "one", "PreToolUse", tool, input.clone()).unwrap();
        let word = before["hookSpecificOutput"]["permissionDecision"].as_str().unwrap_or("nothing").to_string();
        if word != "deny" {
            self.follow(agent, "one", "PostToolUse", tool, input).unwrap();
        }
        word
    }
}

fn run(command: &str) -> Value {
    json!({ "command": command })
}

#[test]
fn what_a_person_wrote_stays_and_what_gal_wrote_goes() {
    let p = Project::new(ITEMS);
    p.put(".claude/settings.json", SETTINGS);
    p.put(".codex/config.toml", CONFIG);
    let before = p.all();

    let said = p.apply(&[]);
    assert!(said.contains(".claude/settings.json") && said.contains("Codex waits until you trust it"), "{said}");
    let settings: Value = serde_json::from_str(&p.read(".claude/settings.json")).unwrap();
    assert_eq!(settings["permissions"]["deny"], json!(["Read(./.env)", "Read(/secrets/**)"]));
    assert_eq!(settings["hooks"]["PreToolUse"][0]["hooks"][0]["command"], "mine");
    assert!(p.read(".claude/settings.json").contains("\n    \"model\""), "the file is indented as before");
    assert!(p.read(".codex/config.toml").starts_with("# My own words.\nmodel = \"gpt-6.3-astra\"   # the good one\n"));
    assert_eq!(p.read(".claude/rules/gal/always.md"), "Use pnpm.\n");
    let config: toml::Table = p.read(".codex/config.toml").parse().unwrap();
    assert_eq!(config["developer_instructions"].as_str(), Some("Use pnpm."));
    assert_eq!(config["permissions"]["gal"]["filesystem"][":workspace_roots"]["secrets"].as_str(), Some("deny"));

    // A second time there is nothing to do.
    let done = p.all();
    assert!(p.apply(&[]).contains("Nothing to change"));
    assert_eq!(p.all(), done);

    // Without the items, everything is as it was, to the last letter. Without the file, too.
    p.put(FILE, "[end]\n");
    p.apply(&[]);
    assert!(!p.read(".claude/settings.json").contains("secrets") && !p.read(".codex/config.toml").contains("secrets"));
    p.put(FILE, ITEMS);
    p.apply(&[]);
    fs::remove_file(p.root.join(FILE)).unwrap();
    p.apply(&[]);
    p.put(FILE, ITEMS);
    assert_eq!(p.all(), before);
}

#[test]
fn a_rule_that_a_person_has_too_stays_theirs() {
    let p = Project::new(ITEMS);
    p.put(".claude/settings.json", "{\"permissions\": {\"deny\": [\"Read(./secrets/**)\"]}}\n");
    p.apply(&[]);
    let settings: Value = serde_json::from_str(&p.read(".claude/settings.json")).unwrap();
    assert_eq!(settings["permissions"]["deny"], json!(["Read(./secrets/**)"]), "it stands there once");
    fs::remove_file(p.root.join(FILE)).unwrap();
    p.apply(&[]);
    let settings: Value = serde_json::from_str(&p.read(".claude/settings.json")).unwrap();
    assert_eq!(settings, json!({ "permissions": { "deny": ["Read(./secrets/**)"] } }));
}

#[test]
fn a_program_that_a_person_put_beside_ours_stays() {
    let p = Project::new(ITEMS);
    p.apply(&[]);
    let mut settings: Value = serde_json::from_str(&p.read(".claude/settings.json")).unwrap();
    settings["hooks"]["PreToolUse"][0]["hooks"].as_array_mut().unwrap().push(json!({ "type": "command", "command": "mine" }));
    p.put(".claude/settings.json", &settings.to_string());
    fs::remove_file(p.root.join(FILE)).unwrap();
    p.apply(&[]);
    let settings: Value = serde_json::from_str(&p.read(".claude/settings.json")).unwrap();
    assert_eq!(settings, json!({ "hooks": { "PreToolUse": [{ "hooks": [{ "type": "command", "command": "mine" }] }] } }));
}

/// A folder can't be written to, so the work ends halfway. What was written by then goes away again all the same.
#[cfg(unix)]
#[test]
fn work_that_ended_halfway_can_be_taken_back() {
    let p = Project::new(ITEMS);
    p.put(".claude/settings.json", SETTINGS);
    let before = p.all();
    let rules = p.root.join(".codex/rules");
    fs::create_dir_all(&rules).unwrap();
    let mode = |mode: u32| fs::set_permissions(&rules, std::os::unix::fs::PermissionsExt::from_mode(mode)).unwrap();
    mode(0o555);
    let out = p.gal(&["apply", "--for", "claude", "--for", "codex"], None);
    let why = String::from_utf8(out.stderr).unwrap();
    assert!(out.status.code() == Some(1) && why.contains("run gal apply again"), "{why}");
    assert!(p.read(".claude/settings.json").contains("Read(/secrets/**)"), "nothing was written before the fault, so this test shows nothing");
    mode(0o755);
    fs::remove_file(p.root.join(FILE)).unwrap();
    p.apply(&[]);
    p.put(FILE, ITEMS);
    assert_eq!(p.all(), before);
}

/// The proved rules say it: what can't be known refuses. So a control isn't dropped because its program is missing.
#[test]
fn a_control_that_cant_be_followed_refuses() {
    let p = Project::new("[[control]]\nprogram = \"gone\"\non = { effect = \"write\", target = \"*.sql\" }\ndecide = \"deny\"\n\n[end]\n");
    let said = p.apply(&[]);
    assert!(said.contains("it refuses, because there is no program gone"), "{said}");
    assert_eq!(p.does("claude", "Write", json!({ "file_path": "a.sql", "content": "x" })), "deny");
    assert_eq!(p.does("claude", "Write", json!({ "file_path": "a.py", "content": "x" })), "nothing");
}

#[test]
fn what_cant_be_read_changes_nothing() {
    for (name, text, says) in [
        (FILE, "[[guidance]]\nsay = \"x\"\n", "its last line has to be [end]"),
        (FILE, "[[control]]\non = { effect = \"read\" }\ndecide = \"no\"\n\n[end]\n", "decide needs allow, ask or deny"),
        (".claude/settings.json", "{\"permissions\": \n", ".claude/settings.json can't be read: line 2"),
        (".claude/settings.json", "{\"permissions\": []}\n", "in a shape that isn't expected"),
        (".codex/config.toml", "model = \n", ".codex/config.toml isn't TOML"),
        (".agents/applied.json", "<<<<<<< HEAD\n", "Bring back an older version"),
    ] {
        let p = Project::new(ITEMS);
        p.put(name, text);
        let why = p.refuses(&["apply", "--for", "claude", "--for", "codex"]);
        assert!(why.contains(says) && why.contains("Nothing was changed."), "{name}: {why}");
        // The scan says it first.
        let report: Value = serde_json::from_slice(&p.gal(&["scan", "--json"], None).stdout).unwrap();
        assert!(report["fixes"].to_string().contains(name), "{name}: {}", report["fixes"]);
    }
}

#[cfg(unix)]
#[test]
fn a_link_that_leads_out_of_the_project_isnt_followed() {
    let p = Project::new(ITEMS);
    let out = p.root.join("../elsewhere");
    fs::create_dir_all(&out).unwrap();
    std::os::unix::fs::symlink(&out, p.root.join(".claude")).unwrap();
    assert!(p.refuses(&["apply", "--for", "claude"]).contains("leads out of the project"));
    assert_eq!(fs::read_dir(out).unwrap().count(), 0);
}

#[test]
fn a_dry_run_writes_nothing_and_tells_what_doesnt_arrive() {
    let p = Project::new("[[control]]\non = { effect = \"send\" }\ndecide = \"ask\"\n\n[[control]]\non = { effect = \"read\", target = \"sekrets/*\" }\ndecide = \"deny\"\n\n[[control]]\njust = { effect = \"write\" }\nperform = \"gone\"\n\n[[guidance]]\nset = { effort = \"high\" }\n\n[[guidance]]\nevents = 3\nset = { effort = \"low\" }\n\n[end]\n");
    let before = p.all();
    let said = p.apply(&["--dry-run"]);
    assert_eq!(p.all(), before);
    for line in ["no action of Claude Code is called send", "no action of Codex is called send", "there is no program gone in .agents/programs", "a setting can't change during the work", "nothing here is called sekrets/*", "Would change"] {
        assert!(said.contains(line), "{line} is missing in\n{said}");
    }
}

#[test]
fn the_rules_that_claude_code_has_can_be_taken_over() {
    let p = Project::new("");
    fs::remove_file(p.root.join(FILE)).unwrap();
    p.put(".claude/settings.json", "{\"permissions\": {\"allow\": [\"Bash(ls:*)\"], \"deny\": [\"Read(./secrets/**)\", \"Read(**/*.env)\", \"Read(~/.ssh/**)\"], \"ask\": [\"Bash(git push:*)\", \"WebFetch(domain:example.org)\"]}}\n");
    let report: Value = serde_json::from_slice(&p.gal(&["scan", "--json", "--for", "codex"], None).stdout).unwrap();
    assert!(report["fixes"].to_string().contains("gal apply --import"), "{}", report["fixes"]);

    let said = p.apply(&["--import"]);
    assert!(said.contains("with 4 rules") && said.contains("deny Read(~/.ssh/**)"), "{said}");
    let file = p.read(FILE);
    for line in ["target = \"secrets/*\"", "target = \"*.env\"", "effect = \"run\", target = \"git push *\"", "effect = \"connect\", target = \"example.org\""] {
        assert!(file.contains(line), "{line} is missing in\n{file}");
    }
    assert!(!file.contains("allow") && file.ends_with("[end]\n"));
    assert!(p.read(".codex/rules/gal.rules").contains("[\"git\",\"push\"], decision = \"prompt\""));
    assert!(p.refuses(&["apply", "--import"]).contains("is there already"));
}

#[test]
fn the_scan_says_whether_the_agents_have_it() {
    let p = Project::new(ITEMS);
    let row = |p: &Project| {
        let report: Value = serde_json::from_slice(&p.gal(&["scan", "--json", "--for", "claude", "--for", "codex"], None).stdout).unwrap();
        let of = |v: &Value| v["arrives"].as_array().unwrap().iter().map(|r| r["name"].as_str().unwrap().to_string()).collect::<Vec<_>>();
        let first = report["arrives"][0].clone();
        assert_eq!(first["name"], FILE);
        (first["agents"]["claude-code"]["answer"].clone(), first["agents"]["openai-codex"]["answer"].clone(), report["fixes"].to_string().contains("gal apply"), of(&report))
    };
    let (claude, codex, told, names) = row(&p);
    assert_eq!((claude, codex, told), (json!("no"), json!("no"), true));
    p.apply(&[]);
    let after = row(&p);
    assert_eq!((after.0, after.1, after.2), (json!("yes"), json!("yes"), false));
    // What gal wrote itself is nothing that a person has to look after.
    assert_eq!(after.3.iter().filter(|n| !names.contains(n)).count(), 0, "{:?}", after.3);
    p.put(FILE, &ITEMS.replace("Use pnpm.", "Use yarn."));
    assert_eq!(row(&p).0, json!("no"));
}

#[test]
fn a_place_is_the_same_however_it_is_written() {
    // Without a list of what was applied, every item counts here, also those that the agent's settings could say.
    let p = Project::new(ITEMS);
    #[cfg(unix)]
    std::os::unix::fs::symlink("secrets", p.root.join("docs")).unwrap();
    let whole = p.root.join("secrets/k").display().to_string();
    for path in ["secrets/k", "./secrets/k", "test/../secrets/k", "secrets//k", &whole, "docs/k", "secrets/not-there-yet", "~/x"] {
        assert_eq!(p.does("claude", "Read", json!({ "file_path": path })), "deny", "{path}");
    }
    for path in ["secrets.txt", "test/a.py", "../other/secrets/k"] {
        assert_eq!(p.does("claude", "Read", json!({ "file_path": path })), "nothing", "{path}");
    }
    for command in ["cat secrets/k", "cat ./secrets/k|head", "head -5 'secrets/k'", "cd test; cat ../shop/secrets/k; cat secrets/k", "grep -r x secrets", "cat <secrets/k", "cat secrets/*"] {
        assert_eq!(p.does("codex", "Bash", run(command)), "deny", "{command}");
    }
    assert_eq!(p.does("codex", "Bash", run("echo hello")), "nothing");
    // The project from the home folder, and a file that comes after many others.
    let many = (0..300).map(|n| format!("f{n} ")).collect::<String>();
    for command in ["cat ~/../shop/secrets/k", "cat $HOME/../shop/secrets/k", "cat \"${HOME}/../shop/secrets/k\"", &format!("cat {many} secrets/k")] {
        assert_eq!(p.does("codex", "Bash", run(command)), "deny", "{}", &command[..command.len().min(60)]);
    }
    // Codex can't ask here, so a person has to do it.
    assert_eq!((p.does("claude", "Bash", run("git push origin")), p.does("codex", "Bash", run("git push origin"))), ("ask".into(), "deny".into()));
}

#[test]
fn a_program_starts_for_each_file_that_was_written() {
    let p = Project::new(ITEMS);
    let patch = "*** Begin Patch\n*** Add File: a.py\n+x\n*** Update File: b.txt\n+x\n*** Add File: c/d.py\n+x\n*** End Patch\n";
    assert_eq!(p.does("codex", "apply_patch", run(patch)), "nothing");
    assert_eq!(p.read("formatted"), "a.py\nc/d.py\n");
    p.does("claude", "Write", json!({ "file_path": "e.py", "content": "x" }));
    p.does("claude", "Write", json!({ "file_path": "f.txt", "content": "x" }));
    p.does("claude", "Bash", run("true"));
    assert_eq!(p.read("formatted"), "a.py\nc/d.py\ne.py\n");
}

#[test]
fn a_rule_on_what_was_just_written_sees_the_whole_patch() {
    let p = Project::new("[[control]]\njust = { effect = \"write\", target = \"*.sql\" }\non = { effect = \"run\" }\ndecide = \"deny\"\n\n[end]\n");
    let patch = "*** Begin Patch\n*** Add File: a.sql\n+x\n*** Add File: b.txt\n+x\n*** End Patch\n";
    p.does("codex", "apply_patch", run(patch));
    assert_eq!(p.does("codex", "Bash", run("make")), "deny");
}

/// A rule that doesn't say who acts is about the agent and its helpers.
#[test]
fn a_helper_follows_what_the_model_follows() {
    let p = Project::new("[[control]]\non = { effect = \"write\" }\nreplace = [\"draft\", \"final\"]\n\n[[guidance]]\njust = { effect = \"write\" }\nsay = \"Run the tests.\"\n\n[[control]]\non = { effect = \"run\" }\ndecide = \"deny\"\n\n[end]\n");
    let call = |moment: &str, tool: &str, input: Value| {
        let given = json!({ "hook_event_name": moment, "session_id": "one", "agent_id": "a1", "cwd": p.root, "tool_name": tool, "tool_input": input, "tool_response": "ok" });
        let out = p.gal(&["follow", "claude"], Some(&given));
        assert!(out.status.success(), "{}", String::from_utf8_lossy(&out.stderr));
        String::from_utf8(out.stdout).unwrap()
    };
    let file = json!({ "file_path": "a", "content": "a draft" });
    assert!(call("PreToolUse", "Write", file.clone()).contains("a final"));
    assert_eq!(call("PostToolUse", "Write", file).matches("Run the tests.").count(), 1);
    assert!(call("PreToolUse", "Bash", run("ls")).contains("\"deny\""));
}

/// The answer is there, and something that the program left running keeps the way open. The agent doesn't wait for that.
#[test]
fn a_program_that_leaves_something_running_doesnt_hold_the_agent() {
    let p = Project::new("[[control]]\non = { effect = \"write\" }\ndecide = { program = \"look\" }\n\n[end]\n");
    p.program("look", "sleep 100 & echo allow");
    let start = std::time::Instant::now();
    assert_eq!(p.does("claude", "Write", json!({ "file_path": "a", "content": "x" })), "nothing");
    assert!(start.elapsed().as_secs() < 60, "{:?}", start.elapsed());
}

#[test]
fn a_program_of_the_project_can_answer() {
    let p = Project::new("[[control]]\nprogram = \"is-it-friday\"\non = { effect = \"run\" }\ndecide = \"deny\"\n\n[[control]]\non = { effect = \"write\" }\ndecide = { program = \"look\" }\n\n[end]\n");
    let go = |p: &Project| (p.does("claude", "Bash", run("ls")), p.does("claude", "Write", json!({ "file_path": "a", "content": "x" })));
    assert_eq!(go(&p), ("deny".into(), "deny".into()), "a program that isn't there refuses");
    p.program("is-it-friday", "echo no");
    // It gets what happened and what is about to happen.
    p.program("look", "grep -q '\"event\":{\"by\":\"model\",\"effect\":\"write\",\"target\":\"a\"' && echo ask || echo allow");
    assert_eq!(go(&p), ("nothing".into(), "ask".into()));
    p.program("is-it-friday", "echo Yes");
    p.program("look", "echo allow");
    assert_eq!(go(&p), ("deny".into(), "nothing".into()));
    p.program("is-it-friday", "echo perhaps");
    p.program("look", "exit 1");
    assert_eq!(go(&p), ("deny".into(), "deny".into()));
}

#[test]
fn sessions_dont_mix_and_only_what_is_needed_is_kept() {
    let items = "[[control]]\nafter = { effect = \"read\", target = \"test/*\" }\non = { effect = \"connect\" }\ndecide = \"deny\"\n\n[end]\n";
    let p = Project::new(items);
    let word = |session: &str| p.follow("claude", session, "PreToolUse", "WebFetch", json!({ "url": "https://example.org/" })).unwrap()["hookSpecificOutput"]["permissionDecision"].clone();
    p.follow("claude", "one", "PostToolUse", "Read", json!({ "file_path": "test/a.py" })).unwrap();
    assert_eq!((word("one"), word("two")), (json!("deny"), Value::Null));
    let lists = p.root.join("../home/.local/state/gal/history");
    let kept = fs::read_to_string(lists.join("one.gal")).unwrap();
    // Also what was refused, and no result, because no item asks for one.
    assert_eq!(kept, "[[query]]\nby = \"model\"\neffect = \"read\"\ntarget = \"test/a.py\"\nallowed = true\n\n[[query]]\nby = \"model\"\neffect = \"connect\"\ntarget = \"example.org\"\nallowed = false\n\n");
    #[cfg(unix)]
    assert_eq!(std::os::unix::fs::PermissionsExt::mode(&fs::metadata(lists.join("one.gal")).unwrap().permissions()) & 0o777, 0o600);

    // A name of a session is no path, and rules that don't look back keep nothing.
    p.follow("claude", "../../x", "PostToolUse", "Read", json!({ "file_path": "test/a.py" })).unwrap();
    assert!(lists.join("x.gal").is_file());
    p.put(FILE, "[[control]]\non = { effect = \"read\", target = \"secrets/*\" }\ndecide = \"deny\"\n\n[end]\n");
    p.follow("claude", "three", "PostToolUse", "Read", json!({ "file_path": "test/a.py" })).unwrap();
    assert!(!lists.join("three.gal").exists());

    // A damaged list refuses. Otherwise what was read would be forgotten.
    p.put(FILE, items);
    fs::write(lists.join("one.gal"), "[[query]]\nby = ").unwrap();
    assert!(p.follow("claude", "one", "PreToolUse", "Bash", run("ls")).unwrap_err().contains("Start a new session"));
}

// What study 030 asks of the place where each part lies, with the real program.

const CUSTOMERS: &str = "[[control]]\nafter = { effect = \"read\", target = \"customers/*\" }\non = { effect = \"connect\" }\ndecide = \"deny\"\n\n";

impl Project {
    fn lists(&self) -> PathBuf {
        self.root.join("../home/.local/state/gal/history")
    }

    fn reads(&self, session: &str, file: &str) {
        self.follow("claude", session, "PostToolUse", "Read", json!({ "file_path": file })).unwrap();
    }

    fn connects(&self, session: &str) -> Value {
        self.follow("claude", session, "PreToolUse", "WebFetch", json!({ "url": "https://example.org/" })).unwrap()["hookSpecificOutput"]["permissionDecision"].clone()
    }
}

/// A step reads only what is new. What is kept for that can be lost or damaged, and nothing changes but the time.
#[test]
fn a_long_session_isnt_read_again_at_each_step() {
    let p = Project::new(&format!("{CUSTOMERS}[end]\n"));
    p.reads("one", "customers/a.csv");
    p.reads("one", "test/a.py");
    assert_eq!(p.connects("one"), "deny");
    let (list, state) = (p.lists().join("one.gal"), p.lists().join("one.state"));
    let text = fs::read_to_string(&list).unwrap();
    // The first step is made unreadable. Nobody looks at it any more.
    fs::write(&list, text.replacen("by", "xx", 1)).unwrap();
    assert_eq!(p.connects("one"), "deny");
    fs::remove_file(&state).unwrap();
    assert!(p.follow("claude", "one", "PreToolUse", "Bash", run("ls")).unwrap_err().contains("damaged"));
    for lost in ["", "{", "{\"of\":\"x\",\"upto\":9,\"states\":[]}"] {
        fs::write(&list, &text).unwrap();
        fs::write(&state, lost).unwrap();
        assert_eq!(p.connects("one"), "deny", "{lost}");
    }
    // A list that got shorter is read from its start.
    fs::write(&list, "").unwrap();
    assert_eq!(p.connects("one"), Value::Null);
}

#[test]
fn several_actions_at_once_are_all_kept() {
    let p = Project::new("[[control]]\nevents = 24\non = { effect = \"run\" }\ndecide = \"deny\"\n\n[end]\n");
    let word = |p: &Project| p.does("claude", "Bash", run("ls"));
    std::thread::scope(|all| (0..23).for_each(|n| drop(all.spawn({ let p = &p; move || p.reads("one", &format!("test/{n}.py")) }))));
    assert_eq!(word(&p), "nothing", "23 steps");
    p.reads("one", "test/23.py");
    assert_eq!(word(&p), "deny", "24 steps");
    let list = fs::read_to_string(p.lists().join("one.gal")).unwrap();
    assert!((0..24).all(|n| list.contains(&format!("\"test/{n}.py\""))), "{list}");
}

/// The rules change while a session runs. No step is lost, and the new rule knows what happened before it.
#[test]
fn a_new_rule_knows_what_happened_before_it() {
    let p = Project::new("[[control]]\nafter = { effect = \"write\" }\non = { effect = \"run\" }\ndecide = \"deny\"\n\n[end]\n");
    p.reads("one", "customers/a.csv");
    assert_eq!(p.connects("one"), Value::Null);
    p.put(FILE, &format!("{CUSTOMERS}[end]\n"));
    assert_eq!(p.connects("one"), "deny");
}

/// A session leaves nothing in the project, so a password in a command doesn't get into git, two people get no conflict, and a project that can't be written to works.
#[cfg(unix)]
#[test]
fn a_session_leaves_nothing_in_the_project() {
    let p = Project::new(&format!("{CUSTOMERS}[end]\n"));
    let (before, mode) = (p.all(), |m| for f in [&p.root, &p.root.join(".agents")] { fs::set_permissions(f, std::os::unix::fs::PermissionsExt::from_mode(m)).unwrap() });
    mode(0o555);
    p.reads("one", "customers/a.csv");
    p.follow("claude", "one", "PostToolUse", "Bash", run(&["curl -u bob", "hunter2 https://example.org"].join(":"))).unwrap();
    let word = p.connects("one");
    mode(0o755);
    assert_eq!(word, "deny");
    assert_eq!(p.all(), before);
    assert!(fs::read_to_string(p.lists().join("one.gal")).unwrap().contains("hunter2"));
}

/// The list can be taken to another computer, as a file of its own or inside the one file, and the work goes on with the same decisions.
#[test]
fn an_agent_can_be_handed_over_with_what_happened() {
    let rules = format!("{CUSTOMERS}[end]\n");
    let (one, two, three) = (Project::new(&rules), Project::new(&rules), Project::new(&rules));
    one.reads("one", "customers/a.csv");
    let list = fs::read_to_string(one.lists().join("one.gal")).unwrap();
    assert_eq!(two.connects("one"), Value::Null);
    fs::create_dir_all(two.lists()).unwrap();
    fs::write(two.lists().join("one.gal"), &list).unwrap();
    assert_eq!(two.connects("one"), "deny");

    three.put(FILE, &format!("{CUSTOMERS}{list}[end]\n"));
    assert_eq!(three.connects("new"), "deny");
    // A program of the project gets it too.
    three.put(FILE, &format!("{list}[[control]]\nprogram = \"look\"\non = {{ effect = \"connect\" }}\ndecide = \"deny\"\n\n[end]\n"));
    three.program("look", "grep -q '\"target\":\"customers/a.csv\".*test/a.py.*\"event\"' && echo yes || echo no");
    assert_eq!(three.connects("next"), Value::Null);
    three.reads("next", "test/a.py");
    assert_eq!(three.connects("next"), "deny");
}

#[test]
fn memory_comes_back_from_its_newest_end() {
    let p = Project::new("[[guidance]]\nsay = { program = \"memory\" }\n\n[end]\n");
    let start = |p: &Project| p.follow("claude", "one", "SessionStart", "", json!({})).unwrap()["hookSpecificOutput"]["additionalContext"].clone();
    assert_eq!(start(&p), Value::Null, "nothing is said when there is nothing to say");
    p.put("MEMORY.md", "The tests need the database.\n");
    assert_eq!(start(&p), json!("The tests need the database."));
    p.put("MEMORY.md", &(0..2000).map(|n| format!("note {n} é\n")).collect::<String>());
    let text = start(&p).as_str().unwrap().to_string();
    assert!(text.starts_with("(The older part of MEMORY.md is left out here.)\nnote ") && text.ends_with("note 1999 é") && text.chars().count() < 10_000);
}

#[test]
fn what_an_agent_didnt_say_refuses() {
    let p = Project::new(ITEMS);
    for given in [json!({}), json!({ "cwd": p.root }), json!({ "cwd": "/", "hook_event_name": "PreToolUse", "tool_name": "Read" })] {
        let mut given = given;
        given["hook_event_name"] = json!("PreToolUse");
        assert_eq!(p.gal(&["follow", "claude"], Some(&given)).status.code(), Some(2), "{given}");
    }
    assert_eq!(p.gal(&["follow", "claude"], None).status.code(), Some(2));
    assert_eq!(p.gal(&["follow"], Some(&json!({ "cwd": p.root }))).status.code(), Some(2));
}
