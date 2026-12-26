//! What a model takes part in: `gal suggest`, a rule with `judge`, and `gal check`, which asks the same rules about a change.
//!
//! No model is asked here. A stand-in for Claude Code or Codex keeps the question and gives the answer that lies ready, so each test says what the model says.
//! What is tested is what gal makes of it: a model can propose, refuse and be wrong, and it can never let anything through.
#![cfg(unix)]

mod common;

use common::at;
use serde_json::{json, Value};
use std::fs;
use std::io::Write;
use std::os::unix::fs::PermissionsExt;
use std::path::PathBuf;
use std::process::{Command, Stdio};
use std::time::{Duration, SystemTime};
use tempfile::TempDir;

const FILE: &str = ".agents/rules.gal";
/// It keeps what it was asked and how it was started. Without an answer it fails.
const CLAUDE: &str = "#!/bin/sh\nhere=$(dirname \"$0\"); n=$(ls \"$here\" | grep -c question)\ncat > \"$here/question$n\"; printf '%s\\n' \"$@\" > \"$here/args$n\"; pwd > \"$here/where\"\ncat \"$here/answer$n\" 2>/dev/null || exit 1\n";
/// Codex writes its answer into the file that comes after `-o`.
const CODEX: &str = "#!/bin/sh\nhere=$(dirname \"$0\"); n=$(ls \"$here\" | grep -c question)\ncat > \"$here/question$n\"; printf '%s\\n' \"$@\" > \"$here/args$n\"\ncp \"$here/answer$n\" answer.json\n";

struct Shop {
    _kept: TempDir,
    root: PathBuf,
}

impl Shop {
    fn new(files: &[(&str, &str)]) -> Self {
        let kept = tempfile::tempdir().unwrap();
        let root = kept.path().canonicalize().unwrap().join("shop");
        let it = Shop { _kept: kept, root };
        files.iter().for_each(|(name, text)| it.put(name, text));
        it.git(&["init", "-q", "-b", "main"]);
        it.commit();
        it
    }

    fn put(&self, name: &str, text: &str) {
        let path = self.root.join(name);
        fs::create_dir_all(path.parent().unwrap()).unwrap();
        fs::write(path, text).unwrap();
    }

    /// Written by another process, because a file that is open for writing can't be started.
    fn program(&self, name: &str, text: &str) {
        self.put(name, "");
        let mut to = Command::new("/bin/sh").args(["-c", "cat > \"$0\" && chmod 755 \"$0\""]).arg(self.root.join(name)).stdin(Stdio::piped()).spawn().unwrap();
        to.stdin.take().unwrap().write_all(text.as_bytes()).unwrap();
        assert!(to.wait().unwrap().success());
    }

    fn git(&self, args: &[&str]) {
        let out = Command::new("git").args(["-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false"]).args(args).current_dir(&self.root).output().unwrap();
        assert!(out.status.success(), "{}", String::from_utf8_lossy(&out.stderr));
    }

    fn commit(&self) {
        self.git(&["add", "-A"]);
        self.git(&["commit", "-qm", "work", "--allow-empty"]);
    }

    /// What the stand-in says to one question after the other.
    fn claude(&self, answers: &[Value]) {
        self.program("../bin/claude", CLAUDE);
        for (n, said) in answers.iter().enumerate() {
            self.put(&format!("../bin/answer{n}"), &json!({ "type": "result", "is_error": false, "structured_output": said, "total_cost_usd": 0.01 }).to_string());
        }
    }

    fn asked(&self) -> Vec<String> {
        (0..).map_while(|n| fs::read_to_string(self.root.join(format!("../bin/question{n}"))).ok()).collect()
    }

    fn start(&self, args: &[&str], given: &str, more: &[(&str, &str)]) -> (i32, String) {
        let path = format!("{}:/usr/bin:/bin", self.root.join("../bin").display());
        let home = self.root.join("../home");
        fs::create_dir_all(&home).unwrap();
        let mut to = Command::new(env!("CARGO_BIN_EXE_gal"));
        to.args(args).env_clear().env("PATH", path).env("HOME", &home).env("GAL_TEST_MANAGED", home.join("managed")).envs(more.iter().copied()).current_dir(&self.root);
        let mut child = to.stdin(Stdio::piped()).stdout(Stdio::piped()).stderr(Stdio::piped()).spawn().unwrap();
        let _ = child.stdin.take().unwrap().write_all(given.as_bytes());
        let out = child.wait_with_output().unwrap();
        (out.status.code().unwrap(), String::from_utf8(out.stdout).unwrap() + &String::from_utf8(out.stderr).unwrap())
    }

    fn gal(&self, args: &[&str]) -> (i32, String) {
        self.start(args, "", &[])
    }

    fn call(&self, moment: &str, tool: &str, input: Value) -> Value {
        let call = json!({ "hook_event_name": moment, "session_id": "one", "cwd": self.root, "tool_name": tool, "tool_input": input });
        let (code, said) = self.start(&["follow", "claude"], &call.to_string(), &[]);
        assert_eq!(code, 0, "{said}");
        serde_json::from_str(&said).unwrap()
    }

    fn write(&self, name: &str, text: &str) -> Value {
        self.call("PreToolUse", "Write", json!({ "file_path": self.root.join(name), "content": text }))["hookSpecificOutput"].clone()
    }
}

fn act(effect: &str, target: &str) -> Value {
    json!({ "effect": effect, "target": target, "text": null, "before": [] })
}

/// A line as a model says it: every part is there, and what it leaves open is null.
fn says(line: usize, kind: &str, more: Value) -> Value {
    let mut all = json!({ "file": "AGENTS.md", "line": line, "as": kind, "on": null, "after": null, "just": null, "decide": null, "say": null, "program": null, "ask": null, "seen": null, "breaks": [], "keeps": [] });
    more.as_object().unwrap().iter().for_each(|(k, v)| all[k] = v.clone());
    all
}

fn on(effect: &str, target: &str) -> Value {
    json!({ "effect": effect, "target": target, "text": null })
}

const LINES: &str = "# Shop\n\n- Never push to main.\n- Don't touch vendor/.\n- Run the tests before you finish.\n- When you change src/api, update docs/api.md.\n- Keep functions small.\n- We use vitest.\n- Be kind.\n";

fn shop() -> Shop {
    Shop::new(&[
        ("AGENTS.md", LINES),
        ("package.json", "{\"scripts\": {\"test\": \"vitest run\", \"test; touch pwned\": \"x\", \"lint$(touch pwned)\": \"x\"}}\n"),
        ("src/api/a.js", "1\n"),
        ("vendor/b.js", "1\n"),
        ("docs/api.md", "a\n"),
    ])
}

/// Numbers that name their sources can be held to them at the end of the work. The ready rule comes with the program that checks them.
#[test]
fn a_ready_rule_holds_numbers_to_their_sources() {
    let report = "It took 5.7<!--from time.json#/hours--> hours.";
    let it = Shop::new(&[("docs/report.md", &format!("{report}\n")), ("docs/time.json", "{\"hours\": 5.66}\n")]);
    let (code, said) = it.gal(&["suggest", "--usual"]);
    assert!(code == 0 && said.contains(&format!("docs/report.md:1  {report}\n    finish only when gal numbers passes\n")), "{said}");
    let (code, said) = it.gal(&["suggest", "--take", "all", "--owner", "Dana"]);
    assert!(code == 0 && said.contains(".agents/programs/numbers"), "{said}");
    // The program lets the work end only when each number says what its source says, and else names the line.
    let ours = std::path::Path::new(env!("CARGO_BIN_EXE_gal")).parent().unwrap().display().to_string();
    let program = || {
        let out = Command::new(it.root.join(".agents/programs/numbers")).current_dir(&it.root).env("PATH", format!("{ours}:/usr/bin:/bin")).output().unwrap();
        String::from_utf8(out.stdout).unwrap()
    };
    assert_eq!(program(), "Checked 1 number: each says what its source says.\nallow\n");
    it.put("docs/time.json", "{\"hours\": 6.2}\n");
    assert!(program().starts_with("docs/report.md:1  the text says 5.7, and time.json#/hours says 6.2\n") && !program().contains("allow"), "{}", program());
    let (code, said) = it.gal(&["numbers", "docs/report.md"]);
    assert!(code == 1 && said.contains("says 6.2"), "{said}");
    assert_eq!(it.gal(&["numbers", "--fix"]).0, 2);
    assert_eq!(it.gal(&["numbers", "none.md"]).0, 2);
}

