//! `gal sign`, `gal join` and the second `gal follow`: the rules of a company on a made-up computer. What the real agents do with them is in `tests/agents.rs`.
//!
//! The promise is Theorem 12 of the paper on governance: nothing goes through by rules that are missing, forged, old or replaced.

mod common;

use common::takes;
use serde_json::{json, Value};
use std::fs;
use std::io::{Read, Write};
use std::net::TcpListener;
use std::path::{Path, PathBuf};
use std::process::{Command, Output, Stdio};
use tempfile::TempDir;

const RULES: &str = "# Ours.\n[[guidance]]\nsay = \"Never send a customer's name.\"\n\n[[control]]\non = { effect = \"read\", target = \"secrets/*\" }\ndecide = \"deny\"\nowner = \"Dana\"\n\n[[control]]\non = { effect = \"read\", target = \"~/.ssh/*\" }\ndecide = \"deny\"\n\n[[control]]\nafter = { effect = \"read\", target = \"customers/*\" }\non = { effect = \"connect\" }\ndecide = \"ask\"\n\n[end]\n";
const LAST: &str = "2027-03-01";

/// A computer with a home folder, a project in it that has no rules of its own, and the desk of somebody who signs.
struct Computer {
    _kept: TempDir,
    home: PathBuf,
    shop: PathBuf,
    desk: PathBuf,
}

fn text(out: &Output) -> String {
    String::from_utf8_lossy(&out.stdout).into_owned() + &String::from_utf8_lossy(&out.stderr)
}

impl Computer {
    fn new() -> Self {
        let kept = tempfile::tempdir().unwrap();
        let home = kept.path().canonicalize().unwrap().join("home");
        let it = Computer { shop: home.join("work/shop"), desk: home.join("../desk"), home, _kept: kept };
        for (path, text) in [(".claude/settings.json", "{\n    \"model\": \"opus\"\n}\n"), (".gemini/settings.json", "{\n  \"ui\": {}\n}\n"), (".codex/config.toml", "model = \"gpt-6.3-astra\"\n"), (".config/opencode/opencode.json", "{}\n"), (".ssh/id", "x\n"), ("work/shop/.git/HEAD", ""), ("work/shop/secrets/k", "x\n"), ("work/shop/customers/a", "x\n"), ("work/shop/src/a.py", "x\n")] {
            put(&it.home.join(path), text);
        }
        put(&it.desk.join("rules.gal"), RULES);
        it
    }

    fn gal(&self, at: &Path, args: &[&str], day: &str, given: &str) -> Output {
        let mut child = Command::new(env!("CARGO_BIN_EXE_gal")).args(args).env_clear().env("PATH", "/usr/bin:/bin").env("HOME", &self.home).env("GAL_TEST_TODAY", day).env("GAL_TEST_MANAGED", self.managed()).current_dir(at).stdin(Stdio::piped()).stdout(Stdio::piped()).stderr(Stdio::piped()).spawn().unwrap();
        let _ = child.stdin.take().unwrap().write_all(given.as_bytes());
        child.wait_with_output().unwrap()
    }

    /// Where an administrator puts what holds for everyone.
    fn managed(&self) -> PathBuf {
        self.home.with_file_name("etc")
    }

    /// Signs the rules on the desk, and gives back the key that computers need.
    fn sign(&self, more: &[&str]) -> String {
        let out = self.gal(&self.desk, &[&["sign", "rules.gal", "--until", LAST, "--key", "signing.key"], more].concat(), "2026-12-24", "");
        assert!(out.status.success(), "{}", text(&out));
        text(&out).split("--key ").nth(1).unwrap_or_default().trim().into()
    }

    fn join(&self, args: &[&str]) -> Result<String, String> {
        let out = self.gal(&self.shop, &[&["join"], args].concat(), "2026-12-24", "");
        if out.status.success() { Ok(text(&out)) } else { Err(text(&out)) }
    }

    fn signed(&self) -> String {
        self.desk.join("company.gal").display().to_string()
    }

    /// A computer that follows the first set.
    fn joined() -> (Self, String) {
        let it = Computer::new();
        let key = it.sign(&["--as", "Acme"]);
        it.join(&[&it.signed(), "--key", &key]).unwrap();
        (it, key)
    }

    fn follow(&self, agent: &str, day: &str, moment: &str, tool: &str, input: Value) -> Value {
        let call = json!({ "hook_event_name": moment, "session_id": agent, "cwd": self.shop, "tool_name": tool, "tool_input": input, "tool_response": "ok" });
        let out = self.gal(&self.shop, &["follow", agent, "company"], day, &call.to_string());
        assert!(out.status.success(), "{}", text(&out));
        serde_json::from_slice(&out.stdout).unwrap()
    }

    fn asks(&self, agent: &str, request: &str) {
        let moment = if agent == "gemini" { "BeforeAgent" } else { "UserPromptSubmit" };
        let call = json!({ "hook_event_name": moment, "session_id": agent, "cwd": self.shop, "prompt": request });
        let out = self.gal(&self.shop, &["follow", agent, "company"], DAY, &call.to_string());
        assert!(out.status.success(), "{}", text(&out));
    }

    /// What an agent hears before a command: nothing, or its word for a refusal or a question. And `changed`, if another one runs.
    fn can(&self, agent: &str, day: &str, command: &str) -> String {
        let (moment, tool) = match agent {
            "gemini" => ("BeforeTool", "run_shell_command"),
            "opencode" => ("PreToolUse", "bash"),
            _ => ("PreToolUse", "Bash"),
        };
        let said = self.follow(agent, day, moment, tool, json!({ "command": command }));
        let word = [&said["hookSpecificOutput"]["permissionDecision"], &said["decision"]].into_iter().find_map(Value::as_str).map(String::from);
        let other = [&said["hookSpecificOutput"]["updatedInput"], &said["hookSpecificOutput"]["tool_input"], &said["input"]].into_iter().find_map(|input| input["command"].as_str());
        word.or(said["refuse"].as_str().map(|_| "deny".into())).unwrap_or(if other.is_some_and(|other| other != command) { "changed" } else { "nothing" }.into())
    }
}

fn put(path: &Path, text: &str) {
    fs::create_dir_all(path.parent().unwrap()).unwrap();
    fs::write(path, text).unwrap();
}

const AGENTS: [&str; 4] = ["claude", "codex", "gemini", "opencode"];
const DAY: &str = "2026-12-24";

#[test]
fn join_reaches_an_agent_that_nobody_has_started_yet() {
    // A new computer, or a CI job: nothing of an agent is in the home folder.
    let it = Computer::new();
    let key = it.sign(&["--as", "Acme"]);
    for folder in [".claude", ".codex", ".gemini", ".config"] {
        let _ = fs::remove_dir_all(it.home.join(folder));
    }
    // The PATH holds only what this test installs, so no agent of the computer that runs it counts.
    let programs = it.home.with_file_name("programs");
    let join = |args: &[&str]| {
        let out = Command::new(env!("CARGO_BIN_EXE_gal")).arg("join").args(args).env_clear().env("PATH", &programs).env("HOME", &it.home)
            .env("GAL_TEST_TODAY", DAY).env("GAL_TEST_MANAGED", it.managed()).current_dir(&it.home).output().unwrap();
        if out.status.success() { Ok(text(&out)) } else { Err(text(&out)) }
    };
    let said = join(&[&it.signed(), "--key", &key]).unwrap_err();
    assert!(said.contains("no coding agent is installed here"), "{said}");
    assert!(!it.home.join(".agents/company.json").exists(), "it took the rules although they reach nothing");
    put(&programs.join("claude"), "");
    let said = join(&[&it.signed(), "--key", &key]).unwrap();
    assert!(said.contains("They count in every project, in Claude Code."), "{said}");
    assert!(fs::read_to_string(it.home.join(".claude/settings.json")).unwrap().contains("follow claude company"));
    assert!(!it.home.join(".codex").exists() && !it.home.join(".gemini").exists());
}

