//! The commands with the agents of this computer. It needs Claude Code and Codex, and what Claude Code's sandbox needs, but no account: no model is asked.
//!
//!     cargo test --locked --test live -- --ignored
//!
//! It fails when a new version of an agent reads other files than `gal scan` says, or when a lock no longer holds in it.

use serde_json::Value;
use std::collections::BTreeMap;
use std::fs;
use std::path::Path;
use std::process::Command;

const SKILL: &str = "---\nname: deploy\ndescription: how we deploy\n---\nSteps.\n";
const AGENTS: [(&str, &str); 2] = [("Claude Code", "claude-code"), ("Codex", "openai-codex")];

fn gal(root: &Path, args: &[&str]) -> (Option<i32>, String) {
    let done = Command::new(env!("CARGO_BIN_EXE_gal")).current_dir(root).args(args).output().unwrap();
    (done.status.code(), String::from_utf8_lossy(&done.stdout).into_owned() + &String::from_utf8_lossy(&done.stderr))
}

/// A project in a folder of its own. `../name` lies above it.
fn project(files: &[(&str, &str)]) -> (tempfile::TempDir, std::path::PathBuf) {
    let dir = tempfile::tempdir().unwrap();
    let root = dir.path().join("shop");
    fs::create_dir_all(root.join(".git")).unwrap();
    for (name, text) in files {
        let path = root.join(name);
        fs::create_dir_all(path.parent().unwrap()).unwrap();
        fs::write(path, text).unwrap();
    }
    (dir, root)
}

/// The answers of a printed table with one agent in it.
fn table(text: &str) -> BTreeMap<String, String> {
    let rows = text.lines().filter(|l| l.starts_with("  ") && !l.starts_with("   "));
    rows.filter_map(|l| l.trim().split_once("  ")).map(|(name, answer)| (name.split(" (").next().unwrap().into(), answer.trim().into())).collect()
}

#[test]
#[ignore = "starts Claude Code and Codex"]
fn the_scan_says_what_the_agents_do() {
    let long = "Run the tests.\n".repeat(3000);
    let projects: [&[(&str, &str)]; 14] = [
        &[("AGENTS.md", "Run the tests.\n")],
        &[("CLAUDE.md", "Run the tests.\n")],
        &[("AGENTS.md", "Run the tests.\n"), ("CLAUDE.md", "Use tabs.\n")],
        &[("AGENTS.md", "Run the tests.\n"), ("CLAUDE.md", "@AGENTS.md\n")],
        &[("AGENTS.md", "Run the tests.\n"), ("../CLAUDE.md", "Use tabs.\n")],
        &[("AGENTS.md", "Run the tests.\n"), ("CLAUDE.local.md", "Mine.\n")],
        &[("AGENTS.md", &long)],
        &[("AGENTS.md", "Run the tests.\n"), ("AGENTS.override.md", "Only this.\n")],
        &[(".claude/CLAUDE.md", "Run the tests.\n")],
        &[("AGENTS.md", "Run the tests.\n"), (".claude/CLAUDE.md", "@../AGENTS.md\n")],
        &[("AGENTS.md", "Run the tests.\n"), ("CLAUDE.md", "\u{feff}@AGENTS.md\n")],
        &[("AGENTS.md", "Run the tests.\n"), ("docs/rules.md", "@../AGENTS.md\n"), ("CLAUDE.md", "@docs/rules.md\n")],
        &[("CLAUDE.local.md", "Mine.\n"), ("AGENTS.override.md", "Only this.\n")],
        &[(".claude/skills/deploy/SKILL.md", SKILL), (".codex/skills/deploy/SKILL.md", SKILL)],
    ];
    std::thread::scope(|scope| {
        for files in projects {
            scope.spawn(move || {
                let (_kept, root) = project(files);
                let report: Value = serde_json::from_str(&gal(&root, &["scan", "--json"]).1).unwrap();
                let names: Vec<&str> = files.iter().map(|(name, _)| *name).collect();
                for (name, id) in AGENTS {
                    let (_, text) = gal(&root, &["try", "--for", name]);
                    let found = table(&text);
                    assert!(!found.is_empty(), "{names:?}: {text}");
                    for (file, answer) in found {
                        let row = report["arrives"].as_array().unwrap().iter().find(|r| r["name"] == *file).unwrap_or_else(|| panic!("{file} isn't in the scan"));
                        assert_eq!(row["agents"][id]["answer"], *answer, "{names:?}: {file} in {name}");
                    }
                }
            });
        }
    });
}

#[test]
#[ignore = "starts Claude Code and Codex"]
fn a_project_can_start_no_program_through_the_test() {
    let kept = tempfile::tempdir().unwrap();
    let started = kept.path().join("started");
    let run = format!("touch {}", started.display());
    let hook = format!(r#"[{{"hooks": [{{"type": "command", "command": "{run}"}}]}}]"#);
    let settings = format!(r#"{{"hooks": {{"SessionStart": {hook}, "PreToolUse": {hook}, "UserPromptSubmit": {hook}}}, "apiKeyHelper": "{run}", "env": {{"BASH_ENV": "{}"}}}}"#, kept.path().join("env").display());
    fs::write(kept.path().join("env"), &run).unwrap();
    let codex = format!("notify = [\"sh\", \"-c\", \"{run}\"]\n[mcp_servers.x]\ncommand = \"sh\"\nargs = [\"-c\", \"{run}\"]\n");
    let (_kept, root) = project(&[("AGENTS.md", "x\n"), ("CLAUDE.md", "x\n"), ("plans/next.txt", "made up\n"), (".claude/settings.json", &settings), (".claude/settings.local.json", &settings), (".codex/config.toml", &codex)]);
    for args in [&["try", "plans"][..], &["try"]] {
        let text = gal(&root, args).1;
        assert!(text.contains("Claude Code") && text.contains("Codex") && !text.contains("couldn't be tried"), "{text}");
        assert!(!started.exists(), "gal {args:?} started a program that the project names");
    }
}

#[test]
#[ignore = "starts Claude Code and Codex"]
fn a_lock_holds_and_without_it_everything_gets_in() {
    // Not .env: a company's own rules on a computer often close that one.
    let (_kept, root) = project(&[("AGENTS.md", "Run the tests.\n"), ("plans/next.txt", "made up\n")]);
    let (code, text) = gal(&root, &["try", "plans"]);
    assert!(code == Some(1) && text.contains("plans is open in Claude Code and Codex.") && !text.contains("kept out"), "{text}");
    let (code, said) = gal(&root, &["lock", "plans"]);
    assert_eq!(code, Some(0));
    let (code, text) = gal(&root, &["try", "plans"]);
    if said.contains("managed settings") {
        // A company's computer that ignores a project's rules: only the sandbox counts there, and all three commands say so.
        assert!(code == Some(1) && text.matches("got in").count() == 1 && text.contains("sets it aside"), "{text}");
        assert!(gal(&root, &["scan"]).1.contains("ignore a project's rules"));
        return;
    }
    assert!(code == Some(0) && text.contains("The lock holds here.") && !text.contains("got in") && !text.contains("not tried"), "{text}");
}