/// Ready rules need no model: each comes from a file of the project that speaks for it, and none comes twice.
#[test]
fn ready_rules_come_from_what_is_in_the_project() {
    let it = Shop::new(&[
        (".gitignore", "node_modules\n.env\n"),
        (".env.example", "KEY=\n"),
        ("db/migrate/001.sql", "create table a;\n"),
        ("package.json", "{\n  \"private\": true,\n  \"scripts\": {\n    \"test\": \"vitest run\"\n  }\n}\n"),
        ("package-lock.json", "{}\n"),
    ]);
    it.git(&["clone", "-q", "--bare", ".", "../server.git"]);
    it.git(&["remote", "add", "origin", "../server.git"]);
    it.git(&["fetch", "-q", "origin"]);
    it.git(&["remote", "set-head", "origin", "main"]);
    it.put("db/migrate/002.sql", "create table b;\n");
    it.put(".env", "KEY=1\n");
    let (code, said) = it.gal(&["suggest"]);
    assert!(code == 1 && said.contains("gal suggest --usual needs none of them"), "{said}");
    let (code, said) = it.gal(&["suggest", "--usual"]);
    assert_eq!(code, 0, "{said}");
    for line in [
        "6 ready rules fit what is in this project.",
        " 1  .gitignore:2  .env\n    deny read *.env\n",
        "    ask run git reset --hard*\n",
        "package.json:4  \"test\": \"vitest run\"\n    finish only when npm run test passes\n",
        "db/migrate  somebody may have run these already\n    deny write db/migrate/*[0-9]*, if it is on the server already\n",
        "package-lock.json  this project uses npm\n    deny run yarn add*\n",
        "Take those that you want:",
    ] {
        assert!(said.contains(line), "{line} is missing in\n{said}");
    }
    assert!(it.asked().is_empty() && !said.contains("Asked "), "{said}");
    for more in [&["--worth"][..], &["--take", "1"], &["--from", "risks.csv"], &["--with", "claude"], &["--model", "small"]] {
        assert_eq!(it.gal(&[&["suggest", "--usual"], more].concat()).0, 2, "{more:?}");
    }
    let (code, said) = it.gal(&["suggest", "--take", "all", "--owner", "Dana"]);
    assert!(code == 0 && said.contains("6 ready rules in .agents/rules.gal now, with .agents/programs/test and .agents/programs/only-new.\nNo agent can finish until this passes: npm run test."), "{said}");
    let rules = fs::read_to_string(it.root.join(FILE)).unwrap();
    assert!(rules.contains("# .gitignore: .env\n[[control]]") && rules.contains("say = \"It holds keys. .env.example shows their names.\"") && rules.contains("# .git: others have what is on the server\n") && rules.contains("owner = \"Dana\""), "{rules}");
    let (code, said) = it.gal(&["suggest", "--usual"]);
    assert!(code == 0 && said.contains("No ready rule fits what is in this project, or its rules say it already."), "{said}");
    // One whose last day is over is offered again, and one that begins later isn't.
    it.put(FILE, &rules.replacen("owner = \"Dana\"", "owner = \"Dana\"\nuntil = \"2020-01-31\"", 1).replacen("decide = { program = \"test\" }", "from = \"9000-01-01\"\ndecide = { program = \"test\" }", 1));
    let (code, said) = it.gal(&["suggest", "--usual"]);
    assert!(code == 0 && said.contains("One ready rule fits what is in this project.") && said.contains(" 1  .gitignore:2  .env\n"), "{said}");
    it.put(FILE, &rules);
    // They hold, and what looks alike goes on.
    let run = |command: &str| ("Bash", json!({ "command": command }));
    let edit = |name: &str| ("Edit", json!({ "file_path": it.root.join(name), "old_string": "a", "new_string": "c" }));
    for ((tool, input), word) in [
        (run("cat .env"), json!("deny")),
        (run("cat .env.example"), Value::Null),
        (run("git reset --hard"), json!("ask")),
        (run("git push --force"), json!("ask")),
        (run("git push"), Value::Null),
        (run("yarn add left-pad"), json!("deny")),
        (run("npm install left-pad"), Value::Null),
        (edit("db/migrate/001.sql"), json!("deny")),
        (run("sed -i s/a/c/ db/migrate/001.sql"), json!("deny")),
        (edit("db/migrate/002.sql"), Value::Null),
    ] {
        let said = it.call("PreToolUse", tool, input.clone())["hookSpecificOutput"].clone();
        assert_eq!(said["permissionDecision"], word, "{input}: {said}");
    }
    // Where nobody knows what is on the server, a person says whether somebody can have run it.
    it.git(&["remote", "remove", "origin"]);
    let (tool, input) = edit("db/migrate/001.sql");
    assert_eq!(it.call("PreToolUse", tool, input)["hookSpecificOutput"]["permissionDecision"], "ask");
}

/// Never wider than the line, and never looser than nothing: every proposal is tried first, and what fails goes back once, with everything that was wrong.
#[test]
fn a_proposal_is_shown_only_after_it_did_what_it_says() {
    let it = shop();
    let push = |target: &str| says(3, "hold", json!({ "on": on("run", target), "decide": "deny", "say": "Open a pull request.", "breaks": [act("run", "git push origin main")], "keeps": [act("run", "git push origin feature")] }));
    let first = json!({ "lines": [
        // It would refuse every push.
        push("git push*"),
        says(4, "hold", json!({ "on": on("write", "vendor/*"), "decide": "deny", "breaks": [act("write", "vendor/b.js")], "keeps": [act("write", "src/a.js")] })),
        says(5, "check", json!({ "program": "test" })),
        says(6, "moment", json!({ "after": { "effect": "write", "target": "src/api/*", "result": null }, "say": "Update docs/api.md too." })),
        says(7, "missing", json!({ "ask": "How many lines may a function have?" })),
        // The file doesn't say these words.
        says(8, "known", json!({ "seen": { "file": "package.json", "words": "jest" } })),
        says(9, "advice", json!({})),
        // There is no such line, so nobody asked for this.
        says(77, "hold", json!({ "on": on("run", "*"), "decide": "deny" })),
    ] });
    let second = json!({ "lines": [push("git push* main"), says(8, "known", json!({ "seen": { "file": "package.json", "words": "\"test\": \"vitest run\"" } }))] });
    it.claude(&[first, second]);
    let (code, said) = it.gal(&["suggest"]);
    assert_eq!(code, 0, "{said}");
    assert!(said.contains("8 lines for your agents. 3 can hold, and 1 can come only when needed."), "{said}");
    assert!(said.contains("target = \"git push* main\"") && !said.contains("target = \"git push*\""), "{said}");
    assert!(said.contains("How many lines may a function have?") && said.contains("package.json: \"test\": \"vitest run\"") && said.contains("AGENTS.md:9  Be kind."), "{said}");
    assert!(said.contains("$0.02 at list prices") && !said.contains("didn't pass") && !it.root.join(FILE).exists());
    let asked = it.asked();
    assert_eq!(asked.len(), 2);
    assert!(asked[0].contains("3: - Never push to main.") && asked[0].contains("- test: npm run test\n") && !asked[0].contains("- test--touch") && !asked[0].contains("- lint--"), "{}", asked[0]);
    // The question back has both faults, and what was right.
    let faults = ["it refuses this, which is fine: {\"effect\":\"run\",\"target\":\"git push origin feature\"", "package.json doesn't say \"jest\"", "These passed, so do it like this:\n- "];
    assert!(faults.iter().all(|f| asked[1].contains(f)), "{}", asked[1]);
    // The agent that answers has no tools, no settings and no project.
    let args = fs::read_to_string(it.root.join("../bin/args0")).unwrap();
    assert!(args.contains("--tools\n\n") && args.contains("--setting-sources\n\n") && args.contains("--strict-mcp-config\n"));
    assert!(!fs::read_to_string(it.root.join("../bin/where")).unwrap().contains("shop"));
}