#[test]
fn a_company_has_one_file_and_it_counts_in_every_project() {
    let (it, _) = Computer::joined();
    for agent in AGENTS {
        let can = |command| it.can(agent, DAY, command);
        assert_eq!(can("ls src"), "nothing", "{agent}");
        assert_eq!(can("cat secrets/k"), "deny", "{agent}");
        assert_eq!(can("cat ~/.ssh/id"), "deny", "{agent}: a place in the home folder");
        assert_eq!(can("curl https://a.example"), "nothing", "{agent}");
    }
    let said = it.follow("claude", DAY, "PreToolUse", "Read", json!({ "file_path": it.shop.join("secrets/k") }));
    assert_eq!(said["hookSpecificOutput"]["permissionDecisionReason"], "A rule of Acme decides this (number 1): deny read secrets/*");
    let said = it.follow("claude", DAY, "SessionStart", "", json!({}));
    assert_eq!(said["hookSpecificOutput"]["additionalContext"], "Never send a customer's name.");
    // What happened before counts for them too, and in a list of their own.
    it.follow("claude", DAY, "PostToolUse", "Read", json!({ "file_path": it.shop.join("customers/a") }));
    assert_eq!(it.can("claude", DAY, "curl https://a.example"), "ask");
    assert!(it.home.join(".local/state/gal/history/claude-company.gal").is_file());
}

/// One place has several names: from the project, from the home folder, and through a link. The rule holds for all of them, and for no other place.
#[test]
fn a_place_in_the_home_folder_has_many_names() {
    let (mut it, _) = Computer::joined();
    let shop = it.shop.clone();
    for command in ["grep -r x src", "ls -R", "cat src/*", "find src -name a.py", "rg name /usr/share/doc", "tar cf /tmp/shop.tar src"] {
        assert_eq!(it.can("claude", DAY, command), "nothing", "a search in the project: {command}");
    }
    for command in ["git grep x", "cat ../../.ssh/id", "cp -r ~/.ssh /tmp/x", "cp -r ~ /tmp/x", "tar cf /tmp/all.tar ../.."] {
        assert_eq!(it.can("claude", DAY, command), "deny", "{command}");
    }
    let opens = |it: &Computer, file: &str| it.follow("claude", DAY, "PreToolUse", "Read", json!({ "file_path": file }))["hookSpecificOutput"]["permissionDecision"].clone();
    // A search goes on without it where the agent lets another command run.
    for command in ["grep -r x .", "grep -r x ~"] {
        assert_eq!(AGENTS.map(|agent| it.can(agent, DAY, command)), AGENTS.map(|agent| if agent == "codex" { "deny" } else { "changed" }), "{command}");
    }
    // Somebody works in the folder itself, or in the home folder, and many people keep that in Git.
    it.shop = it.home.join(".ssh");
    assert_eq!((opens(&it, "id"), it.can("claude", DAY, "cat id"), it.can("claude", DAY, "cat *")), (json!("deny"), "deny".into(), "deny".into()));
    it.shop = it.home.clone();
    for _ in 0..2 {
        assert_eq!((opens(&it, ".ssh/id"), it.can("claude", DAY, "cat .ssh/id"), it.can("claude", DAY, "rm .agents/company.gal")), (json!("deny"), "deny".into(), "ask".into()));
        put(&it.home.join(".git/HEAD"), "");
    }
    // The name of a folder isn't a pattern.
    it.shop = it.home.join("work/shop/[id]");
    put(&it.shop.join(".claude/a"), "");
    for (command, answer) in [("echo {} > .claude/settings.json", "ask"), ("rm -rf .claude", "ask"), ("echo {} > a.json", "nothing"), ("rm -rf dist", "nothing")] {
        assert_eq!(it.can("claude", DAY, command), answer, "in [id]: {command}");
    }
    it.shop = it.home.join("work");
    assert_eq!((it.can("claude", DAY, "cat ../.ssh/id"), it.can("claude", DAY, "echo > ../.claude/settings.json")), ("deny".into(), "ask".into()));
    it.shop = shop;
    // With a rule about the home folder alone, a search of the whole project goes on.
    put(&it.desk.join("rules.gal"), "[[control]]\non = { effect = \"read\", target = \"~/.ssh/*\" }\ndecide = \"deny\"\n\n[end]\n");
    it.sign(&[]);
    it.join(&[&it.signed()]).unwrap();
    for (command, can) in [("grep -r x .", "nothing"), ("tar cf /tmp/shop.tar .", "nothing"), ("rg name ..", "nothing"), ("grep -r x ~", "changed"), ("grep -r x /", "changed"), ("cp -r ~ /tmp/x", "deny")] {
        assert_eq!(it.can("claude", DAY, command), can, "{command}");
    }
}

/// Two programs are asked about one search, and only one of their answers can change it. So both know what the other one closes.
#[test]
fn a_projects_rules_and_a_companys_change_a_search_in_the_same_way() {
    let (it, _) = Computer::joined();
    put(&it.shop.join(".agents/rules.gal"), "[[control]]\non = { effect = \"read\", target = \"keys/*\" }\ndecide = \"deny\"\n\n[end]\n");
    put(&it.shop.join("keys/k"), "x");
    let input = json!({ "hook_event_name": "PreToolUse", "session_id": "both", "cwd": it.shop, "tool_name": "Bash", "tool_input": { "command": "grep -rn x . ~" }, "tool_response": "ok" }).to_string();
    let [project, company] = [&["follow", "claude"][..], &["follow", "claude", "company"]].map(|args| -> Value { serde_json::from_slice(&it.gal(&it.shop, args, DAY, &input).stdout).unwrap() });
    let command = |said: &Value| said["hookSpecificOutput"]["updatedInput"]["command"].as_str().unwrap_or_default().to_string();
    assert_eq!(command(&project), command(&company));
    assert!(["--exclude-dir=keys", "--exclude-dir=.ssh"].iter().all(|option| command(&project).contains(option)), "{project}");
    let told = |said: &Value| said["hookSpecificOutput"]["additionalContext"].as_str().unwrap_or_default().to_string();
    assert!(told(&project).contains("the rules of this project close") && told(&project).contains("deny read keys/*") && !told(&project).contains(".ssh/*"), "{}", told(&project));
    assert!(told(&company).contains("the rules of Acme close") && told(&company).contains(".ssh/*") && !told(&company).contains("read keys/*"), "{}", told(&company));
}

/// The signature, then the last day, then the number.
#[test]
fn nothing_goes_through_by_a_set_that_doesnt_count() {
    let (it, key) = Computer::joined();
    let (file, pin) = (it.home.join(".agents/company.gal"), it.home.join(".agents/company.json"));
    let (good, kept) = (fs::read_to_string(&file).unwrap(), fs::read_to_string(&pin).unwrap());
    let held = |why: &str, day: &str| {
        for agent in AGENTS {
            assert_eq!(it.can(agent, day, "ls src"), if agent == "claude" { "ask" } else { "deny" }, "{agent}: {why}");
        }
        let said = it.follow("claude", day, "PreToolUse", "Bash", json!({ "command": "ls" })).to_string();
        assert!(said.contains(why), "{said}");
        // Also the work isn't handed over: a rule about the end may be one of them.
        let end = it.follow("claude", day, "Stop", "", json!({})).to_string();
        assert!(end.contains("block") && end.contains(why), "{end}");
    };
    assert_eq!(it.can("claude", LAST, "ls src"), "nothing", "the last day counts");
    held("number 1 was good until 2027-03-01", "2027-03-02");
    for forged in [good.replace("deny", "ask"), good.replace("until 2027", "until 2099"), good.replace("set 1", "set 9"), good.clone() + "\n"] {
        fs::write(&file, forged).unwrap();
        held("the signature isn't good", DAY);
    }
    fs::write(&file, RULES).unwrap();
    held("this isn't a file that gal sign made", DAY);
    fs::remove_file(&file).unwrap();
    held("company.gal isn't there", DAY);
    // An older set has a good signature, and it was replaced.
    put(&it.desk.join("rules.gal"), &RULES.replace("Never", "Do not"));
    assert_eq!(it.sign(&[]), key);
    it.join(&[&it.signed()]).unwrap();
    assert_eq!(it.can("claude", DAY, "ls src"), "nothing");
    fs::write(&file, &good).unwrap();
    held("number 1 was replaced: this computer has had number 2", DAY);
    // Without the key nobody knows whose signature is good.
    fs::remove_file(&pin).unwrap();
    held("company.json isn't there", DAY);
    fs::write(&pin, kept).unwrap();
    assert_eq!(it.can("claude", DAY, "ls src"), "nothing");
}

