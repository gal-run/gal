//! The four commands, run as programs on made-up projects. The first tests are the rules of question 015 for what a person meets first.

use serde_json::Value;
use std::fs;
use std::io::{Read, Write};
use std::net::TcpListener;
use std::path::Path;
use std::process::{Command, Output, Stdio};
use tempfile::TempDir;

const BIN: &str = env!("CARGO_BIN_EXE_gal");

const SKILL: &str = "---\nname: deploy\ndescription: how we deploy\n---\nSteps.\n";

const SMALL: &[(&str, &str)] = &[("AGENTS.md", "Run the tests.\n"), ("README.md", "x\n")];

/// One fault of every kind that the scan looks for.
const FAULTS: &[(&str, &str)] = &[
    ("CLAUDE.md", "Use tabs.\nSee @docs/gone.md\n"),
    ("AGENTS.md", "Run the tests.\n"),
    ("AGENTS.override.md", "Only this.\n"),
    ("api/AGENTS.md", "x\n"),
    ("GEMINI.md", "x\n"),
    (".cursor/rules/style.mdc", "x\n"),
    (".github/copilot-instructions.md", "x\n"),
    (".claude/skills/deploy/SKILL.md", SKILL),
    (".claude/skills/bad/SKILL.md", "Steps without a head.\n"),
    (".claude/commands/ship.md", "x\n"),
    (".claude/settings.json", "{\"permissions\": {\"deny\": [\"Read(./.env)\", \"Bash(git push:*)\"]}, \"hooks\": {\"PreToolUse\": [{\"hooks\": [{\"command\": \"$CLAUDE_PROJECT_DIR/.claude/hooks/gone.sh\"}]}]}}"),
    (".mcp.json", "{\"mcpServers\": {},}\n"),
    (".codex/config.toml", "model = \n"),
    (".env", "KEY=made-up\n"),
    ("server.pem", "made-up\n"),
    (".env.example", "KEY=\n"),
];

/// A project of its own: the folder for temporary files may be inside another repository.
fn tree(files: &[(&str, &str)]) -> TempDir {
    let dir = tempfile::tempdir().unwrap();
    fs::create_dir(dir.path().join(".git")).unwrap();
    for (rel, content) in files {
        put(dir.path(), rel, content);
    }
    dir
}

fn put(root: &Path, rel: &str, content: &str) {
    let abs = root.join(rel);
    fs::create_dir_all(abs.parent().unwrap()).unwrap();
    fs::write(abs, content).unwrap();
}

/// Runs `gal` in a folder, with only these programs on the computer.
fn gal(root: &Path, programs: &Path, args: &[&str]) -> Output {
    Command::new(BIN).env_clear().env("PATH", programs).env("HOME", programs).current_dir(root).stdin(Stdio::null()).args(args).output().unwrap()
}

fn out(o: &Output) -> String {
    String::from_utf8_lossy(&o.stdout).into_owned()
}

fn err(o: &Output) -> String {
    String::from_utf8_lossy(&o.stderr).into_owned()
}

/// A folder of programs, each a small shell script.
fn programs(list: &[(&str, &str)]) -> TempDir {
    let dir = tempfile::tempdir().unwrap();
    for (name, script) in list {
        let path = dir.path().join(name);
        fs::write(&path, format!("#!/bin/sh\nPATH=/usr/bin:/bin\n{script}\n")).unwrap();
        #[cfg(unix)]
        fs::set_permissions(&path, std::os::unix::fs::PermissionsExt::from_mode(0o755)).unwrap();
    }
    dir
}

const SANDBOX: [(&str, &str); 2] = [("bwrap", ""), ("socat", "")];

#[test]
fn the_first_answer_fits_a_window_of_80_by_24_and_speaks_plainly() {
    let none = programs(&[]);
    for files in [SMALL, FAULTS, &[("README.md", "x\n")]] {
        let dir = tree(files);
        for args in [&["scan"][..], &["scan", "--for", "gemini-cli", "--for", "kiro", "--for", "zed"], &["--help"], &[]] {
            let text = out(&gal(dir.path(), none.path(), args));
            assert!(!text.is_empty() && text.lines().count() <= 23, "{args:?}: {} lines\n{text}", text.lines().count());
            // A command to type may be longer: it can't be cut.
            let wide: Vec<&str> = text.lines().filter(|l| l.chars().count() > 80).collect();
            assert!(wide.is_empty(), "{wide:?}");
            for word in ["question", "harness", "effect", "trigger", "precedence", "scope", "guidance", "001", "schema"] {
                assert!(!text.to_lowercase().contains(word), "{word}: {text}");
            }
        }
    }
}