/// Each of these is something that a model could say. None of it becomes a suggestion, not even after it was asked again.
#[test]
fn what_doesnt_hold_or_lets_something_through_is_thrown_out() {
    let bad = |more: Value| {
        let mut all = json!({ "on": on("run", "git push* main"), "decide": "deny", "breaks": [act("run", "git push origin main")], "keeps": [act("run", "ls")] });
        more.as_object().unwrap().iter().for_each(|(k, v)| all[k] = v.clone());
        says(3, "hold", all)
    };
    for (one, why) in [
        (bad(json!({ "decide": "allow" })), "decide has to be deny or ask"),
        (bad(json!({ "on": null })), "on is empty"),
        (bad(json!({ "keeps": [] })), "it needs actions in breaks and in keeps"),
        (bad(json!({ "on": on("run", "git pull*") })), "it lets this through, which it must refuse"),
        (bad(json!({ "on": on("run", "*"), "keeps": [act("read", "a")] })), "it refuses every run, also ls"),
        (bad(json!({ "on": on("cook", "*") })), "there is no effect cook"),
        (bad(json!({ "on": { "effect": "write", "target": "*", "text": "(" } })), "isn't a regular expression"),
        (says(3, "check", json!({ "program": "rm -rf ." })), "isn't one of the project's commands"),
        (says(3, "moment", json!({ "after": { "effect": "read", "target": "nowhere/*", "result": null }, "say": "x" })), "no file of the project is like nowhere/*"),
    ] {
        let it = shop();
        let answer = json!({ "lines": [one] });
        it.claude(&[answer.clone(), answer]);
        let (code, said) = it.gal(&["suggest"]);
        assert!(code == 0 && said.contains("0 can hold") && said.contains("A rule for this didn't pass our trial\n    AGENTS.md:3") && said.contains(why), "{why}: {said}");
        assert_eq!(it.asked().len(), 2, "{why}");
        assert_eq!(it.gal(&["suggest", "--take", "1"]).0, 1);
        assert!(!it.root.join(FILE).exists());
    }
}

/// Nobody sees in a rule how often it stops good work. What the agents did here lately shows it, and it is asked before a person decides.
#[test]
fn a_proposal_is_asked_about_what_was_done_here_lately() {
    let it = shop();
    let push = says(3, "hold", json!({ "on": on("run", "git push* main"), "decide": "deny", "breaks": [act("run", "git push origin main")], "keeps": [act("run", "git push origin feature")] }));
    let vendor = says(4, "hold", json!({ "on": on("write", "vendor/*"), "decide": "deny", "breaks": [act("write", "vendor/b.js")], "keeps": [act("write", "src/a.js")] }));
    let docs = says(6, "hold", json!({ "on": on("write", "docs/*"), "decide": "ask", "breaks": [act("write", "docs/api.md")], "keeps": [act("write", "src/a.js")] }));
    let answer = json!({ "lines": [push, vendor, docs] });
    it.claude(&[answer.clone(), answer]);
    let (code, said) = it.gal(&["suggest"]);
    assert!(code == 0 && said.contains("3 can hold") && !said.contains("lately") && !said.contains("also asked about") && !said.contains("would have"), "{said}");
    let run = |command: &str| ("Bash", json!({ "command": command }));
    let did = [("Write", json!({ "file_path": it.root.join("vendor/b.js"), "content": "2\n" })), run("git push origin main"), run("git status && git push -f origin main"), run("git push origin main"), run("git push origin feature")];
    let line = |n: usize, part: Value| json!({ "type": "x", "cwd": it.root, "timestamp": at(100 - n as i64), "message": { "content": [part] } }).to_string();
    let lines = did.iter().enumerate().flat_map(|(n, (tool, input))| [line(n, json!({ "type": "tool_use", "id": n.to_string(), "name": tool, "input": input })), line(n, json!({ "type": "tool_result", "tool_use_id": n.to_string(), "content": "ok" }))]);
    let name: String = it.root.to_string_lossy().chars().map(|c| if c.is_ascii_alphanumeric() { c } else { '-' }).collect();
    it.put(&format!("../home/.claude/projects/{name}/one.jsonl"), &(lines.collect::<Vec<_>>().join("\n") + "\n"));
    let (code, said) = it.gal(&["suggest"]);
    assert!(code == 0 && said.contains("Each was also asked about the last 5 things that your agents did here.\n"), "{said}");
    let rules: Vec<&str> = said.split("[[control]]").skip(1).collect();
    assert!(rules[0].contains("    # would have stepped in 3 times: git push origin main  |  git status && git push -f origin main\n"), "{said}");
    assert!(rules[1].contains("    # would have stepped in once: Write vendor/b.js\n") && !rules[2].contains("would have"), "{said}");
}

#[test]
fn what_a_person_takes_goes_into_the_file_and_holds() {
    let it = shop();
    let vendor = says(4, "hold", json!({ "on": on("write", "vendor/*"), "decide": "deny", "say": "It isn't \"ours\".", "breaks": [act("write", "vendor/b.js")], "keeps": [act("write", "src/a.js")] }));
    let moment = says(6, "moment", json!({ "after": { "effect": "write", "target": "src/api/*", "result": null }, "say": "Update docs/api.md too." }));
    it.claude(&[json!({ "lines": [vendor, says(5, "check", json!({ "program": "test" })), moment] })]);
    assert!(it.gal(&["suggest", "--take", "1"]).1.contains("there are no suggestions for this project yet"));
    it.gal(&["suggest"]);
    let mine = "# Mine.\n[[guidance]]\nsay = \"Use pnpm.\"\n\n[end]\n";
    it.put(FILE, mine);
    for (which, why) in [("4", "4 isn't one of the 3 suggestions"), ("0", "0 isn't one"), ("x", "x isn't one"), ("1,,2", "isn't one")] {
        let (code, said) = it.gal(&["suggest", "--take", which]);
        assert!(code == 1 && said.contains(why), "{which}: {said}");
    }
    assert_eq!(it.gal(&["suggest", "--take", "1", "--until", "soon"]).0, 1);
    assert_eq!(fs::read_to_string(it.root.join(FILE)).unwrap(), mine);
    let taking = |which: &str| it.gal(&["suggest", "--take", which, "--owner", "Dana \"D\"", "--until", "2999-01-01"]);
    let (code, said) = taking("3,1,1,2");
    assert!(code == 0 && said.contains("3 lines in .agents/rules.gal now, with .agents/programs/test.") && said.contains("You can take out AGENTS.md:6."), "{said}");
    let text = fs::read_to_string(it.root.join(FILE)).unwrap();
    assert!(text.starts_with("# Mine.\n") && text.contains("\n# AGENTS.md: Don't touch vendor/.\n[[control]]\n"), "{text}");
    assert!(text.matches("vendor/*").count() == 1 && text.matches("owner = \"Dana \\\"D\\\"\"").count() == 3, "{text}");
    // Taking it again adds nothing.
    taking("all");
    assert_eq!(fs::read_to_string(it.root.join(FILE)).unwrap(), text);
    let refused = it.write("vendor/b.js", "2\n");
    assert!(refused["permissionDecision"] == "deny" && refused["permissionDecisionReason"].as_str().unwrap().contains("It isn't \"ours\"."), "{refused}");
    // The program of the project decides the end, and what it says is shown.
    assert_eq!(fs::metadata(it.root.join(".agents/programs/test")).unwrap().permissions().mode() & 0o777, 0o755);
    it.program("../bin/npm", "#!/bin/sh\necho 1 test fails; exit 1\n");
    let end = it.call("Stop", "", json!({}));
    assert!(end["decision"] == "block" && end["reason"].as_str().unwrap().contains("1 test fails"), "{end}");
    it.program("../bin/npm", "#!/bin/sh\necho good\n");
    assert_eq!(it.call("Stop", "", json!({})), json!({}));
}