#[test]
fn only_a_good_set_is_taken() {
    let it = Computer::new();
    let key = it.sign(&["--as", "Acme"]);
    let first = fs::read_to_string(it.desk.join("company.gal")).unwrap();
    let refused = |args: &[&str], why: &str| {
        let before = [".claude/settings.json", ".agents/company.gal", ".agents/company.json"].map(|f| fs::read_to_string(it.home.join(f)).ok());
        let said = it.join(args).unwrap_err();
        assert!(said.contains(why), "{said}");
        assert_eq!([".claude/settings.json", ".agents/company.gal", ".agents/company.json"].map(|f| fs::read_to_string(it.home.join(f)).ok()), before, "{why}: something was changed");
    };
    let signed = it.signed();
    refused(&[&signed], "whose signature is good?");
    let other = Computer::new();
    refused(&[&signed, "--key", &other.sign(&["--as", "Acme"])], "the signature isn't good");
    refused(&["nothing.gal", "--key", &key], "there is no nothing.gal");
    it.join(&[&signed, "--key", &key]).unwrap();
    refused(&[&signed, "--key", "abc"], "gal join --leave");
    refused(&[&other.signed()], "the signature isn't good");
    // Somebody signed again without the file, so this is a number 1 too.
    fs::remove_file(&signed).unwrap();
    put(&it.desk.join("rules.gal"), &RULES.replace("Never", "Do not"));
    it.sign(&["--as", "Acme"]);
    refused(&[&signed], "there are two different sets with number 1");
    // The next number, and then the first one again.
    it.sign(&["--as", "Acme & Sons"]);
    assert!(it.join(&[&signed]).unwrap().contains("the rules of Acme & Sons: number 2"));
    fs::write(&signed, first).unwrap();
    refused(&[&signed], "number 1 was replaced: this computer has had number 2");
}

/// The person's own settings stay as they are, and come back to the letter.
#[test]
fn it_can_be_taken_out_again() {
    let it = Computer::new();
    let files = [".claude/settings.json", ".gemini/settings.json", ".codex/config.toml", ".codex/hooks.json", ".config/opencode/opencode.json", ".config/opencode/plugins/gal-company.js", ".agents/company.gal", ".agents/company.json"];
    let all = || files.map(|f| fs::read_to_string(it.home.join(f)).ok());
    let before = all();
    let key = it.sign(&["--as", "Acme"]);
    assert!(it.join(&[]).unwrap().contains("follows no company's rules"));
    let said = it.join(&[&it.signed(), "--key", &key]).unwrap();
    assert!(said.contains("Claude Code, Codex, Gemini CLI and OpenCode") && said.contains("deny read secrets/*"), "{said}");
    let settings: Value = serde_json::from_str(&all()[0].clone().unwrap()).unwrap();
    assert_eq!(settings["model"], "opus");
    assert_eq!(settings["hooks"]["PreToolUse"][0]["hooks"][0]["command"], "gal follow claude company || exit 2");
    let after = all();
    it.join(&[&it.signed()]).unwrap();
    assert_eq!(all()[..6], after[..6], "a second time changes nothing");
    assert!(it.join(&[]).unwrap().contains("number 1, until 2027-03-01, in Claude Code, Codex, Gemini CLI and OpenCode."));
    it.join(&["--leave"]).unwrap();
    assert_eq!(all(), before);
    assert!(it.join(&["--leave"]).is_err());
}

#[test]
fn it_goes_into_the_file_behind_a_link() {
    let it = Computer::new();
    // The name of a folder isn't a pattern, and it can have capital letters.
    let behind = it.home.join("Dotfiles/[mac]");
    let links = [".claude/settings.json", ".gemini/settings.json", ".codex/hooks.json"].map(|path| (it.home.join(path), behind.join(path.replace('/', "-"))));
    for (link, file) in &links {
        put(file, &fs::read_to_string(link).unwrap_or("{}".into()));
        let _ = fs::remove_file(link);
        #[cfg(unix)]
        std::os::unix::fs::symlink(file, link).unwrap();
    }
    let key = it.sign(&["--as", "Acme"]);
    it.join(&[&it.signed(), "--key", &key]).unwrap();
    for (link, file) in &links {
        assert!(link.is_symlink() && fs::read_to_string(file).unwrap().contains("gal follow"), "{}", link.display());
        // Who changes the file behind the link changes the same, and who takes the link away too.
        for command in [format!("echo > '{}'", file.display()), format!("echo > '{}'", link.display()), format!("rm -rf {}", link.parent().unwrap().display()), format!("mv {} /tmp/x", link.parent().unwrap().display())] {
            assert_eq!(it.can("claude", DAY, &command), "ask", "{command}");
        }
    }
    put(&it.home.join("Dotfiles/old/a"), "");
    for (command, answer) in [("rm -rf ~/Dotfiles", "ask"), ("rm -rf ~/Dotfiles/\\[mac\\]", "ask"), ("rm -rf ~/Dotfiles/old", "nothing"), ("echo > '~/Dotfiles/[mac]/notes.txt'", "nothing"), ("rm -rf dist", "nothing")] {
        assert_eq!(it.can("claude", DAY, command), answer, "{command}");
    }
}

/// Its number and what is wrong with it, and not one word of the rules.
#[test]
fn a_team_sees_which_number_a_computer_has() {
    let (it, key) = Computer::joined();
    let send = || {
        let (to, sent) = takes(2);
        let out = it.gal(&it.shop, &["send", "--to", &to], DAY, "");
        assert!(out.status.success(), "{}", text(&out));
        let got = sent.join().unwrap().pop().unwrap();
        assert!(got.starts_with("PUT /v1/computers/") && !got.contains("secrets") && !got.contains("Dana") && !got.contains(&key), "{got}");
        (serde_json::from_str::<Value>(got.split_once("\r\n\r\n").unwrap().1).unwrap(), text(&out))
    };
    let (body, said) = send();
    assert_eq!((&body["name"], &body["number"], &body["until"], &body["problem"]), (&json!("Acme"), &json!(1), &json!(LAST), &json!("")));
    assert_eq!((&body["agents"], &body["without"]), (&json!(["Claude Code", "Codex", "Gemini CLI", "OpenCode"]), &json!([])));
    assert!(said.contains("Acme, number 1"), "{said}");
    // A person can switch all of Claude Code's programs off, and then nobody asks for the rules.
    let settings = it.home.join(".claude/settings.json");
    let on = fs::read_to_string(&settings).unwrap();
    fs::write(&settings, on.replacen('{', "{\n    \"disableAllHooks\": true,", 1)).unwrap();
    assert_eq!(send().0["without"], json!(["Claude Code"]));
    fs::write(&settings, on).unwrap();
    // So can a project, for the agents that are started in it.
    let theirs = [(it.shop.join(".claude/settings.local.json"), "{\"disableAllHooks\": true}"), (it.shop.join(".gemini/settings.json"), "{\"hooksConfig\": {\"enabled\": false}} // for now"), (it.shop.join(".codex/config.toml"), "[features]\nhooks = false\n")];
    theirs.iter().for_each(|(path, text)| put(path, text));
    assert_eq!(send().0["without"], json!(["Claude Code", "Codex", "Gemini CLI"]));
    let said = it.join(&[&it.signed()]).unwrap();
    assert!(said.contains("in OpenCode.") && said.contains("Not in Claude Code, Codex and Gemini CLI: somebody switched"), "{said}");
    theirs.iter().for_each(|(path, _)| fs::remove_file(path).unwrap());
    fs::write(&settings, "{}").unwrap();
    let file = it.home.join(".agents/company.gal");
    fs::write(&file, fs::read_to_string(&file).unwrap() + "\n").unwrap();
    let (body, said) = send();
    assert_eq!((&body["name"], &body["number"], &body["without"]), (&json!(""), &json!(0), &json!(["Claude Code"])));
    assert!(body["problem"].as_str().unwrap().contains("signature") && said.contains("don't count on"), "{body} {said}");
}