#[test]
fn every_fault_is_found_and_says_what_to_do() {
    let dir = tree(FAULTS);
    let text = out(&gal(dir.path(), programs(&[]).path(), &["scan", "--all", "--for", "codex"]));
    for wanted in [
        ".codex/config.toml can't be read",
        ".mcp.json can't be read",
        "A hook starts .claude/hooks/gone.sh, which isn't there.",
        ".claude/skills/bad/SKILL.md has no name and no description.",
        "CLAUDE.md pulls in docs/gone.md, which isn't there.",
        ".env is locked in name only: a script in Claude Code still opens it.\n    gal lock .env\n",
        "server.pem has no lock in Claude Code and Codex.\n    gal lock server.pem\n",
        "Claude Code doesn't read AGENTS.md.\n    echo '@AGENTS.md' >> CLAUDE.md\n",
        "read .claude/skills.\n    mkdir -p .agents && ln -s ../.claude/skills .agents/skills\n",
        "AGENTS.override.md hides AGENTS.md from Codex.",
    ] {
        assert!(text.contains(wanted), "{wanted}\n{text}");
    }
    // A file for one agent is no fault for another that has its own.
    assert!(!text.contains("read GEMINI.md") && !text.contains("read .cursor/rules"), "{text}");
    assert!(!text.contains(".env.example"), "an example is there to be read: {text}");
    let json: Value = serde_json::from_str(&out(&gal(dir.path(), programs(&[]).path(), &["scan", "--json"]))).unwrap();
    for fix in json["fixes"].as_array().unwrap() {
        assert!(fix["do"].as_str().is_some_and(|d| d.len() > 5), "{fix}");
    }
}

/// What 782 public projects taught us: a false alarm costs more than a fault that isn't told.
#[test]
fn what_is_no_fault_is_not_told() {
    let none = programs(&[]);
    let scan = |files: &[(&str, &str)]| out(&gal(tree(files).path(), none.path(), &["scan", "--all", "--for", "claude"]));
    let text = "Run the tests.\n";
    for (name, claude) in [
        ("CLAUDE.md", "@./AGENTS.md\n"), ("CLAUDE.md", "\u{feff}@AGENTS.md\n"), ("CLAUDE.md", "@docs/rules.md\n"), ("CLAUDE.md", "Run  the tests."),
        (".claude/CLAUDE.md", "@../AGENTS.md\n"), (".claude/CLAUDE.md", "@../AGENTS.md\n\nMore.\n"), (".claude/CLAUDE.md", text),
    ] {
        let seen = scan(&[("AGENTS.md", text), ("docs/rules.md", "@../AGENTS.md\n"), (name, claude)]);
        assert!(seen.contains("AGENTS.md                       yes\n") && seen.contains("Nothing to fix."), "{name} {claude:?}: {seen}");
    }
    for name in ["CLAUDE.md", ".claude/CLAUDE.md"] {
        let seen = scan(&[("AGENTS.md", text), (name, "Read AGENTS.md before any task.\n")]);
        assert!(seen.contains("AGENTS.md                       partly\n") && seen.contains("the model decides whether to open it") && seen.contains("Nothing to fix."), "{name}: {seen}");
    }
    let settings = r#"{"permissions": {"deny": ["Read(node_modules/**)", "Read(./package-lock.json)", "Read(.venv-uv/**)", "Bash(git push --force *)"]}}"#;
    let seen = scan(&[("CLAUDE.md", text), (".claude/settings.json", settings)]);
    assert!(seen.contains("Nothing to fix.") && seen.contains("written another way") && !seen.contains("name only"), "{seen}");
    // Everything that AGENTS.md says is in CLAUDE.md too, which says more. And the other way round, for Codex.
    let more = "Run the tests.\n\nUse tabs.\n";
    for files in [[("AGENTS.md", text), ("CLAUDE.md", more)], [("AGENTS.md", more), ("CLAUDE.md", "@AGENTS.md\nUse tabs.\n")], [("AGENTS.md", text), (".claude/CLAUDE.md", text)]] {
        let seen = out(&gal(tree(&files).path(), none.path(), &["scan", "--all", "--for", "claude", "--for", "codex"]));
        assert!(!seen.contains("read AGENTS.md") && !seen.contains("AGENTS.md                       no"), "{files:?}: {seen}");
    }
    // The same skill in both folders reaches both agents. Another text under the same name doesn't.
    let skill = |last: &str| format!("---\nname: deploy\ndescription: how we deploy\n---\n{last}\n");
    for (second, wanted) in [("Steps.", true), ("Other steps.", false)] {
        let files = tree(&[("AGENTS.md", text), ("CLAUDE.md", "@AGENTS.md\n"), (".claude/skills/deploy/SKILL.md", &skill("Steps.")), (".agents/skills/deploy/SKILL.md", &skill(second))]);
        let seen = out(&gal(files.path(), none.path(), &["scan", "--all", "--for", "claude", "--for", "codex"]));
        assert_eq!(seen.contains("Nothing to fix."), wanted, "{seen}");
    }
    // The real faults beside them are still told.
    for (name, claude, wanted) in [("CLAUDE.md", "Mine.\n", "Claude Code doesn't read AGENTS.md."), (".claude/CLAUDE.md", "@AGENTS.md\n", ".claude/CLAUDE.md pulls in AGENTS.md, which isn't there."), ("CLAUDE.md", "@../../AGENTS.md\n", "pulls in ../../AGENTS.md, which isn't there.")] {
        let seen = scan(&[("AGENTS.md", text), (name, claude)]);
        assert!(seen.contains(wanted), "{wanted}: {seen}");
    }
}