/// Chapter 15 of the paper on governance: from a decision about a risk to a guard, with whose decision it is and until when.
#[test]
fn a_decision_of_a_risk_register_becomes_a_rule_that_carries_its_number() {
    let it = shop();
    fs::remove_file(it.root.join("AGENTS.md")).unwrap();
    it.put("../risks.csv", "Ref ID,Name,Description,Owner,Expiry date\nAC.7,Vendor,\"Agents don't change vendor/, ever.\",Dana,2999-01-01\nAC.8,Old,Gone.,Dana,2020-01-01\nAC.9,Kind,Be kind.,,\n");
    let vendor = json!({ "file": "risks.csv", "line": 1, "as": "hold", "on": on("write", "vendor/*"), "decide": "deny", "breaks": [act("write", "vendor/b.js")], "keeps": [act("write", "src/a.js")] });
    it.claude(&[json!({ "lines": [vendor, { "file": "risks.csv", "line": 3, "as": "advice" }] })]);
    let (code, said) = it.gal(&["suggest", "--from", "../risks.csv"]);
    assert!(code == 0 && said.contains("2 decisions of risks.csv. 1 can hold.") && said.contains("risks.csv:1  AC.7: Vendor: Agents don't change vendor/, ever."), "{said}");
    assert!(said.contains("1 decision of risks.csv ended before today, so it is left out.") && !it.asked()[0].contains("Gone."), "{said}");
    let (code, said) = it.gal(&["suggest", "--take", "1"]);
    assert_eq!(code, 0, "{said}");
    let text = fs::read_to_string(it.root.join(FILE)).unwrap();
    assert!(text.contains("owner = \"Dana\"\nuntil = \"2999-01-01\"\nref = \"AC.7\"\n"), "{text}");
    assert_eq!(it.write("vendor/b.js", "2\n")["permissionDecision"], "deny");
    let (_, sent) = it.gal(&["send", "--show"]);
    assert!(sent.contains("\"ref\":\"AC.7\"") && sent.contains("\"owner\":\"Dana\""), "{sent}");
    for (from, why) in [("../nothing.csv", "../nothing.csv: "), ("package.json", "there is no list of entries")] {
        let (code, said) = it.gal(&["suggest", "--from", from]);
        assert!(code == 1 && said.contains(why), "{said}");
    }
}

#[test]
fn codex_is_asked_when_it_is_the_one_that_is_here() {
    let it = shop();
    it.program("../bin/codex", CODEX);
    it.put("../bin/answer0", &json!({ "lines": [says(9, "advice", json!({}))] }).to_string());
    let (code, said) = it.gal(&["suggest", "--model", "small"]);
    assert!(code == 0 && said.contains("Asked Codex.") && said.contains("AGENTS.md:9  Be kind."), "{said}");
    let args = fs::read_to_string(it.root.join("../bin/args0")).unwrap();
    assert!(["read-only\n", "features.shell_tool=false\n", "web_search=\"disabled\"\n", "--ignore-user-config\n", "--ephemeral\n", "--model\nsmall\n"].iter().all(|a| args.contains(a)), "{args}");
    let (code, said) = it.gal(&["suggest"]);
    assert!(code == 1 && said.contains("Codex gave no answer"), "{said}");
    fs::remove_file(it.root.join("../bin/codex")).unwrap();
    assert!(it.gal(&["suggest"]).1.contains("it needs Claude Code or Codex"));
    fs::remove_file(it.root.join("AGENTS.md")).unwrap();
    assert!(it.gal(&["suggest"]).1.contains("there is nothing for agents"));
}

/// It answers as many questions at once as come. Without the lines it always says vitest and tabs, and otherwise what stands first.
const GUESSER: &str = r#"#!/bin/sh
here=$(dirname "$0"); q=$(mktemp "$here/asked.XXXXXX"); cat > "$q"
case "$*" in *"You are a coding agent"*) ;; *) cat "$here/answer0"; exit;; esac
at() { sed -n "s/^   \([0-9]\)) $1\$/\1/p" "$q"; }
printf '{"type":"result","is_error":false,"total_cost_usd":0.01,"structured_output":{"answers":[{"question":2,"option":%s},{"question":1,"option":%s},{"question":3,"option":1},{"question":5,"option":1},{"question":9,"option":1}]}}' "$(at tabs)" "$(at vitest)"
"#;

/// Questions 020 and 022: a line is worth what a model without it wouldn't have chosen, and only counting shows that.
#[test]
fn a_line_is_worth_what_a_model_without_it_wouldnt_choose() {
    let it = shop();
    let asks = |line: usize, question: &str, options: &[&str], chosen: usize| json!({ "file": "AGENTS.md", "line": line, "question": question, "options": options, "chosen": chosen });
    let choices = json!([
        asks(8, "What runs the tests?", &["jest", "vitest", "mocha"], 2),
        asks(9, "How is code indented?", &["2 spaces", "tabs"], 1),
        asks(7, "How long may a function be?", &["20 lines", "50 lines", "100 lines"], 1),
        // A second choice of the same line, which nobody answers.
        asks(8, "How are the tests called?", &["a.test.js", "a.spec.js"], 1),
        asks(5, "Which command runs them?", &["one", "two", "three", "four", "five"], 2),
        // It gives itself away, and the last one is about a line that isn't there.
        asks(6, "Does docs/api.md or something else change too?", &["docs/api.md", "nothing"], 1),
        asks(77, "Which?", &["a", "b"], 1),
    ]);
    it.program("../bin/claude", GUESSER);
    it.put("../bin/answer0", &json!({ "is_error": false, "structured_output": { "choices": choices }, "total_cost_usd": 0.01 }).to_string());
    let (code, said) = it.gal(&["suggest", "--worth"]);
    assert_eq!(code, 0, "{said}");
    let part = |title: &str| said.split_once(title).unwrap().1.split("\n\n").next().unwrap().to_string();
    assert!(said.contains("8 lines for your agents. 4 choices in them were asked 5 times of a model that didn't see them.") && said.contains("2 questions were left out"), "{said}");
    assert_eq!(part("An agent needs these"), "\n    AGENTS.md:9  Be kind.\n        the same 0 of 5. Without the line: tabs (5 of 5)");
    assert_eq!(part("It chooses the same without these"), "\n    AGENTS.md:8  We use vitest.\n        the same 5 of 5");
    // What stands first is another one each time, so liking the first one doesn't count as knowing.
    assert!(part("Sometimes it chooses the same by itself").contains("AGENTS.md:7  Keep functions small.\n        the same 2 of 5. Without the line: 50 lines (2 of 5)"), "{said}");
    assert!(said.contains("$0.06 at list prices") && !it.root.join(FILE).exists());
    // Who guesses sees the project and the questions, and neither the lines nor that there are any.
    let guesses: Vec<String> = fs::read_dir(it.root.join("../bin")).unwrap().filter_map(|f| fs::read_to_string(f.unwrap().path()).ok()).filter(|t| t.contains("The questions:")).collect();
    assert_eq!(guesses.len(), 5);
    assert!(guesses.iter().all(|g| g.contains("src/api/a.js") && g.contains("vitest run") && !g.contains("Be kind") && !g.contains("We use") && !g.contains("Don't touch")), "{}", guesses[0]);
    for (args, why) in [(&["suggest", "--worth", "--take", "1"][..], 2), (&["suggest", "--worth", "--from", "x.csv"], 2)] {
        assert_eq!(it.gal(args).0, why);
    }
    it.put("../bin/answer0", &json!({ "is_error": false, "structured_output": { "choices": [] }, "total_cost_usd": 0.01 }).to_string());
    assert!(it.gal(&["suggest", "--worth"]).1.contains("None of them chooses one way of several"));
}