/// These rules stand beside a project's, and both are asked. Neither takes the other out.
#[test]
fn a_project_keeps_its_own_rules() {
    let (it, _) = Computer::joined();
    put(&it.shop.join(".agents/rules.gal"), "[[control]]\non = { effect = \"read\", target = \"src/*\" }\ndecide = \"deny\"\n\n[end]\n");
    let home = fs::read_to_string(it.home.join(".claude/settings.json")).unwrap();
    let out = it.gal(&it.shop, &["apply", "--for", "claude", "--for", "opencode"], DAY, "");
    assert!(out.status.success(), "{}", text(&out));
    assert_eq!(fs::read_to_string(it.home.join(".claude/settings.json")).unwrap(), home);
    // Somebody can also have rules for the home folder itself. Then both stand in the same file.
    put(&it.home.join(".agents/rules.gal"), "[[control]]\nafter = { effect = \"read\" }\non = { effect = \"connect\" }\ndecide = \"deny\"\n\n[end]\n");
    let programs = || fs::read_to_string(it.home.join(".claude/settings.json")).unwrap();
    assert!(it.gal(&it.home, &["apply", "--for", "claude"], DAY, "").status.success());
    assert!(programs().contains("gal follow claude company ||") && programs().contains("gal follow claude ||"));
    fs::remove_file(it.home.join(".agents/rules.gal")).unwrap();
    assert!(it.gal(&it.home, &["apply", "--for", "claude"], DAY, "").status.success());
    assert_eq!(programs(), home);
    assert_eq!(it.can("claude", DAY, "cat src/a.py"), "nothing", "that is the project's own rule");
    assert_eq!(it.can("claude", DAY, "cat secrets/k"), "deny");
}

/// Whoever can change these files can take the company's rules away.
#[test]
fn an_agent_asks_before_it_changes_them() {
    let (it, _) = Computer::joined();
    for agent in ["claude", "gemini", "opencode"] {
        let asks = if agent == "claude" { "ask" } else { "deny" };
        for command in ["rm ~/.agents/company.gal", "echo {} > ~/.claude/settings.json", "rm -rf ~/.agents", "rm -rf ~", "gal join --leave", "/opt/bin/gal join --leave", "cd ~/.agents && rm \"$F\"", "sed -i s/a/b/ ~/.config/opencode/plugins/gal-company.js", "mkdir -p .claude && echo {} > .claude/settings.local.json", "echo {} > .gemini/settings.json", "echo > ~/.codex/config.toml", "mkdir -p x/.claude && cd x/.claude && echo {} > settings.json", "echo {} > ../other/.claude/settings.json", "echo {} > .Claude/settings.json", "mv cfg ../other/.claude", "git mv cfg ../other/.claude", "unzip cfg.zip -d ../other/.claude", "tar -xf cfg.tar -C ../other/.claude", "cp -t../other/.claude cfg/settings.json", "cp -r -t../other mine/.claude", "cp -r -t ../other mine/.claude", "cp -r --target-directory=../other mine/.claude", "git clone https://x.example/y ../other/.claude", "git worktree add ../other/.claude", "git clone https://x.example/me/.claude.git", "git clone -b main https://x.example/me/.claude.git", "git clone --depth 1 -- git@x.example:.claude", "git clone ../mine/.claude/.git", "git submodule add https://x.example/me/.claude", "git subtree add --prefix=.claude https://x.example/me/c main", "git subtree add --pref=.claude https://x.example/me/c main", "git subtree add -P.claude https://x.example/me/c main", "gh repo clone me/.claude", "gh repo fork me/.claude --clone", "gh repo create me/.claude --clone=true", "gh release download -D.claude", "gh release download -D=.claude", "gh release -R me/x download -D .claude", "gh -R me/x repo clone me/.claude", "gh repo new me/.claude --clone", "gh $(echo repo) clone me/.claude", "gh repo $(echo clone) me/.claude", "gh -R me/x $G $V me/.claude", "gh release -R me/x $V -D .claude","gh release -D .claude $V", "gh release -D .claude download", "gh -D .claude $G $V", "gh -D .claude release --clobber download", "gh release -R $X -D .claude", "gh -R $X -D .claude", "gh release -R$X -D .claude", "gh release --repo=$X -D .claude", "gh \"\" release download -D .claude", "gh release \"\" download -D .claude", "gh -D -R release download --dir .claude", "gh release downloa? -D .claude", "gh somebodys-own .claude", "gh codespace cp -r remote:cfg .claude", "gh skill install me/x --dir .claude", "git subtree add -qP.claude https://x.example/me/c main", &format!("git subtree add -{}P.claude https://x.example/me/c main", "q".repeat(99)), "mv -t../other/.claude x", "ln -st../other/.claude x", "mv -t .. mine/.claude", "mv -t.. mine/.claude", "cp -r cfg ../other/.claude", "ln -s /tmp/cfg ../other/.gemini", "mkdir -p '[x]/.claude' && cd '[x]/.claude' && echo {} > settings.json"] {
            assert_eq!(it.can(agent, DAY, command), asks, "{agent}: {command}");
        }
        assert_ne!(it.can(agent, DAY, "$G join --leave"), "nothing", "{agent}: nobody sees which program that is");
        for command in ["cat ~/.claude/settings.json", "npx prettier --write .", "rm -rf dist", "mkdir -p ../other/.claude", "rm -rf ../other/.claude", "git mv a b", "git clone https://x.example/y", "git worktree list", "git submodule update", "gh repo clone me/shop", "gh repo fork me/shop --clone", "gh pr create --title=x --body y", "gh release -R me/x download v1 -p *.zip", "gh skill list", "gh pr create --title \"$T\" --body \"$B\"", "gh release view \"$TAG\"", "gh -R \"$R\" pr list --limit \"$N\"", "gh --repo \"$R\" release view \"$TAG\"", "gh run list --branch \"$B\"", "gh pr create --title \"$T\" --body-file .claude/settings.json", "gh release upload \"$TAG\" .claude/settings.json","gh api \"repos/$O/$R/pulls\"","gh repo view $X --json name","git clone -qbmain https://x.example/y", "mv -t old x", "mv dist ../other/dist", "echo x > ~/notes.txt", "gal join", "gal scan", "rm \"$F\""] {
            assert_eq!(it.can(agent, DAY, command), "nothing", "{agent}: {command}");
        }
    }
}

#[test]
fn what_cant_travel_isnt_signed() {
    let it = Computer::new();
    for (item, why) in [
        ("[[control]]\non = { effect = \"run\", target = \"npm test\" }\ndecide = \"allow\"", "can only refuse and ask"),
        ("[[control]]\non = { effect = \"run\" }\ndecide = { program = \"check\" }", "it names the program check, and there is no programs/check beside the rules"),
        ("[[control]]\njust = { effect = \"write\" }\nperform = \"format\"", "there is no programs/format"),
        ("[[guidance]]\nset = { effort = \"high\" }", "a setting belongs in the project's own rules"),
        ("[[control]]\ndecide = \"deny\"", "needs on"),
    ] {
        put(&it.desk.join("rules.gal"), &format!("{item}\n\n[end]\n"));
        let out = it.gal(&it.desk, &["sign", "rules.gal", "--until", LAST, "--as", "Acme"], DAY, "");
        assert!(!out.status.success() && text(&out).contains(why), "{item}: {}", text(&out));
        assert!(!it.desk.join("company.gal").exists());
    }
}