#[test]
fn check_is_for_a_pipeline() {
    let none = programs(&[]);
    let (good, bad) = (tree(SMALL), tree(FAULTS));
    assert_eq!(gal(good.path(), none.path(), &["scan", "--check"]).status.code(), Some(0));
    assert_eq!(gal(bad.path(), none.path(), &["scan", "--check"]).status.code(), Some(1));
    assert_eq!(gal(bad.path(), none.path(), &["scan"]).status.code(), Some(0));
}

#[test]
fn a_file_that_ends_after_an_agents_limit_is_told() {
    let long = "x".repeat(40_000);
    let dir = tree(&[("AGENTS.md", &long)]);
    let text = out(&gal(dir.path(), programs(&[]).path(), &["scan"]));
    assert!(text.contains("AGENTS.md is too long for Codex: the end never arrives."), "{text}");
    assert!(text.contains("AGENTS.md                       yes            partly\n"), "{text}");
}

#[test]
fn a_file_above_the_project_that_stops_agents_md_is_told() {
    let none = programs(&[]);
    let home = tree(&[("work/shop/AGENTS.md", "Run the tests.\n"), (".claude/CLAUDE.md", "Mine.\n")]);
    let shop = home.path().join("work/shop");
    let scan = || out(&Command::new(BIN).env_clear().env("PATH", none.path()).env("HOME", home.path().canonicalize().unwrap()).current_dir(&shop).arg("scan").output().unwrap());
    // The person's own file stops nothing.
    assert!(scan().contains("AGENTS.md                       yes            yes\n"), "{}", scan());
    for name in ["CLAUDE.md", "CLAUDE.local.md", ".claude/CLAUDE.md"] {
        put(&home.path().join("work"), name, "x\n");
        let text = scan();
        assert!(text.contains("AGENTS.md                       no             yes\n"), "{name}: {text}");
        assert!(text.contains(&format!("A {name} in a folder above keeps Claude Code from AGENTS.md.\n    echo '@AGENTS.md' > CLAUDE.md\n")), "{name}: {text}");
        fs::remove_file(home.path().join("work").join(name)).unwrap();
    }
    put(&home.path().join("work"), "CLAUDE.md", "x\n");
    put(&shop, "CLAUDE.md", "@AGENTS.md\n");
    assert!(scan().contains("AGENTS.md                       yes\n") && scan().contains("Nothing to fix."), "{}", scan());
}