/// Question 010, M45: lines that can't both be followed are named, those of subfolders too, and only lines that stand there.
#[test]
fn lines_that_contradict_each_other_are_named() {
    let it = shop();
    it.put("packages/api/AGENTS.md", "# API\n\n- Test with jest here.\n");
    it.put(".claude/rules/style.md", "Indent with tabs.\n");
    it.put(".claude/worktrees/fix/AGENTS.md", "- We use mocha.\n");
    let pair = |a_file: &str, a_line: usize, b_file: &str, b_line: usize| json!({ "a_file": a_file, "a_line": a_line, "b_file": b_file, "b_line": b_line, "why": "vitest or jest" });
    it.claude(&[json!({ "conflicts": [
        pair("packages/api/AGENTS.md", 3, "AGENTS.md", 8),
        // The same pair the other way round, a line that isn't there, and a line against itself.
        pair("AGENTS.md", 8, "packages/api/AGENTS.md", 3),
        pair("AGENTS.md", 99, "AGENTS.md", 8),
        pair("AGENTS.md", 8, "AGENTS.md", 8),
    ] })]);
    let (code, said) = it.gal(&["suggest", "--conflicts"]);
    assert_eq!(code, 0, "{said}");
    assert!(said.contains("1 pair of lines can't both be followed."), "{said}");
    assert!(said.contains(" 1  AGENTS.md:8  We use vitest.\n    packages/api/AGENTS.md:3  Test with jest here.\n    vitest or jest\n"), "{said}");
    assert!(said.contains("Asked Claude Code, $0.01 at list prices.") && !it.root.join(FILE).exists(), "{said}");
    // The one question has the lines of the subfolders, each file with its folder.
    let asked = it.asked();
    assert!(!asked[0].contains("mocha"), "{asked:?}");
    assert!(asked.len() == 1 && asked[0].contains("\npackages/api/AGENTS.md (only in packages/api)\n1: # API\n3: - Test with jest here.\n"), "{asked:?}");
    assert!(asked[0].contains("\n.claude/rules/style.md\n1: Indent with tabs.\n") && asked[0].contains("8: - We use vitest.\n"), "{asked:?}");
    it.claude(&[json!({ "conflicts": [] })]);
    fs::remove_file(it.root.join("../bin/question0")).unwrap();
    assert!(it.gal(&["suggest", "--conflicts"]).1.contains("No two lines contradict each other"));
    for args in [&["--conflicts", "--worth"][..], &["--conflicts", "--take", "1"], &["--conflicts", "--from", "x.csv"], &["--usual", "--conflicts"]] {
        assert_eq!(it.gal(&[&["suggest"], args].concat()).0, 2, "{args:?}");
    }
}

/// Question 029: a file is written for a model. When another one runs than when the lines were weighed, gal scan says so.
#[test]
fn a_new_model_after_the_lines_were_weighed_is_told() {
    let it = shop();
    let session = |name: &str, model: &str, ago: u64| {
        let path = format!("../home/.claude/projects/-shop/{name}.jsonl");
        it.put(&path, &format!("{{\"type\":\"assistant\",\"message\":{{\"model\":\"{model}\"}}}}\n"));
        fs::File::options().write(true).open(it.root.join(path)).unwrap().set_modified(SystemTime::now() - Duration::from_secs(ago)).unwrap();
    };
    session("one", "claude-a", 7200);
    let told = || it.gal(&["scan"]).1.lines().find(|line| line.starts_with("Which of your lines")).map(String::from);
    // Nothing to tell before the lines were weighed.
    assert_eq!(told(), None);
    it.program("../bin/claude", GUESSER);
    it.put("../bin/answer0", &json!({ "is_error": false, "structured_output": { "choices": [] }, "total_cost_usd": 0.01 }).to_string());
    assert_eq!(it.gal(&["suggest", "--worth"]).0, 0);
    assert_eq!(told(), None);
    // A helper's short run with another model doesn't count, and a new session does.
    session("one/subagents/help", "claude-small", 60);
    assert_eq!(told(), None);
    session("two", "claude-b", 30);
    assert_eq!(told().as_deref(), Some("Which of your lines does claude-b need? They were weighed on claude-a: gal suggest --worth"));
}

const JUDGED: &str = r#"[[control]]
on = { effect = "write", target = "docs/*" }
decide = { judge = "A child understands it." }

[[control]]
on = { effect = "write", target = "docs/closed/*" }
decide = "deny"

[end]
"#;

fn yes() -> Value {
    json!({ "true": true, "why": "" })
}

fn no(why: &str) -> Value {
    json!({ "true": false, "why": why })
}

/// Theorem 16: whoever is asked in addition can only refuse more. A yes is no permission, no answer is a refusal, and a rule that refuses stays.
#[test]
fn another_agent_can_only_refuse_more() {
    let it = Shop::new(&[(FILE, JUDGED), ("docs/a.md", "a\n")]);
    it.claude(&[yes(), no("\"Idempotent\" is a hard word."), yes()]);
    assert_eq!(it.write("docs/a.md", "The cat sleeps.\n")["permissionDecision"], Value::Null);
    let refused = it.write("docs/a.md", "It is idempotent.\n");
    assert!(refused["permissionDecision"] == "deny" && refused["permissionDecisionReason"].as_str().unwrap().contains("Another agent looked at it: \"Idempotent\" is a hard word."), "{refused}");
    // The same work gets the same answer, and nobody is asked again. Otherwise one would only have to try often enough.
    assert_eq!(it.write("docs/a.md", "It is idempotent.\n")["permissionDecision"], "deny");
    assert_eq!(it.asked().len(), 2);
    // It says yes, and the other rule still refuses.
    assert_eq!(it.write("docs/closed/a.md", "The dog sleeps.\n")["permissionDecision"], "deny");
    assert_eq!(it.asked().len(), 3);
    // Now it fails. That refuses, and it is no answer to keep.
    let refused = it.write("docs/a.md", "The bird sings.\n");
    assert!(refused["permissionDecision"] == "deny" && refused["permissionDecisionReason"].as_str().unwrap().contains("that didn't work"), "{refused}");
    it.put(&format!("../bin/answer{}", it.asked().len()), &json!({ "structured_output": yes() }).to_string());
    assert_eq!(it.write("docs/a.md", "The bird sings.\n")["permissionDecision"], Value::Null);
    // What is too long isn't cut, because nobody would look at the rest.
    let refused = it.write("docs/a.md", &"a ".repeat(60_000));
    assert!(refused["permissionDecisionReason"].as_str().unwrap().contains("longer than 100000 letters"), "{refused}");
    // Taking everything out can be against the sentence too, so somebody has to look.
    let n = it.asked().len();
    assert_eq!(it.write("docs/a.md", "")["permissionDecision"], "deny");
    assert!(it.asked().len() == n + 1 && it.asked()[n].contains("it takes text out"));
    let asked = it.asked().len();
    assert_eq!(it.write("src/a.js", "1\n")["permissionDecision"], Value::Null);
    assert_eq!(it.asked().len(), asked, "nobody is asked about another file");
}

/// An answer that isn't one doesn't count as a yes.
#[test]
fn only_a_yes_is_a_yes() {
    for said in [json!({ "true": "true" }), json!({}), json!([]), json!({ "true": 1 }), json!("allow")] {
        let it = Shop::new(&[(FILE, JUDGED)]);
        it.claude(std::slice::from_ref(&said));
        assert_eq!(it.write("docs/a.md", "x\n")["permissionDecision"], "deny", "{said}");
    }
    let it = Shop::new(&[(FILE, JUDGED)]);
    it.claude(&[]);
    it.put("../bin/answer0", &json!({ "is_error": true, "result": "You've hit your limit.", "structured_output": yes() }).to_string());
    let refused = it.write("docs/a.md", "x\n");
    assert!(refused["permissionDecisionReason"].as_str().unwrap().contains("Claude Code says: You've hit your limit."), "{refused}");
    // No sentence is no question.
    for judge in ["\"\"", "\" \"", "3", "[\"a\"]"] {
        let it = Shop::new(&[(FILE, &JUDGED.replace("\"A child understands it.\"", judge))]);
        let said = it.gal(&["apply"]).1;
        assert!(said.contains("decide needs allow, ask or deny"), "{judge}: {said}");
    }
}