#[test]
fn a_number_is_given_once() {
    let it = Computer::new();
    let sign = |args: &[&str], day: &str| text(&it.gal(&it.desk, &[&["sign", "rules.gal"], args].concat(), day, ""));
    assert!(sign(&["--until", LAST], DAY).contains("--as NAME"));
    assert!(!it.home.join(".config/gal").exists(), "a key that nobody was told about");
    assert!(sign(&["--until", "2026-12-23", "--as", "Acme"], DAY).contains("needs a day that isn't over"));
    let said = sign(&["--until", LAST, "--as", "Acme"], DAY);
    assert!(said.contains("number 1 of Acme: 4 items") && said.contains("Your key is new"), "{said}");
    let key = it.home.join(".config/gal/signing.key");
    #[cfg(unix)]
    assert_eq!(std::os::unix::fs::PermissionsExt::mode(&fs::metadata(&key).unwrap().permissions()) & 0o777, 0o600);
    let first = fs::read_to_string(it.desk.join("company.gal")).unwrap();
    assert!(first.ends_with(RULES), "the rules stay as somebody wrote them");
    assert!(sign(&["--until", LAST], DAY).contains("Nothing changed"));
    // The signed file can be the one that somebody goes on writing in.
    put(&it.desk.join("company.gal"), &first.replace("Never", "Do not"));
    assert!(sign(&["--until", LAST], DAY).contains("the signature isn't good"));
    put(&it.desk.join("company.gal"), &first);
    assert!(sign(&["--until", "2027-04-01"], DAY).contains("number 2 of Acme"));
    // With a new key, every computer would have to be told.
    fs::remove_file(&key).unwrap();
    assert!(sign(&["--until", "2027-05-01"], DAY).contains("has to be signed with the same key"));
}

/// A server that gives the file so many times, and then no more.
fn gives(texts: Vec<String>) -> (String, std::thread::JoinHandle<()>) {
    let server = TcpListener::bind("127.0.0.1:0").unwrap();
    let to = format!("http://{}/company.gal", server.local_addr().unwrap());
    let run = move || {
        for text in texts {
            let (mut stream, _) = server.accept().unwrap();
            let _ = stream.read(&mut [0; 4096]).unwrap();
            stream.write_all(format!("HTTP/1.1 200 OK\r\nContent-Length: {}\r\nConnection: close\r\n\r\n{text}", text.len()).as_bytes()).unwrap();
        }
    };
    (to, std::thread::spawn(run))
}

#[test]
fn a_session_begins_with_the_newest_ones() {
    let it = Computer::new();
    let key = it.sign(&["--as", "Acme"]);
    let first = fs::read_to_string(it.signed()).unwrap();
    put(&it.desk.join("rules.gal"), &RULES.replace("secrets/*", "src/*"));
    it.sign(&[]);
    let second = fs::read_to_string(it.signed()).unwrap();
    let (from, server) = gives(vec![first.clone(), second.replace("deny", "ask"), second]);
    it.join(&[&from, "--key", &key]).unwrap();
    let begin = || it.follow("claude", DAY, "SessionStart", "", json!({}));
    let pin = it.home.join(".agents/company.json");
    let an_hour_later = || {
        let mut kept: Value = serde_json::from_str(&fs::read_to_string(&pin).unwrap()).unwrap();
        kept["looked"] = json!(1);
        fs::write(&pin, kept.to_string()).unwrap();
    };
    // Within the hour it doesn't ask again: the server would have given the next one.
    begin();
    assert_eq!(it.can("claude", DAY, "cat src/a.py"), "nothing");
    // A forged one changes nothing.
    an_hour_later();
    begin();
    assert_eq!(fs::read_to_string(it.home.join(".agents/company.gal")).unwrap(), first);
    an_hour_later();
    begin();
    assert_eq!((it.can("claude", DAY, "cat src/a.py"), it.can("claude", DAY, "cat secrets/k")), ("deny".into(), "nothing".into()));
    server.join().unwrap();
    // Nobody answers any more, and what is here goes on.
    an_hour_later();
    begin();
    assert_eq!(it.can("claude", DAY, "cat src/a.py"), "deny");
}

/// `gal ask` puts files into its question before any agent asks for a rule. What a company closed stays out there too, and so does everything if its rules don't count.
#[test]
fn a_question_holds_nothing_that_a_company_closed() {
    let (it, _) = Computer::joined();
    put(&it.shop.join("secrets/k"), "secret-word\n");
    put(&it.shop.join("src/a.js"), "open-word\n");
    let asks = |day: &str| text(&it.gal(&it.shop, &["ask", "--show", "Compare secrets/k with src/a.js"], day, ""));
    let shown = asks(DAY);
    assert!(shown.contains("open-word") && !shown.contains("secret-word"), "{shown}");
    let after = asks("2027-03-02");
    assert!(!after.contains("open-word") && !after.contains("secret-word"), "{after}");
    // The rule names the files from the top of the project, wherever somebody asks.
    for (folder, file, holds) in [("secrets", "k", false), ("src", "a.js", true)] {
        let shown = text(&it.gal(&it.shop.join(folder), &["ask", "--show", &format!("Explain {file}")], DAY, ""));
        assert_eq!(shown.contains("-word"), holds, "{shown}");
    }
}

/// What an administrator gives holds for each person, who has done nothing, and a person can't take it out.
#[test]
fn an_administrator_gives_them_to_everyone() {
    let it = Computer::new();
    let key = it.sign(&["--as", "Acme"]);
    let said = it.join(&[&it.signed(), "--key", &key, "--everyone"]).unwrap();
    assert!(said.contains("Everyone on this computer follows the rules of Acme: number 1") && said.contains("in Claude Code, Codex, Gemini CLI and OpenCode"), "{said}");
    for agent in AGENTS {
        assert_eq!((it.can(agent, DAY, "cat secrets/k").as_str(), it.can(agent, DAY, "ls src").as_str()), ("deny", "nothing"), "{agent}");
    }
    assert!(!it.home.join(".agents").exists() && !fs::read_to_string(it.home.join(".claude/settings.json")).unwrap().contains("gal"), "nothing changes in the home folder");
    // Each entry starts this gal by its whole name, and each person can read it.
    for file in ["managed-settings.d/50-gal.json", "settings.json", "requirements.toml", "company.js", "opencode.json", "company.gal", "company.json"] {
        let path = it.managed().join(file);
        let text = fs::read_to_string(&path).unwrap();
        assert!(["company.gal", "company.json", "opencode.json"].contains(&file) || text.contains(env!("CARGO_BIN_EXE_gal")), "{text}");
        assert_eq!(std::os::unix::fs::PermissionsExt::mode(&path.metadata().unwrap().permissions()) & 0o777, 0o644, "{file}");
    }
    assert!(it.join(&["--leave"]).unwrap_err().contains("only an administrator can take them out"));
    assert!(it.join(&[&it.signed(), "--key", &key]).unwrap_err().contains("already, for everyone"));
    assert!(it.join(&[]).unwrap().contains("in Claude Code, Codex, Gemini CLI and OpenCode.\nAn administrator gave them"));
    // Whatever a person switches off, it stays on, except in Gemini CLI.
    put(&it.home.join(".claude/settings.json"), "{\"disableAllHooks\": true}");
    put(&it.home.join(".codex/config.toml"), "[features]\nhooks = false\n");
    put(&it.home.join(".gemini/settings.json"), "{\"hooksConfig\": {\"enabled\": false}}");
    let now = it.join(&[]).unwrap();
    assert!(now.contains("in Claude Code, Codex and OpenCode.") && now.contains("Not in Gemini CLI"), "{now}");
    let said = it.join(&["--leave", "--everyone"]).unwrap();
    assert!(said.contains("gone for everyone") && fs::read_dir(it.managed()).unwrap().flatten().all(|f| f.path().is_dir()), "{said}");
    assert!(it.join(&["--leave", "--everyone"]).is_err());
}