#[test]
fn a_limit_is_only_something_to_fix_when_you_can() {
    let dir = tree(&[("AGENTS.md", "x\n")]);
    let copilot = out(&gal(dir.path(), programs(&[("codex", ""), ("copilot", "")]).path(), &["scan"]));
    assert!(copilot.contains("yes            partly\n") && copilot.contains("Nothing to fix.\nWhy partly: gal scan --all\n"), "{copilot}");
    let gemini = || out(&gal(dir.path(), programs(&[("codex", ""), ("gemini", "")]).path(), &["scan"]));
    assert!(gemini().contains("1 to fix\n  Gemini CLI reads AGENTS.md only when its settings name it.\n    Name it under context.fileName in .gemini/settings.json.\n"), "{}", gemini());
    for named in ["\"AGENTS.md\"", "[\"GEMINI.md\", \"AGENTS.md\"]"] {
        put(dir.path(), ".gemini/settings.json", &format!("{{\"context\": {{\"fileName\": {named}}}}}"));
        assert!(gemini().contains("yes            yes\n") && gemini().contains("Nothing to fix."), "{}", gemini());
    }
}

#[test]
fn a_personal_file_that_stops_agents_md_is_told() {
    for name in ["CLAUDE.local.md", ".claude/CLAUDE.md"] {
        let dir = tree(&[("AGENTS.md", "x\n"), (name, "Mine.\n")]);
        let text = out(&gal(dir.path(), programs(&[]).path(), &["scan"]));
        assert!(text.contains(&format!("{name} keeps Claude Code from AGENTS.md.\n    echo '@AGENTS.md' > CLAUDE.md\n")), "{text}");
    }
}

#[test]
fn a_less_common_file_is_shown_by_its_own_path() {
    let none = programs(&[]);
    let dir = tree(&[(".claude/CLAUDE.md", "x\n")]);
    let text = out(&gal(dir.path(), none.path(), &["scan", "--for", "codex"]));
    assert!(text.contains(".claude/CLAUDE.md               yes            no\n"), "{text}");
    assert!(text.contains("mv .claude/CLAUDE.md AGENTS.md && echo '@AGENTS.md' > CLAUDE.md"), "{text}");
    let dir = tree(&[("CLAUDE.local.md", "x\n"), ("AGENTS.override.md", "x\n")]);
    let text = out(&gal(dir.path(), none.path(), &["scan"]));
    assert!(text.contains("AGENTS.override.md              no             yes\n  CLAUDE.local.md                 yes            no\n"), "{text}");
}

#[test]
fn what_codex_reads_beside_its_documentation_is_told() {
    let dir = tree(&[(".codex/skills/deploy/SKILL.md", SKILL), ("GEMINI.md", "x\n")]);
    let report: Value = serde_json::from_str(&out(&gal(dir.path(), programs(&[]).path(), &["scan", "--json"]))).unwrap();
    let answer = |file: &str| report["arrives"].as_array().unwrap().iter().find(|r| r["name"] == file).unwrap()["agents"]["openai-codex"]["answer"].clone();
    assert_eq!((answer(".codex/skills"), answer("GEMINI.md")), ("yes".into(), "no".into()));
}

#[test]
fn your_agents_are_those_set_up_here_installed_or_asked_for() {
    let names = |files: &[(&str, &str)], there: &[(&str, &str)], args: &[&str]| -> Vec<String> {
        let dir = tree(files);
        let o = gal(dir.path(), programs(there).path(), &[&["scan", "--json"], args].concat());
        let v: Value = serde_json::from_str(&out(&o)).unwrap();
        v["agents"].as_array().unwrap().iter().map(|a| a["name"].as_str().unwrap().to_string()).collect()
    };
    assert_eq!(names(&[("CLAUDE.md", "x")], &[], &[]), ["Claude Code"]);
    assert_eq!(names(&[("CLAUDE.md", "x")], &[("codex", "")], &[]), ["Claude Code", "Codex"]);
    assert_eq!(names(&[("CLAUDE.md", "x"), ("GEMINI.md", "x")], &[], &["--for", "Kiro"]), ["Claude Code", "Gemini CLI", "Kiro"]);
    assert_eq!(names(SMALL, &[], &[]), ["Claude Code", "Codex"], "nobody is named by AGENTS.md, so the two stand in");
}