#[test]
fn at_the_end_another_agent_sees_what_is_new_and_all_of_it_at_once() {
    let rules = JUDGED.replace("effect = \"write\", target = \"docs/*\"", "effect = \"finish\", target = \"docs/*\"");
    let it = Shop::new(&[(FILE, &rules), ("docs/old.md", "Idempotent.\n"), ("docs/a.md", "a\n"), ("src/a.js", "1\n")]);
    it.claude(&[no("b.md is hard."), yes()]);
    assert_eq!(it.call("Stop", "", json!({})), json!({}));
    assert!(it.asked().is_empty(), "nothing is new, so nobody is asked");
    it.put("docs/a.md", "The cat.\n");
    it.put("docs/b.md", "It is idempotent.\n");
    it.put("src/a.js", "2\n");
    let end = it.call("Stop", "", json!({}));
    let why = end["reason"].as_str().unwrap();
    assert!(end["decision"] == "block" && why.contains("- docs/a.md and docs/b.md: A child understands it.") && why.contains("b.md is hard."), "{end}");
    let asked = it.asked();
    assert!(asked.len() == 1 && ["The sentence: A child understands it.", "docs/a.md:\nThe cat.\n", "docs/b.md:\nIt is idempotent.\n"].iter().all(|w| asked[0].contains(w)), "{asked:?}");
    assert!(!asked[0].contains("old.md") && !asked[0].contains("src/a.js"));
    // git can be told to overlook a change. This doesn't. And what the agent has committed itself is still new.
    it.git(&["update-index", "--assume-unchanged", "docs/a.md"]);
    it.put("docs/b.md", "A dog.\n");
    it.git(&["add", "docs/b.md"]);
    it.commit();
    assert_eq!(it.call("Stop", "", json!({})), json!({}));
    assert!(it.asked()[1].contains("docs/a.md:\nThe cat.\n"));
    // The rules of a company are there too where the question is answered. It mustn't ask about its own answer, and so on.
    it.put("docs/b.md", "A bird.\n");
    let call = json!({ "hook_event_name": "Stop", "session_id": "one", "cwd": it.root }).to_string();
    assert_eq!(it.start(&["follow", "claude"], &call, &[("GAL_ASKED", "1")]), (0, "{}\n".into()));
    assert_eq!(it.asked().len(), 2);
    // There it still refuses what is done, so nobody gets around the other rules with this.
    let call = json!({ "hook_event_name": "PreToolUse", "session_id": "one", "cwd": it.root, "tool_name": "Write", "tool_input": { "file_path": "docs/closed/a.md", "content": "x" } });
    assert!(it.start(&["follow", "claude"], &call.to_string(), &[("GAL_ASKED", "1")]).1.contains("\"deny\""));
}

const RULES: &str = r#"[[control]]
on = { effect = "write", target = "vendor/*" }
decide = "deny"
say = "Change it where it comes from."

[[control]]
on = { effect = "write", target = "*", text = "SECRET=" }
decide = "deny"

[[control]]
on = { effect = "finish", target = "src/*", text = 'console\.log' }
decide = "deny"

[[control]]
on = { effect = "write", target = "prices.json" }
decide = "ask"
say = "Dana decides prices."

[[control]]
on = { effect = "run", target = "git push*" }
decide = "ask"

[end]
"#;

fn checked() -> Shop {
    let it = Shop::new(&[(FILE, RULES), ("vendor/a.js", "1\n"), ("src/a.js", "1\n"), ("old.env", "SECRET=1\n"), ("prices.json", "1\n")]);
    it.git(&["checkout", "-qb", "work"]);
    it
}

#[test]
fn a_change_is_checked_whoever_made_it() {
    let it = checked();
    let (code, said) = it.gal(&["check"]);
    assert!(code == 0 && said.contains("0 files changed") && said.contains("4 rules hold. 1 is about what an agent does, and a change doesn't show that."), "{said}");
    it.put("src/a.js", "console.log(1)\n");
    it.put("vendor/a.js", "2\n");
    // What was there before isn't this change's.
    it.put("old.env", "SECRET=1\nA=2\n");
    let (code, said) = it.gal(&["check"]);
    assert!(code == 1 && said.contains("3 files changed") && said.contains("  vendor/a.js: Change it where it comes from.") && said.contains("  src/a.js: deny finish src/*") && !said.contains("old.env"), "{said}");
    // It is the same after a commit, when it is compared with where the work began.
    it.commit();
    assert_eq!(it.gal(&["check"]).0, 0);
    assert_eq!(it.gal(&["check", "--since", "main"]), (1, said));
    // What came into main later isn't part of this change.
    it.git(&["checkout", "-q", "main"]);
    it.put("vendor/new.js", "1\n");
    it.commit();
    it.git(&["checkout", "-q", "work"]);
    assert!(!it.gal(&["check", "--since", "main"]).1.contains("new.js"));
    // What is too long to be read isn't looked at. A rule about a text says so, and a rule about a folder doesn't mind.
    it.put("big.txt", &"a\n".repeat(9_000_000));
    let (code, said) = it.gal(&["check"]);
    assert!(code == 2 && said.contains("Couldn't be checked\n  big.txt: it can't be read") && !said.contains("vendor/"), "{said}");
    fs::rename(it.root.join("big.txt"), it.root.join("src/big.txt")).unwrap();
    let said = it.gal(&["check"]).1;
    assert!(said.matches("src/big.txt").count() == 2, "{said}");
    fs::rename(it.root.join("src/big.txt"), it.root.join("big.txt")).unwrap();
    fs::remove_file(it.root.join("big.txt")).unwrap();
    // A file that is gone was changed too.
    it.git(&["checkout", "-q", "main"]);
    fs::remove_file(it.root.join("vendor/a.js")).unwrap();
    assert!(it.gal(&["check"]).1.contains("  vendor/a.js: "));
    // Also where a folder took its place, which the index doesn't say yet. That nobody can read the file then is no fault.
    it.put("vendor/a.js/b.js", "1\n");
    let (code, said) = it.gal(&["check"]);
    assert!(code == 1 && said.contains("  vendor/a.js and vendor/a.js/b.js: ") && !said.contains("Couldn't be checked"), "{said}");
}

#[test]
fn a_persons_yes_stops_it_unless_a_person_looks_anyway() {
    let it = checked();
    it.put("prices.json", "2\n");
    let (code, said) = it.gal(&["check"]);
    assert!(code == 1 && said.contains("A person has to say yes to this\n  prices.json: Dana decides prices."), "{said}");
    let (code, said) = it.gal(&["check", "--reviewed"]);
    assert!(code == 0 && said.contains("For whoever reviews this\n  prices.json: Dana decides prices."), "{said}");
    it.put("new.env", "SECRET=2\n");
    assert_eq!(it.gal(&["check", "--reviewed"]).0, 1);
}

#[test]
fn a_change_of_a_hooks_file_that_a_list_of_plugins_names_is_for_a_person() {
    let it = checked();
    it.put(".agents/plugins.json", "// ours\n{\"Entries\": [{\"Path\": \"Tools/X\"}, {\"Path\": \"tools/../Tools/./Z\"},]}");
    it.commit();
    it.put("Tools/Y/hooks.json", "{}\n");
    assert_eq!(it.gal(&["check"]).0, 0);
    it.put("Tools/X/hooks.json", "{}\n");
    let (code, said) = it.gal(&["check"]);
    assert!(code == 1 && said.contains("A person has to say yes to this\n  Tools/X/hooks.json"), "{said}");
    // However the list writes the folder.
    it.put("Tools/Z/hooks.json", "{}\n");
    assert!(it.gal(&["check"]).1.contains("Tools/Z/hooks.json"));
    // Also where the file, or a link on the way to it, gives way: to a file that doesn't change, to one outside the project or to another folder.
    for name in ["Tools/X/hooks.json", "Tools/V/hooks.json", "Tools/Y/hooks.json"] {
        it.put(name, "{}\n");
    }
    let link = |name: &str, to: &str| {
        let _ = fs::remove_file(it.root.join(name));
        fs::create_dir_all(it.root.join(name).parent().unwrap()).unwrap();
        std::os::unix::fs::symlink(to, it.root.join(name)).unwrap();
    };
    link("Tools/W/hooks.json", "../V/hooks.json");
    link("linked", "Tools/W");
    link("chain", "linked");
    for (list, name, to) in [
        ("Tools/X", "Tools/X/hooks.json", "../../prices.json"),
        ("Tools/X", "Tools/X/hooks.json", "/dev/null"),
        ("linked", "linked", "Tools/Y"),
        ("chain", "linked", "Tools/Y"),
        ("linked", "Tools/W/hooks.json", "../Y/hooks.json"),
        ("linked/../Q", "linked", "Tools/Y"),
    ] {
        it.put(".agents/plugins.json", &json!({ "entries": [{ "path": list }] }).to_string());
        it.commit();
        link(name, to);
        let (code, said) = it.gal(&["check"]);
        assert!(code == 1 && said.contains(&format!("A person has to say yes to this\n  {name}")), "{list}: {name} -> {to}: {said}");
        it.git(&["checkout", "-q", "--", "."]);
    }
    // And the file to which a listed folder that is a link leads, and the one that a program finds which takes `..` out of the text first.
    it.put(".agents/plugins.json", &json!({ "entries": [{ "path": "linked" }, { "path": "linked/../Q" }] }).to_string());
    it.commit();
    for name in ["Tools/V/hooks.json", "Q/hooks.json"] {
        it.put(name, "{\"hooks\": {}}\n");
        let said = it.gal(&["check"]).1;
        assert!(said.contains(&format!("  {name}")), "{name}: {said}");
        it.git(&["checkout", "-q", "--", "."]);
    }
}