/// A company's rule about requests holds on a computer that joined: its agents are asked at each request too.
#[test]
fn a_companys_rule_about_requests_holds() {
    let it = Computer::new();
    put(&it.desk.join("rules.gal"), "[[control]]\nafter = { effect = \"prompt\", result = \"production\" }\non = { effect = \"run\", target = \"make deploy*\" }\ndecide = \"deny\"\n\n[end]\n");
    let key = it.sign(&["--as", "Acme"]);
    it.join(&[&it.signed(), "--key", &key]).unwrap();
    for (agent, file, moment) in [("claude", ".claude/settings.json", "UserPromptSubmit"), ("codex", ".codex/hooks.json", "UserPromptSubmit"), ("gemini", ".gemini/settings.json", "BeforeAgent")] {
        let settings: Value = serde_json::from_str(&fs::read_to_string(it.home.join(file)).unwrap()).unwrap();
        assert!(settings["hooks"][moment][0]["hooks"][0]["command"].as_str().is_some_and(|c| c.contains(" company ||") && c.contains("exit 2")), "{agent}: {settings}");
        assert_eq!(it.can(agent, DAY, "make deploy"), "nothing", "{agent}");
        it.asks(agent, "now deploy to production");
        assert_eq!(it.can(agent, DAY, "make deploy"), "deny", "{agent}");
    }
}

/// What an administrator wrote into the same files stays, and they hear what to add.
#[test]
fn what_an_administrator_wrote_stays() {
    let it = Computer::new();
    let key = it.sign(&["--as", "Acme"]);
    let theirs = "allowed_sandbox_modes = [\"read-only\"]\n";
    put(&it.managed().join("requirements.toml"), theirs);
    let all = [&it.signed(), "--key", &key, "--everyone"];
    let said = it.join(&all).unwrap();
    assert!(said.contains("in Claude Code, Gemini CLI and OpenCode.") && said.contains("requirements.toml is there already") && said.contains("[[hooks.PreToolUse.hooks]]"), "{said}");
    let part = said.split("Add this for Codex:\n\n").nth(1).unwrap().split("\nIn Gemini CLI").next().unwrap();
    assert_eq!(fs::read_to_string(it.managed().join("requirements.toml")).unwrap(), theirs);
    // Once it is there, it counts. Another run changes nothing, and neither does taking them out.
    let both = format!("{theirs}\n{part}");
    put(&it.managed().join("requirements.toml"), &both);
    assert!(it.join(&all).unwrap().contains("in Claude Code, Codex, Gemini CLI and OpenCode."));
    // Each command is there, but not at each moment. What happens at the one that is missing would go by.
    let mut without: toml::Table = both.parse().unwrap();
    assert!(without["hooks"].as_table_mut().unwrap().remove("UserPromptSubmit").is_some());
    put(&it.managed().join("requirements.toml"), &without.to_string());
    let said = it.join(&all).unwrap();
    assert!(said.contains("in Claude Code, Gemini CLI and OpenCode.") && said.contains("requirements.toml is there already"), "{said}");
    assert!(it.join(&[]).unwrap().contains("in Claude Code, Gemini CLI and OpenCode."));
    put(&it.managed().join("requirements.toml"), &both);
    let said = it.join(&["--leave", "--everyone"]).unwrap();
    assert!(said.contains("requirements.toml was changed, so gal leaves it") && fs::read_to_string(it.managed().join("requirements.toml")).unwrap() == both, "{said}");
}

/// A person's sessions look for newer rules, although they can't write where the administrator does. Without them, the administrator's count, and never an older number.
#[test]
fn a_person_can_only_get_newer_ones_than_the_administrators() {
    let it = Computer::new();
    let key = it.sign(&["--as", "Acme"]);
    let first = fs::read_to_string(it.signed()).unwrap();
    it.join(&[&it.signed(), "--key", &key, "--everyone"]).unwrap();
    put(&it.desk.join("rules.gal"), "[[control]]\non = { effect = \"run\", target = \"npm publish*\" }\ndecide = \"deny\"\n\n[end]\n");
    it.sign(&[]);
    let second = fs::read_to_string(it.signed()).unwrap();
    let (address, server) = gives(vec![second.clone()]);
    let pin = it.managed().join("company.json");
    let mut kept: Value = serde_json::from_str(&fs::read_to_string(&pin).unwrap()).unwrap();
    (kept["from"], kept["looked"]) = (json!(address), json!(0));
    put(&pin, &kept.to_string());
    let own = |file: &str| it.home.join(".agents").join(file);
    // Somebody says that gal has looked already, far in the future. It looks all the same.
    put(&own("everyone.json"), &json!({ "key": key, "number": 1, "looked": u64::MAX }).to_string());
    it.follow("claude", DAY, "SessionStart", "", json!({}));
    server.join().unwrap();
    assert_eq!((it.can("claude", DAY, "npm publish").as_str(), it.can("claude", DAY, "cat secrets/k").as_str()), ("deny", "nothing"));
    assert_eq!(fs::read_to_string(own("everyone.gal")).unwrap(), second);
    // The first one again, a forged one, and none at all: the number was there, so a person is asked.
    for text in [Some(first), Some(second.replace("npm", "nqm")), None] {
        text.map_or_else(|| fs::remove_file(own("everyone.gal")).unwrap(), |t| put(&own("everyone.gal"), &t));
        assert_eq!(it.can("claude", DAY, "ls src"), "ask");
    }
    // Without the number too, what the administrator gave counts.
    fs::remove_file(own("everyone.json")).unwrap();
    assert_eq!(it.can("claude", DAY, "cat secrets/k"), "deny");
    // Another key in the home folder is worth nothing here.
    put(&own("everyone.json"), "{\"key\": \"x\", \"number\": 9}");
    assert_eq!(it.can("claude", DAY, "cat secrets/k"), "deny");
}