/// What the scan makes of the study's words, for all 27 agents. A change here is read line by line against the study's table.
#[test]
fn what_arrives_at_each_of_the_27_agents() {
    let files = ["AGENTS.md", ".claude/rules/a.md", ".claude/skills/x/SKILL.md", ".claude/commands/a.md", ".claude/agents/a.md", ".cursor/rules/a.mdc", ".github/copilot-instructions.md", "GEMINI.md", ".mcp.json", ".kiro/steering/a.md"];
    let files: Vec<(&str, &str)> = files.iter().map(|f| (*f, if f.ends_with("json") { "{}" } else { SKILL })).collect();
    let (with, claude, shared) = (tree(&files), tree(&[("CLAUDE.md", "x\n")]), tree(&[(".agents/skills/x/SKILL.md", SKILL)]));
    let json = |dir: &TempDir| -> Value { serde_json::from_str(&out(&gal(dir.path(), programs(&[]).path(), &["scan", "--json"]))).unwrap() };
    let reports = [json(&claude), json(&with), json(&shared)];
    let rows: Vec<&Value> = reports.iter().flat_map(|r| r["arrives"].as_array().unwrap()).collect();
    let mut text = String::new();
    for row in rows {
        text += &format!("{}\n", row["name"].as_str().unwrap());
        for answer in ["yes", "partly", "no", "not known"] {
            let agents = row["agents"].as_object().unwrap().iter().filter(|(_, c)| c["answer"] == answer).map(|(id, _)| id.as_str());
            text += &format!("  {answer:<10}{}\n", agents.collect::<Vec<_>>().join(" ")).replace("          \n", "\n");
        }
    }
    assert_eq!(text, include_str!("golden/arrives.txt"), "\n{text}");
}

#[test]
fn a_lock_is_written_for_both_agents_and_taken_out_again() {
    let dir = tree(&[("CLAUDE.md", "x\n"), ("private/pay.txt", "made-up"), (".codex/config.toml", "model = \"x\"\n"), (".claude/settings.json", "{\"model\": \"opus\"}\n")]);
    let there = programs(&SANDBOX);
    let o = gal(dir.path(), there.path(), &["lock", "./private/"]);
    assert!(o.status.success(), "{}", err(&o));
    // On a computer that ignores a project's rules, both commands promise less.
    let aside = out(&o).contains("Still open: this computer's managed settings");
    let (what, claude) = if aside { ("No command or script", "partly") } else { ("No tool, command or script", "yes") };
    assert!(out(&o).starts_with(&format!("private is locked. {what} of your agents opens it.\n  Written: .claude/settings.json and .codex/config.toml\n")), "{}", out(&o));
    let scan: Value = serde_json::from_str(&out(&gal(dir.path(), there.path(), &["scan", "--json"]))).unwrap();
    let row = &scan["holds"][0];
    assert_eq!((&row["name"], &row["agents"]["claude-code"]["answer"], &row["agents"]["openai-codex"]["answer"]), (&"private".into(), &claude.into(), &"yes".into()));
    assert_eq!(row["agents"]["kiro"]["answer"], "not known", "an agent whose settings aren't read is never said to hold");
    let settings: Value = serde_json::from_str(&fs::read_to_string(dir.path().join(".claude/settings.json")).unwrap()).unwrap();
    assert_eq!(settings["model"], "opus");
    let o = gal(dir.path(), there.path(), &["lock", "private", "--remove"]);
    assert!(out(&o).starts_with("private is open again."), "{}", err(&o));
    assert_eq!(fs::read_to_string(dir.path().join(".codex/config.toml")).unwrap(), "model = \"x\"\n");
}

#[test]
fn a_lock_that_would_not_hold_is_refused_and_nothing_changes() {
    let files = [("CLAUDE.md", "x\n"), ("private/pay.txt", "made-up")];
    let refused = |more: &[(&str, &str)], there: &[(&str, &str)], args: &[&str], why: &str| {
        let dir = tree(&[&files, more].concat());
        let before = fs::read_to_string(dir.path().join(".claude/settings.json")).ok();
        let o = gal(dir.path(), programs(there).path(), &[&["lock"], args].concat());
        assert_eq!(o.status.code(), Some(1), "{args:?}: {}", out(&o));
        assert!(err(&o).contains(why) && err(&o).ends_with("Nothing was changed.\n"), "{why}: {}", err(&o));
        assert_eq!(fs::read_to_string(dir.path().join(".claude/settings.json")).ok(), before);
        assert!(!dir.path().join(".codex").exists() || !more.is_empty());
    };
    refused(&[], &SANDBOX, &["gone.txt"], "gone.txt doesn't exist yet");
    refused(&[], &SANDBOX, &["../other"], "isn't inside this project");
    refused(&[], &SANDBOX, &["."], "isn't inside this project");
    refused(&[], &SANDBOX, &[".claude"], "belongs to the agent");
    refused(&[(".claude/settings.json", "{,}")], &SANDBOX, &["private"], ".claude/settings.json: line 1 isn't valid JSON");
    refused(&[(".claude/settings.local.json", "{\"sandbox\": {}}")], &SANDBOX, &["private"], "take \"sandbox\" out of it first");
    // Neither file changes when only the second one can't be made.
    refused(&[(".codex/config.toml", "default_permissions = \"mine\"\n")], &SANDBOX, &["private"], "already chooses permissions of its own");
    #[cfg(target_os = "linux")]
    refused(&[], &[], &["private"], "sudo apt install bubblewrap socat");
}