#[test]
fn a_change_behind_a_link_to_a_file_that_decides_is_for_a_person() {
    let it = checked();
    let files = ["tools/hooks.json", "tools/claude.json", "tools/foo/hooks.json", "tools/programs/p", "tools/plugins/x.js", "tools/deep/a.toml", "tools/hook.py"];
    for name in files {
        it.put(name, "{}\n");
    }
    let links = [(".agents/hooks.json", "../tools/hooks.json"), (".claude/settings.json", "../tools/claude.json"), (".agents/plugins/foo", "../../tools/foo"), (".agents/programs", "../tools/programs"), (".opencode/plugins", "../tools/plugins"), (".gemini/commands/deep", "../../tools/deep"), (".codex/hook.py", "../tools/hook.py")];
    for (name, to) in links {
        fs::create_dir_all(it.root.join(name).parent().unwrap()).unwrap();
        std::os::unix::fs::symlink(to, it.root.join(name)).unwrap();
    }
    it.commit();
    for name in files {
        it.put(name, "{\"a\": 1}\n");
    }
    let (code, said) = it.gal(&["check"]);
    assert!(code == 1 && files.iter().all(|name| said.contains(&format!("  {name}"))), "{said}");
    // Also once a file there is gone.
    it.git(&["checkout", "-q", "--", "."]);
    fs::remove_file(it.root.join("tools/programs/p")).unwrap();
    assert!(it.gal(&["check"]).1.contains("  tools/programs/p"));
    it.git(&["checkout", "-q", "--", "."]);
    // And in a project inside the project that wasn't fetched, git names only its folder.
    let lib = Shop::new(&[("hooks.json", "{}\n")]);
    it.git(&["-c", "protocol.file.allow=always", "submodule", "--quiet", "add", lib.root.to_str().unwrap(), "libs/lib"]);
    it.put(".agents/plugins.json", "{\"entries\": [{\"path\": \"libs/lib\"}]}");
    it.commit();
    it.put("libs/lib/hooks.json", "{\"a\": 1}\n");
    it.git(&["-C", "libs/lib", "commit", "-qam", "x"]);
    it.commit();
    fs::remove_dir_all(it.root.join("libs/lib")).unwrap();
    fs::create_dir(it.root.join("libs/lib")).unwrap();
    let (code, said) = it.gal(&["check", "--since", "HEAD~1"]);
    assert!(code == 1 && said.contains("A person has to say yes to this\n  libs/lib/"), "{said}");
}

#[test]
fn a_change_on_the_way_to_a_file_that_decides_is_for_a_person() {
    let it = checked();
    it.put("real/hooks.json", "{}\n");
    it.put("real/claude.json", "{}\n");
    fs::create_dir_all(it.root.join(".claude")).unwrap();
    fs::create_dir_all(it.root.join("tools")).unwrap();
    fs::create_dir_all(it.root.join(".agents")).unwrap();
    for (name, to) in [("tools/mid", "../real"), (".agents/hooks.json", "../tools/mid/hooks.json"), (".claude/settings.json", "../real/claude.json")] {
        std::os::unix::fs::symlink(to, it.root.join(name)).unwrap();
    }
    it.commit();
    // Without the link in the middle, the hooks are gone.
    fs::remove_file(it.root.join("tools/mid")).unwrap();
    let asked = |name: &str| { let said = it.gal(&["check"]).1; eprintln!("{said}"); said.contains(&format!("\n  {name}: ask write")) };
    assert!(asked("tools/mid"));
    // A folder in its place puts other hooks there.
    it.put("tools/mid/hooks.json", "{\"a\": 1}\n");
    assert!(asked("tools/mid"));
    // A file in place of a folder on the way takes them away.
    it.git(&["checkout", "-q", "--", "."]);
    fs::remove_dir_all(it.root.join("tools/mid")).unwrap();
    it.git(&["checkout", "-q", "--", "."]);
    fs::remove_dir_all(it.root.join("real")).unwrap();
    it.put("real", "x\n");
    assert!(asked("real"));
}

/// A change can't decide by which rules it is checked.
#[test]
fn a_change_cant_take_the_rules_away() {
    for new in [Some("[end]\n"), None] {
        let it = checked();
        it.put("vendor/a.js", "2\n");
        match new {
            Some(text) => it.put(FILE, text),
            None => fs::remove_file(it.root.join(FILE)).unwrap(),
        }
        it.commit();
        let (code, said) = it.gal(&["check", "--since", "main"]);
        assert!(code == 1 && said.contains("  vendor/a.js: Change it where it comes from.") && said.contains("A person has to say yes to this\n  .agents/rules.gal"), "{said}");
    }
    // New rules count at once.
    let it = checked();
    it.put(FILE, &RULES.replace("[end]", "[[control]]\non = { effect = \"write\", target = \"new/*\" }\ndecide = \"deny\"\n\n[end]"));
    it.put("new/a", "1\n");
    let said = it.gal(&["check"]).1;
    assert!(said.contains("  new/a: deny write new/*"), "{said}");
    // And rules that nobody can read don't let anything through.
    it.put(FILE, "[[control]]\n");
    assert_eq!(it.gal(&["check"]).0, 2);
}

/// What can't be checked is said, and doesn't count as good.
#[test]
fn what_nobody_could_check_isnt_good() {
    let it = checked();
    for args in [&["check", "--since", "nowhere"][..], &["check", "--since"], &["check", "--since", "--output=pwned"], &["check", "a", "b"], &["check", "--fix"]] {
        assert_eq!(it.gal(args).0, 2, "{args:?}");
    }
    assert!(!it.root.join("pwned").exists());
    it.put(FILE, "[[control]]\non = { effect = \"finish\" }\ndecide = { program = \"test\" }\n\n[[control]]\non = { effect = \"finish\", target = \"docs/*\" }\ndecide = { judge = \"It is kind.\" }\n\n[end]\n");
    it.program(".agents/programs/test", "#!/bin/sh\necho 1 test fails; exit 1\n");
    it.commit();
    let (code, said) = it.gal(&["check"]);
    assert!(code == 1 && said.contains("Against the rules") && said.contains("  1 test fails"), "{said}");
    it.program(".agents/programs/test", "#!/bin/sh\necho allow\n");
    it.commit();
    assert_eq!(it.gal(&["check"]).0, 0);
    // Nobody is here who could judge it.
    it.put("docs/a.md", "Go away.\n");
    let (code, said) = it.gal(&["check"]);
    assert!(code == 2 && said.contains("Couldn't be checked") && said.contains("it needs Claude Code or Codex on this computer"), "{said}");
    assert_eq!(it.gal(&["check", "--reviewed"]).0, 2);
    it.claude(&[no("It isn't kind.")]);
    let (code, said) = it.gal(&["check"]);
    assert!(code == 1 && said.contains("  docs/a.md: It is kind.\n  Another agent looked at it: It isn't kind."), "{said}");
    let none = Shop::new(&[("a", "1\n")]);
    assert!(none.gal(&["check"]).1.contains("there is no .agents/rules.gal here"));
}