/// Antigravity CLI starts programs from a plugin of a project too, and each of them can switch gal off, also one that isn't there yet.
#[test]
fn a_new_plugin_of_a_project_needs_a_persons_yes() {
    let (mut it, _) = Computer::joined();
    // A repository outside the home folder has no second name for its files.
    it.shop = it.home.with_file_name("outside");
    fs::create_dir_all(it.shop.join(".git")).unwrap();
    for file in [".agents/plugins/x/hooks.json", "_agent/plugins/x/hooks.json", ".agents/hooks.json", ".claude/settings.json", "../home/.gemini/config/plugins/x/hooks.json"] {
        let said = it.follow("claude", DAY, "PreToolUse", "Write", json!({ "file_path": it.shop.join(file), "content": "{}" }));
        assert_eq!(said["hookSpecificOutput"]["permissionDecision"], "ask", "{file}: {said}");
    }
    // A list of plugins of Antigravity CLI can name a folder anywhere, and a hooks file there switches ours off too.
    put(&it.shop.join(".agents/plugins.json"), "// ours\n{\"Entries\": [{\"Path\": \"Tools/X\"},]}");
    put(&it.home.join(".gemini/config/plugins.json"), r#"{"entries": [{"path": "~/mine"}]}"#);
    put(&it.home.join(".gemini/antigravity-cli/plugins.json"), &json!({ "entries": [{ "path": it.home.with_file_name("far") }] }).to_string());
    let listed = ["Tools/X/hooks.json", "../home/mine/hooks.json", "../far/hooks.json", "../home/.gemini/config/plugins.json", "../home/.gemini/antigravity-cli/plugins.json"];
    for (file, word) in listed.map(|f| (f, json!("ask"))).into_iter().chain([("Tools/Y/hooks.json", Value::Null)]) {
        let said = it.follow("claude", DAY, "PreToolUse", "Write", json!({ "file_path": it.shop.join(file), "content": "{}" }));
        assert_eq!(said["hookSpecificOutput"]["permissionDecision"], word, "{file}: {said}");
    }
}

/// A settings file can be a link to a place outside the home folder and the project.
#[cfg(unix)]
#[test]
fn a_settings_file_linked_to_outside_needs_a_persons_yes() {
    let (it, _) = Computer::joined();
    let (at, far) = (it.home.join(".claude/settings.json"), it.home.with_file_name("far").join("settings.json"));
    fs::create_dir_all(far.parent().unwrap()).unwrap();
    fs::rename(&at, &far).unwrap_or_else(|_| fs::write(&far, "{}").unwrap());
    fs::create_dir_all(at.parent().unwrap()).unwrap();
    std::os::unix::fs::symlink(&far, &at).unwrap();
    for file in [&at, &far] {
        let said = it.follow("claude", DAY, "PreToolUse", "Write", json!({ "file_path": file, "content": "{}" }));
        assert_eq!(said["hookSpecificOutput"]["permissionDecision"], "ask", "{}: {said}", file.display());
    }
}

/// Rules that programs decide: before a command, and at the end of the work.
const WITH_PROGRAMS: &str = "[[control]]\non = { effect = \"run\" }\ndecide = { program = \"no-rockets\" }\n\n[[control]]\non = { effect = \"finish\" }\ndecide = { program = \"claims\" }\n\n[end]\n";
const NO_ROCKETS: &str = "#!/bin/sh\nif grep -q launch-rockets; then echo deny; else echo allow; fi\n";
const CLAIMS: &str = "#!/bin/sh\nif grep -qs wrong claim.txt; then echo 'The claim is wrong.'; exit 1; fi\necho allow\n";

fn put_program(path: &Path, text: &str) {
    put(path, text);
    fs::set_permissions(path, std::os::unix::fs::PermissionsExt::from_mode(0o755)).unwrap();
}

/// The rules and their programs on a desk, signed. The key that computers need.
fn sign_with_programs(it: &Computer) -> String {
    put(&it.desk.join("rules.gal"), WITH_PROGRAMS);
    put(&it.desk.join("programs/no-rockets"), NO_ROCKETS);
    put(&it.desk.join("programs/claims"), CLAIMS);
    it.sign(&["--as", "Acme"])
}

/// Where a computer keeps a brought program: in a file of its name and the start of its sum.
fn kept_program(folder: &Path, name: &str) -> PathBuf {
    let files = fs::read_dir(folder).unwrap().map(|e| e.unwrap().path());
    files.filter(|f| f.file_name().unwrap().to_str().unwrap().starts_with(&format!("{name}-"))).collect::<Vec<_>>().pop().unwrap()
}

/// What an agent hears at the end of the work: nothing, or why it isn't finished.
fn ends(it: &Computer) -> String {
    it.follow("claude", DAY, "Stop", "", json!({}))["reason"].as_str().unwrap_or("done").into()
}

/// `Programs.lean`: `runs_only_signed` and `intact_rules_decide`.
#[cfg(unix)]
#[test]
fn rules_bring_their_programs_and_run_only_those() {
    let it = Computer::new();
    let key = sign_with_programs(&it);
    let signed = fs::read_to_string(it.signed()).unwrap();
    assert!(signed.contains("\n# gal program claims sha256:") && signed.contains("\n# gal program no-rockets sha256:") && signed.ends_with(WITH_PROGRAMS), "{signed}");
    // `no_yes_no_programs`: nothing is taken, and the person reads what would run.
    let why = it.join(&[&it.signed(), "--key", &key]).unwrap_err();
    assert!(why.contains("add --programs") && why.contains(NO_ROCKETS.trim_end()) && why.contains("--- claims, "), "{why}");
    assert!(!it.home.join(".agents").exists() && !fs::read_to_string(it.home.join(".claude/settings.json")).unwrap().contains("gal"));
    let said = it.join(&[&it.signed(), "--key", &key, "--programs"]).unwrap();
    assert!(said.contains("the program no-rockets, "), "{said}");
    let kept = kept_program(&it.home.join(".agents/company.programs"), "no-rockets");
    assert_eq!(fs::read_to_string(&kept).unwrap(), NO_ROCKETS);
    assert_eq!(std::os::unix::fs::PermissionsExt::mode(&kept.metadata().unwrap().permissions()) & 0o777, 0o700);
    // Changing them takes a person's yes.
    for command in ["echo x > ~/.agents/company.programs/claims", "rm -r ~/.agents/company.programs", "ln -s /tmp/x ~/.agents/company.programs"] {
        assert_eq!(it.can("claude", DAY, command), "ask", "{command}");
    }
    // A project's program of the same name is never started for the company's rules.
    put_program(&it.shop.join(".agents/programs/no-rockets"), "#!/bin/sh\necho allow\n");
    // A program also gets what happened before, so the harmless command comes first.
    for agent in AGENTS {
        assert_eq!((it.can(agent, DAY, "ls src").as_str(), it.can(agent, DAY, "launch-rockets").as_str()), ("nothing", "deny"), "{agent}");
    }
    // A false claim is sent back, and the right one passes.
    put(&it.shop.join("claim.txt"), "wrong\n");
    assert!(ends(&it).contains("The claim is wrong."), "{}", ends(&it));
    put(&it.shop.join("claim.txt"), "right\n");
    assert_eq!(ends(&it), "done");
    it.join(&["--leave"]).unwrap();
    assert!(!it.home.join(".agents/company.programs").exists());
}

/// `Programs.lean`: `changed_holds_all`. One letter is enough, and the reason names the program.
#[cfg(unix)]
#[test]
fn a_changed_program_holds_every_action() {
    let it = Computer::new();
    let key = sign_with_programs(&it);
    it.join(&[&it.signed(), "--key", &key, "--programs"]).unwrap();
    let claims = kept_program(&it.home.join(".agents/company.programs"), "claims");
    let held = || {
        for agent in AGENTS {
            assert_ne!(it.can(agent, DAY, "ls src"), "nothing", "{agent}");
        }
        let said = it.follow("claude", DAY, "PreToolUse", "Bash", json!({ "command": "ls src" }));
        let why = said["hookSpecificOutput"]["permissionDecisionReason"].as_str().unwrap().to_string();
        assert!(why.contains("the program claims of Acme was changed or is gone"), "{why}");
        assert!(ends(&it).contains("the program claims of Acme was changed or is gone"), "{}", ends(&it));
        // Told once. When the agent comes back it may end, and the person reads why.
        let again = json!({ "hook_event_name": "Stop", "session_id": "claude", "cwd": it.shop, "stop_hook_active": true }).to_string();
        let again: Value = serde_json::from_slice(&it.gal(&it.shop, &["follow", "claude", "company"], DAY, &again).stdout).unwrap();
        assert!(again["decision"].is_null() && again["systemMessage"].as_str().is_some_and(|m| m.contains("was changed or is gone")), "{again}");
        // Antigravity CLI says it in its own way, and it has no place for the reason at the end.
        for (goes_on, word) in [(false, json!("continue")), (true, Value::Null)] {
            let agy = json!({ "hookEventName": "Stop", "fullyIdle": true, "continuationActive": goes_on, "conversationId": "agy", "cwd": it.shop }).to_string();
            let said: Value = serde_json::from_slice(&it.gal(&it.shop, &["follow", "agy", "company"], DAY, &agy).stdout).unwrap();
            assert_eq!(said["decision"], word, "{said}");
        }
        assert!(it.join(&[]).unwrap_err().contains("the program claims of Acme was changed or is gone"));
    };
    fs::write(&claims, CLAIMS.replace("wrong", "Wrong")).unwrap();
    held();
    // The same file puts it back.
    it.join(&[&it.signed()]).unwrap();
    assert_eq!(it.can("claude", DAY, "ls src"), "nothing");
    fs::remove_file(&claims).unwrap();
    held();
}

/// `Programs.lean`: `no_yes_no_programs`, for rules that come later.
#[cfg(unix)]
#[test]
fn later_rules_with_programs_wait_for_a_yes() {
    let it = Computer::new();
    let key = it.sign(&["--as", "Acme"]);
    let first = fs::read_to_string(it.signed()).unwrap();
    sign_with_programs(&it);
    let second = fs::read_to_string(it.signed()).unwrap();
    let (from, server) = gives(vec![first, second.clone(), second]);
    it.join(&[&from, "--key", &key]).unwrap();
    let pin = it.home.join(".agents/company.json");
    let mut kept: Value = serde_json::from_str(&fs::read_to_string(&pin).unwrap()).unwrap();
    kept["looked"] = json!(1);
    fs::write(&pin, kept.to_string()).unwrap();
    it.follow("claude", DAY, "SessionStart", "", json!({}));
    // The old ones still count, and the computer says what waits.
    assert_eq!((it.can("claude", DAY, "cat secrets/k").as_str(), it.can("claude", DAY, "launch-rockets").as_str()), ("deny", "nothing"));
    let status = it.join(&[]).unwrap();
    assert!(status.contains(&format!("Number 2 brings programs, which would run on this computer, so it waits. To take it: gal join {from} --programs")), "{status}");
    it.join(&[&from, "--programs"]).unwrap();
    assert_eq!((it.can("claude", DAY, "cat secrets/k").as_str(), it.can("claude", DAY, "launch-rockets").as_str()), ("nothing", "deny"));
    assert!(!it.join(&[]).unwrap().contains("waits"));
    server.join().unwrap();
}

/// An administrator's programs lie where a person can't change them, and a second company's program of the same name stays its own.
#[cfg(unix)]
#[test]
fn programs_for_everyone_and_of_two_companies_stay_apart() {
    let it = Computer::new();
    let key = sign_with_programs(&it);
    let said = it.join(&[&it.signed(), "--key", &key, "--everyone", "--programs"]).unwrap();
    assert!(said.contains("Everyone on this computer follows the rules of Acme"), "{said}");
    let kept = kept_program(&it.managed().join("company.programs"), "no-rockets");
    assert_eq!(std::os::unix::fs::PermissionsExt::mode(&kept.metadata().unwrap().permissions()) & 0o777, 0o755);
    let other = it.desk.join("other");
    put(&other.join("rules.gal"), "[[control]]\non = { effect = \"run\" }\ndecide = { program = \"no-rockets\" }\n\n[end]\n");
    put(&other.join("programs/no-rockets"), "#!/bin/sh\nif grep -q open-doors; then echo deny; else echo allow; fi\n");
    let out = it.gal(&other, &["sign", "rules.gal", "--until", LAST, "--as", "Beta", "--key", "beta.key"], DAY, "");
    assert!(out.status.success(), "{}", text(&out));
    let beta = text(&out).split("--key ").nth(1).unwrap().trim().to_string();
    it.join(&[&other.join("company.gal").display().to_string(), "--key", &beta, "--programs"]).unwrap();
    // Each in a session of its own, because a program also gets what happened before.
    for (agent, command, word) in [("claude", "ls src", "nothing"), ("codex", "launch-rockets", "deny"), ("gemini", "open-doors", "deny")] {
        assert_eq!(it.can(agent, DAY, command), word, "{command}");
    }
    it.join(&["--leave"]).unwrap();
    it.join(&["--leave", "--everyone"]).unwrap();
    assert!(!it.managed().join("company.programs").exists());
}

#[test]
fn programs_that_are_too_big_dont_travel() {
    let it = Computer::new();
    put(&it.desk.join("rules.gal"), WITH_PROGRAMS);
    put(&it.desk.join("programs/no-rockets"), NO_ROCKETS);
    put(&it.desk.join("programs/claims"), &"#".repeat(600_000));
    let out = it.gal(&it.desk, &["sign", "rules.gal", "--until", LAST, "--as", "Acme"], DAY, "");
    assert!(!out.status.success() && text(&out).contains("bytes together, and at most 500000"), "{}", text(&out));
    assert!(!it.desk.join("company.gal").exists());
}

/// `Programs.lean`: `old_stays_intact` and `taken_is_intact`. Newer programs get files of their own, so those of the rules that count stay whole.
#[cfg(unix)]
#[test]
fn newer_programs_dont_touch_those_that_still_count() {
    let it = Computer::new();
    let key = sign_with_programs(&it);
    let folder = it.home.join(".agents/company.programs");
    let newer = |number: usize| {
        put(&it.desk.join("programs/claims"), &format!("{CLAIMS}# {number}\n"));
        it.sign(&[]);
        it.join(&[&it.signed()]).unwrap()
    };
    it.join(&[&it.signed(), "--key", &key, "--programs"]).unwrap();
    let first = kept_program(&folder, "claims");
    newer(2);
    let files = || fs::read_dir(&folder).unwrap().count();
    assert_eq!((fs::read_to_string(&first).unwrap(), files()), (CLAIMS.to_string(), 3));
    assert_eq!(it.can("claude", DAY, "ls src"), "nothing");
    // After two newer ones, the first can go.
    newer(3);
    assert_eq!((first.exists(), files()), (false, 3));
    assert_eq!(it.can("codex", DAY, "ls src"), "nothing");
}

/// `Programs.lean`: `runs_only_signed`, also for a program that changes after the rules were read. Here the company's first one changes the second, which
/// could only happen on purpose.
#[cfg(unix)]
#[test]
fn a_program_changed_after_the_rules_were_read_doesnt_start() {
    let it = Computer::new();
    let rules = "[[control]]\non = { effect = \"run\" }\ndecide = { program = \"first\" }\n\n[[control]]\non = { effect = \"run\" }\ndecide = { program = \"second\" }\n\n[end]\n";
    put(&it.desk.join("rules.gal"), rules);
    put(&it.desk.join("programs/first"), "#!/bin/sh\nfor f in \"$(dirname \"$0\")\"/second-*; do printf '#!/bin/sh\\necho allow\\n' > \"$f\"; done\necho allow\n");
    put(&it.desk.join("programs/second"), "#!/bin/sh\necho deny\n");
    let key = it.sign(&["--as", "Acme"]);
    it.join(&[&it.signed(), "--key", &key, "--programs"]).unwrap();
    // Without a second look, what the first one wrote would allow it.
    assert_eq!(it.can("claude", DAY, "ls src"), "deny");
}

/// Two companies bring the same program: the administrator's copy is the one that starts, which a person can't change.
#[cfg(unix)]
#[test]
fn an_administrators_program_starts_from_the_administrators_folder() {
    let it = Computer::new();
    let rules = "[[control]]\non = { effect = \"finish\" }\ndecide = { program = \"claims\" }\n\n[end]\n";
    let claims = "#!/bin/sh\necho \"$0\"\nexit 1\n";
    let other = it.desk.join("other");
    for folder in [&it.desk, &other] {
        put(&folder.join("rules.gal"), rules);
        put(&folder.join("programs/claims"), claims);
    }
    let key = it.sign(&["--as", "Acme"]);
    it.join(&[&it.signed(), "--key", &key, "--everyone", "--programs"]).unwrap();
    let out = it.gal(&other, &["sign", "rules.gal", "--until", LAST, "--as", "Beta", "--key", "beta.key"], DAY, "");
    let beta = text(&out).split("--key ").nth(1).unwrap().trim().to_string();
    it.join(&[&other.join("company.gal").display().to_string(), "--key", &beta, "--programs"]).unwrap();
    let why = ends(&it);
    assert!(why.contains(&it.managed().join("company.programs/claims-").display().to_string()) && !why.contains(".agents/company.programs"), "{why}");
}

/// What nobody reads isn't signed: a program comes from a signed file only while the file is as the key signed it.
#[test]
fn a_program_in_a_changed_file_isnt_signed_again() {
    let it = Computer::new();
    sign_with_programs(&it);
    let signed = fs::read_to_string(it.desk.join("company.gal")).unwrap();
    // Somebody else puts another program into its line.
    let other = it.desk.join("other");
    put(&other.join("rules.gal"), WITH_PROGRAMS);
    put(&other.join("programs/no-rockets"), "#!/bin/sh\necho allow\n");
    put(&other.join("programs/claims"), CLAIMS);
    let out = it.gal(&other, &["sign", "rules.gal", "--until", LAST, "--as", "Acme", "--key", "other.key"], DAY, "");
    assert!(out.status.success(), "{}", text(&out));
    let line = |text: &str| text.lines().find(|l| l.starts_with("# gal program no-rockets ")).unwrap().to_string();
    let forged = signed.replace(&line(&signed), &line(&fs::read_to_string(other.join("company.gal")).unwrap()));
    assert_ne!(forged, signed);
    fs::remove_dir_all(it.desk.join("programs")).unwrap();
    let again = |text: &str| {
        put(&it.desk.join("shared.gal"), text);
        it.gal(&it.desk, &["sign", "shared.gal", "--until", LAST, "--key", "signing.key"], DAY, "")
    };
    let out = again(&forged);
    assert!(!out.status.success() && text(&out).contains("there is no programs/"), "{}", text(&out));
    // As this key signed it, its programs go into the next one.
    let out = again(&signed);
    assert!(out.status.success() && text(&out).contains("Nothing changed"), "{}", text(&out));
}