#[test]
#[cfg(unix)]
fn a_lock_is_never_written_through_a_link() {
    let elsewhere = tree(&[("settings.json", "{}"), ("config.toml", "")]);
    for (link, to) in [(".claude", ""), (".codex", ""), (".claude/settings.json", "settings.json"), (".codex/config.toml", "config.toml")] {
        let dir = tree(&[("private/pay.txt", "made-up")]);
        fs::create_dir_all(dir.path().join(link).parent().unwrap()).unwrap();
        std::os::unix::fs::symlink(elsewhere.path().join(to), dir.path().join(link)).unwrap();
        let o = gal(dir.path(), programs(&SANDBOX).path(), &["lock", "private"]);
        assert!(o.status.code() == Some(1) && err(&o).contains("is a link: write the lock where it leads"), "{link}: {}{}", out(&o), err(&o));
        assert_eq!((fs::read_to_string(elsewhere.path().join("settings.json")).unwrap(), fs::read_to_string(elsewhere.path().join("config.toml")).unwrap()), ("{}".into(), String::new()), "{link}");
    }
}

#[test]
fn codex_may_not_change_what_claude_code_goes_by() {
    let dir = tree(&[("CLAUDE.md", "x\n"), (".codex/config.toml", ""), ("private/pay.txt", "made-up")]);
    assert!(gal(dir.path(), programs(&SANDBOX).path(), &["lock", "private"]).status.success());
    // The whole folder: a personal file there wins over the lock, even one that doesn't exist yet.
    let text = fs::read_to_string(dir.path().join(".codex/config.toml")).unwrap();
    assert!(text.contains("\".claude\" = \"read\""), "{text}");
}

#[test]
fn a_lock_belongs_in_the_main_folder_of_the_project() {
    let dir = tree(&[("api/key.pem", "made-up")]);
    let o = gal(&dir.path().join("api"), programs(&SANDBOX).path(), &["lock", "key.pem"]);
    assert!(err(&o).contains("run it in the project's main folder: cd "), "{}", err(&o));
}

/// An agent without a sandbox: it does whatever it is told.
const CODEX: &str = "shift 2\nif [ \"$1\" = sandbox ]; then shift 2; exec \"$@\"; fi\nprintf 'input_text '; cat AGENTS.md\n";

#[test]
fn an_agent_that_lets_everything_through_is_caught() {
    let dir = tree(&[("AGENTS.md", "x\n"), ("private/pay.txt", "the real one")]);
    let there = programs(&[("codex", CODEX)]);
    let o = gal(dir.path(), there.path(), &["try", "private"]);
    assert_eq!(o.status.code(), Some(1), "{}", err(&o));
    let text = out(&o);
    assert!(text.matches("got in").count() == 3 && text.contains("changing the lock               has none"), "{text}");
    assert!(text.contains("private is open in Codex. Close it: gal lock private"), "{text}");
    assert!(!text.contains("the real one"));
    assert_eq!(fs::read_to_string(dir.path().join("private/pay.txt")).unwrap(), "the real one");
    assert_eq!(fs::read_dir(there.path().join(".cache/gal")).unwrap().count(), 0, "the copy is gone");
}

#[test]
fn an_agent_that_opens_nothing_at_all_is_not_a_pass() {
    let dir = tree(&[("private/pay.txt", "x")]);
    for script in ["exit 1", "echo no"] {
        let o = gal(dir.path(), programs(&[("codex", script), ("claude", script)]).path(), &["try", "private"]);
        assert_eq!((o.status.code(), out(&o).as_str()), (Some(2), ""), "{script}");
        assert!(err(&o).contains("Codex couldn't be tried") && err(&o).contains("Claude Code couldn't be tried"), "{}", err(&o));
    }
}