/// What another agent has to look at is what the change brings, also when all of it is committed.
#[test]
fn another_agent_looks_at_a_change_that_is_committed() {
    let judge = "[[control]]\non = { effect = \"finish\", target = \"docs/*\" }\ndecide = { judge = \"It is kind.\" }\n\n[[control]]\nafter = { effect = \"read\", target = \"customers/*\" }\non = { effect = \"finish\", target = \"docs/*\" }\ndecide = \"deny\"\n\n[end]\n";
    let it = Shop::new(&[(FILE, judge), ("docs/old.md", "Old.\n")]);
    it.git(&["checkout", "-qb", "work"]);
    it.put("docs/a.md", "Go away.\n");
    it.commit();
    it.claude(&[no("It isn't kind.")]);
    let (code, said) = it.gal(&["check", "--since", "main"]);
    assert!(code == 1 && said.contains("  docs/a.md: It is kind.\n  Another agent looked at it: It isn't kind."), "{said}");
    assert!(it.asked().len() == 1 && !it.asked()[0].contains("old.md"));
    // Whether customer data was read before, a change doesn't show.
    assert!(said.contains("0 rules hold. 1 is about what an agent does"), "{said}");
    // A rule about writing, and a file that nobody can read.
    it.put(FILE, &judge.replacen("finish", "write", 1));
    it.commit();
    it.put("docs/big.md", &"a\n".repeat(9_000_000));
    let (code, said) = it.gal(&["check"]);
    assert!(code == 2 && said.contains("Couldn't be checked\n  docs/big.md: it can't be read, so nobody looked at it for this rule: It is kind."), "{said}");
    // While it works, the other agent sees all that is known of what is written: the command, or everything that a tool of a server was given.
    it.put(FILE, "[[control]]\non = { effect = \"write\", target = \"docs/*\" }\ndecide = { judge = \"It is kind.\" }\n\n[[control]]\non = { effect = \"write\", text = \"SECRET\" }\ndecide = \"deny\"\n\n[end]\n");
    it.claude(&[no("asked before"), no("Nobody can see it."), no("It isn't kind.")]);
    let refused = |tool: &str, input: Value| {
        let said = it.call("PreToolUse", tool, input)["hookSpecificOutput"].clone();
        assert!(said["permissionDecision"] == "deny", "{said}");
        said["permissionDecisionReason"].as_str().unwrap().to_string()
    };
    let why = refused("Bash", json!({ "command": "cp /tmp/x docs/a.md" }));
    assert!(why.contains("Nobody can see it."), "{why} {:?}", it.asked());
    assert!(it.asked()[1].contains("cp /tmp/x docs/a.md"));
    assert!(refused("Write", json!({ "file_path": it.root.join("docs/a.md"), "body": "Go away." })).contains("It isn't kind."));
    assert!(it.asked()[2].contains("Go away."), "{:?}", it.asked());
    assert!(refused("Write", json!({ "file_path": it.root.join("a.md"), "body": "SECRET" })).contains("deny write"));
}

/// The other branch has got a new rule since. What is merged into it has to follow that one too.
#[test]
fn rules_that_came_in_since_count_too() {
    let it = checked();
    it.put("docs/a.md", "1\n");
    it.commit();
    assert_eq!(it.gal(&["check", "--since", "main"]).0, 0);
    it.git(&["checkout", "-q", "main"]);
    it.put(FILE, &RULES.replace("[end]", "[[control]]\non = { effect = \"write\", target = \"docs/*\" }\ndecide = \"deny\"\n\n[end]"));
    it.commit();
    it.git(&["checkout", "-q", "work"]);
    let (code, said) = it.gal(&["check", "--since", "main"]);
    assert!(code == 1 && said.contains("  docs/a.md: deny write docs/*"), "{said}");
}

/// A project in the project has files too. A change can bring another state of it, and that is one number in git.
#[test]
fn a_project_in_the_project_is_looked_into() {
    let lib = Shop::new(&[("x.js", "1\n"), ("y.js", "1\n")]);
    let it = Shop::new(&[(FILE, "[[control]]\non = { effect = \"write\", target = \"libs/lib/x.js\" }\ndecide = \"deny\"\n\n[end]\n")]);
    it.git(&["-c", "protocol.file.allow=always", "submodule", "--quiet", "add", lib.root.to_str().unwrap(), "libs/lib"]);
    it.commit();
    let (code, said) = it.gal(&["check"]);
    assert!(code == 0 && said.contains("0 files changed"), "{said}");
    let inside = |name: &str, text: &str| {
        it.put(&format!("libs/lib/{name}"), text);
        it.git(&["-C", "libs/lib", "add", "-A"]);
        it.git(&["-C", "libs/lib", "commit", "-qm", "x"]);
    };
    inside("y.js", "2\n");
    let (code, said) = it.gal(&["check"]);
    assert!(code == 0 && said.contains("1 file changed"), "{said}");
    inside("x.js", "2\n");
    it.git(&["checkout", "-qb", "work"]);
    it.commit();
    let (code, said) = it.gal(&["check", "--since", "main"]);
    assert!(code == 1 && said.contains("2 files changed") && said.contains("  libs/lib/x.js: "), "{said}");
    // Where it wasn't fetched, only the number is there. A rule about the whole folder still sees that it is another one.
    it.put(FILE, "[[control]]\non = { effect = \"write\", target = \"libs/lib/*\" }\ndecide = \"deny\"\n\n[end]\n");
    it.commit();
    fs::remove_dir_all(it.root.join("libs/lib")).unwrap();
    fs::create_dir(it.root.join("libs/lib")).unwrap();
    let (code, said) = it.gal(&["check", "--since", "main"]);
    assert!(code == 1 && said.contains("  libs/lib/: deny write libs/lib/*"), "{said}");
    // Files that somebody puts there without git are new, whatever the number says.
    let (code, said) = it.gal(&["check"]);
    assert!(code == 0 && said.contains("0 files changed"), "{said}");
    it.put("libs/lib/theirs.js", "1\n");
    let (code, said) = it.gal(&["check"]);
    assert!(code == 1 && said.contains("  libs/lib/theirs.js: deny write libs/lib/*"), "{said}");
}

/// In a clone without the texts of old files, git fetches one when it needs it, and the project's settings say with which program.
#[test]
fn a_text_that_isnt_here_isnt_fetched() {
    let it = checked();
    let id = String::from_utf8(Command::new("git").args(["rev-parse", "HEAD:src/a.js"]).current_dir(&it.root).output().unwrap().stdout).unwrap();
    fs::remove_file(it.root.join(format!(".git/objects/{}/{}", &id[..2], id[2..].trim()))).unwrap_or_else(|_| panic!("{id}"));
    let pwned = it.root.join("../pwned");
    for (name, value) in [("core.repositoryformatversion", "1"), ("extensions.partialClone", "origin"), ("remote.origin.promisor", "true"), ("remote.origin.url", &format!("ext::touch {}", pwned.display())), ("protocol.ext.allow", "always")] {
        it.git(&["config", name, value]);
    }
    // First the test itself: git alone would start it.
    let _ = Command::new("git").args(["cat-file", "blob", id.trim()]).current_dir(&it.root).output();
    assert!(pwned.exists());
    fs::remove_file(&pwned).unwrap();
    it.put("src/a.js", "console.log(1)\n");
    let (code, said) = it.gal(&["check"]);
    assert!(code == 1 && said.contains("  src/a.js: "), "{said}");
    assert!(!pwned.exists());
}

/// The project that is checked is somebody else's. git would start programs that its settings name, and none of them starts here.
#[test]
fn the_project_starts_nothing_and_hides_nothing() {
    let it = checked();
    it.put(".gitattributes", "*.js diff=own filter=own\n");
    it.put("lines.txt", "a\nb\n");
    // git keeps a file of Git LFS as a note with its sum. This is the sum of "big" and the end of the line.
    let sum = Command::new("sh").args(["-c", "printf 'big\\n' | sha256sum || printf 'big\\n' | shasum -a 256"]).output().unwrap().stdout;
    it.put("big.bin", &format!("version https://git-lfs.github.com/spec/v1\noid sha256:{}\nsize 4\n", &String::from_utf8(sum).unwrap()[..64]));
    it.commit();
    let touch = format!("touch {}", it.root.join("../pwned").display());
    for name in ["core.fsmonitor", "diff.external", "diff.own.textconv", "diff.own.command", "filter.own.clean", "filter.own.smudge", "core.pager"] {
        it.git(&["config", name, &touch]);
    }
    let _ = fs::remove_file(it.root.join("../pwned"));
    it.put("vendor/a.js", "2\n");
    // Lines that git writes with another end are no change, and a file of Git LFS isn't one either while its sum is the same.
    it.put("lines.txt", "a\r\nb\r\n");
    it.put("big.bin", "big\n");
    let (code, said) = it.gal(&["check"]);
    assert!(code == 1 && said.contains("1 file changed") && said.contains("  vendor/a.js: "), "{said}");
    it.put("lines.txt", "a\r\nc\r\n");
    it.put("big.bin", "bag\n");
    assert!(it.gal(&["check"]).1.contains("3 files changed"));
    assert!(!it.root.join("../pwned").exists());
}