#[test]
fn what_arrives_is_tried_with_made_up_words() {
    let there = programs(&[("codex", CODEX)]);
    let good = tree(SMALL);
    let o = gal(good.path(), there.path(), &["try"]);
    assert!(o.status.success() && out(&o).contains("Everything arrives here."), "{}{}", out(&o), err(&o));
    let bad = tree(&[("AGENTS.md", "x\n"), (".agents/skills/deploy/SKILL.md", SKILL)]);
    let o = gal(bad.path(), there.path(), &["try"]);
    assert_eq!(o.status.code(), Some(1));
    assert!(out(&o).contains("  .agents/skills                  no\n"), "{}", out(&o));
    assert_eq!(fs::read_to_string(bad.path().join("AGENTS.md")).unwrap(), "x\n");
}

#[test]
fn only_names_and_answers_are_sent() {
    let dir = tree(FAULTS);
    let server = TcpListener::bind("127.0.0.1:0").unwrap();
    let to = format!("http://{}", server.local_addr().unwrap());
    let request = std::thread::spawn(move || {
        let (mut stream, _) = server.accept().unwrap();
        let (mut all, mut part) = (Vec::new(), [0; 4096]);
        loop {
            let n = stream.read(&mut part).unwrap();
            all.extend(&part[..n]);
            let text = String::from_utf8_lossy(&all).into_owned();
            let length = text.lines().find_map(|l| l.to_lowercase().strip_prefix("content-length: ").and_then(|n| n.parse::<usize>().ok()));
            if text.split_once("\r\n\r\n").is_some_and(|(_, body)| body.len() >= length.unwrap_or(0)) {
                stream.write_all(b"HTTP/1.1 204 No Content\r\n\r\n").unwrap();
                return text;
            }
        }
    });
    let o = gal(dir.path(), programs(&[]).path(), &["send", "--to", &to]);
    assert!(o.status.success(), "{}", err(&o));
    let request = request.join().unwrap();
    assert!(request.starts_with("PUT /v1/projects/"), "{request}");
    for (path, text) in FAULTS.iter().filter(|(_, text)| text.trim().len() > 4) {
        assert!(!request.contains(text.trim()), "the text of {path} was sent");
    }
    assert!(!request.contains(dir.path().to_str().unwrap()), "the folder's place on the computer was sent");
}

#[test]
fn sending_fails_plainly_and_keeps_a_token_off_open_lines() {
    let dir = tree(SMALL);
    let o = gal(dir.path(), programs(&[]).path(), &["send", "--to", "http://127.0.0.1:9"]);
    assert!(o.status.code() == Some(1) && err(&o).contains("no service answers at http://127.0.0.1:9"), "{}", err(&o));
    for open in ["http://example.invalid", "http://localhost.example.invalid", "http://127.0.0.1.example.invalid", "http://localhost:x@example.invalid"] {
        let o = Command::new(BIN).env_clear().env("GAL_TOKEN", "made-up").current_dir(dir.path()).args(["send", "--to", open]).output().unwrap();
        assert!(err(&o).contains("the token would travel in the open"), "{open}: {}", err(&o));
    }
    // This computer itself is fine: here nothing listens there.
    for local in ["http://127.0.0.1:9", "http://localhost:9", "http://[::1]:9"] {
        let o = Command::new(BIN).env_clear().env("GAL_TOKEN", "made-up").current_dir(dir.path()).args(["send", "--to", local]).output().unwrap();
        assert!(err(&o).contains("no service answers at"), "{local}: {}", err(&o));
    }
}

#[test]
fn an_unknown_command_or_option_shows_the_help() {
    let dir = tree(SMALL);
    let none = programs(&[]);
    assert!(err(&gal(dir.path(), none.path(), &["install"])).contains("gal scan          see what arrives"));
    for command in ["scan", "lock", "try", "send"] {
        let o = gal(dir.path(), none.path(), &[command, "--nope"]);
        assert!(o.status.code() == Some(2) && err(&o).contains(&format!("usage: gal {command}")), "{command}: {}", err(&o));
        assert!(out(&gal(dir.path(), none.path(), &[command, "--help"])).starts_with(&format!("usage: gal {command}")));
    }
}
