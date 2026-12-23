//! `gal scan`, run as a program on synthetic folders. The demo folder is the one question 001's demo used; its expected output is the golden file.

use serde_json::Value;
use std::collections::BTreeMap;
use std::fs;
use std::path::Path;
use std::process::{Command, Output, Stdio};
use tempfile::TempDir;

const BIN: &str = env!("CARGO_BIN_EXE_gal");

const DEMO: [(&str, &str); 9] = [
    ("CLAUDE.md", "# Project rules\nUse tabs.\n"),
    ("AGENTS.md", "# Agents\nRun the tests.\n"),
    ("GEMINI.md", "# Gemini\nBe brief.\n"),
    (".github/copilot-instructions.md", "Prefer small functions.\n"),
    (".claude/settings.json", "{\"permissions\": {\"allow\": []}}\n"),
    (".gemini/settings.json", "{\"theme\": \"plain\"}\n"),
    (".codex/config.toml", "model = \"x\"\n"),
    (".cursor/rules/style.mdc", "---\nalwaysApply: true\n---\nUse tabs.\n"),
    (".mcp.json", "{\"mcpServers\": {}}\n"),
];

fn tree(files: &[(&str, &str)]) -> TempDir {
    let dir = tempfile::tempdir().unwrap();
    for (rel, content) in files {
        let abs = dir.path().join(rel);
        fs::create_dir_all(abs.parent().unwrap()).unwrap();
        fs::write(abs, content).unwrap();
    }
    dir
}

fn run(args: &[&str]) -> Output {
    Command::new(BIN).env_clear().stdin(Stdio::null()).arg("scan").args(args).output().unwrap()
}

fn out(o: &Output) -> String {
    String::from_utf8_lossy(&o.stdout).into_owned()
}

fn err(o: &Output) -> String {
    String::from_utf8_lossy(&o.stderr).into_owned()
}

fn snapshot(root: &Path) -> BTreeMap<String, Vec<u8>> {
    fn walk(base: &Path, dir: &Path, into: &mut BTreeMap<String, Vec<u8>>) {
        for entry in fs::read_dir(dir).unwrap() {
            let path = entry.unwrap().path();
            if path.is_dir() {
                walk(base, &path, into);
            } else {
                into.insert(path.strip_prefix(base).unwrap().to_string_lossy().into_owned(), fs::read(&path).unwrap());
            }
        }
    }
    let mut into = BTreeMap::new();
    walk(root, root, &mut into);
    into
}

#[test]
fn the_demo_folder_prints_exactly_the_golden_report() {
    let dir = tree(&DEMO);
    let folder = dir.path().to_str().unwrap();
    for (args, golden) in [(vec![folder, "--all"], include_str!("golden/acme-service-parts.txt")), (vec![folder], include_str!("golden/acme-service-short.txt"))] {
        let o = run(&args);
        assert!(o.status.success(), "{}", err(&o));
        assert_eq!(out(&o).replace(folder, "<folder>"), golden, "{args:?}");
    }
}

#[test]
fn the_command_in_question_001s_demo_video_still_prints_what_the_video_shows() {
    let dir = tree(&DEMO);
    let o = Command::new(BIN).env_clear().current_dir(dir.path()).args(["scan", ".", "--halves-only"]).output().unwrap();
    assert!(o.status.success(), "{}", err(&o));
    assert_eq!(out(&o), include_str!("golden/acme-service.txt").replace("<folder>", "."));
}

#[test]
fn anything_but_scan_is_refused_with_the_usage() {
    for args in [vec![], vec!["."], vec!["--json"], vec!["install"]] {
        let o = Command::new(BIN).env_clear().args(&args).output().unwrap();
        assert_eq!((o.status.code(), out(&o).as_str()), (Some(2), ""), "{args:?}");
        assert!(err(&o).starts_with("usage: gal scan"), "{args:?}");
    }
}

#[test]
fn json_carries_the_same_facts_with_a_schema_and_a_truncation_flag() {
    let dir = tree(&DEMO);
    let o = run(&["--json", dir.path().to_str().unwrap()]);
    let v: Value = serde_json::from_str(&out(&o)).unwrap();
    assert_eq!((v["schema"].as_i64(), v["truncated"].as_bool()), (Some(1), Some(false)));
    let c = &v["configuration"];
    assert_eq!(c["source"], "question 001 registry of 2026-12-10 (gal-run/gal)");
    let coded: Vec<(&str, &str)> = c["files"].as_array().unwrap().iter().map(|f| (f["path"].as_str().unwrap(), f["half"].as_str().unwrap())).collect();
    assert_eq!(
        coded,
        vec![
            (".claude/settings.json", "controls"),
            (".gemini/settings.json", "controls"),
            (".github/copilot-instructions.md", "guidance"),
            ("AGENTS.md", "guidance"),
            ("CLAUDE.md", "guidance"),
            ("GEMINI.md", "guidance"),
        ]
    );
    let none: Vec<&str> = c["not_coded"].as_array().unwrap().iter().map(|f| f["path"].as_str().unwrap()).collect();
    assert_eq!(none, vec![".codex/config.toml", ".cursor/rules/style.mdc", ".mcp.json"]);
    assert_eq!(c["files"][1]["name"], "Gemini CLI", "a listed-only file carries the agent's name");
    assert!(c["files"][4].get("name").is_none(), "a file the scanner recognises carries none");
    let parts = &v["parts"];
    assert_eq!(parts["source"], "question 002 table of 2026-12-13 (gal-run/gal)");
    let mcp = parts["files"].as_array().unwrap().iter().find(|f| f["path"] == ".mcp.json").unwrap();
    assert_eq!(mcp["parts"][0]["kind"], "mcp-server");
    assert_eq!(mcp["parts"][0]["effects"][0], "a capability added");
    assert!(mcp["parts"][0]["trigger"].is_null(), "a trigger the study does not state is null, not guessed");
    let combinations = &v["combinations"];
    assert_eq!(combinations["source"], "question 003 table of 2026-12-14 (gal-run/gal)");
    let agents: Vec<&str> = combinations["agents"].as_array().unwrap().iter().map(|a| a["agent"].as_str().unwrap()).collect();
    assert_eq!(agents, vec!["claude-code", "openai-codex", "gemini-cli"], "only agents whose rule files are here");
    assert_eq!(combinations["agents"][2]["rules"][0]["holds"], "no", "Gemini CLI lets an order decide");
    assert!(combinations["agents"][1]["rules"][1]["holds"].is_null(), "what the documentation does not say is null, not guessed");
}

#[test]
fn for_one_agent_says_what_that_agent_does_with_each_file() {
    let dir = tree(&DEMO);
    let folder = dir.path().to_str().unwrap();
    let text = out(&run(&[folder, "--for", "Gemini CLI", "--all"]));
    assert!(text.contains("What does Gemini CLI do with these files?") && text.contains("its own documentation names GEMINI.md"), "{text}");
    assert!(!text.contains("agents that have such files"), "{text}");
    let short = out(&run(&[folder, "--for", "Gemini CLI"]));
    for says in ["What does Gemini CLI do with them?", "  tool servers           uses the same shape, so an entry can be copied\n", "  Gemini CLI 0.73.0  only if its settings name AGENTS.md", "  Gemini CLI  their order decides, so an added rule can undo a deny\n"] {
        assert!(short.contains(says), "{says}: {short}");
    }
    assert!(!short.contains("Claude Code  the strictest"), "only the agent that was asked for: {short}");
    assert!(out(&run(&[folder, "--for", "claude-code"])).contains("  CLAUDE.md              its own file\n"));
    let v: Value = serde_json::from_str(&out(&run(&[folder, "--json", "--for", "gemini-cli"]))).unwrap();
    let items = v["portability"]["items"].as_array().unwrap();
    assert_eq!(v["portability"]["source"], "question 004 table of 2026-12-14 (gal-run/gal)");
    assert!(items.len() == 5 && items.iter().all(|i| i["agents"].as_array().unwrap().len() == 1 && i["agents"][0]["agent"] == "gemini-cli"), "{items:?}");
    for args in [vec![folder, "--for", "nobody"], vec![folder, "--for"]] {
        let o = run(&args);
        assert_eq!((o.status.code(), out(&o).as_str()), (Some(2), ""), "{args:?}");
        assert!(err(&o).contains("--for needs one of: claude-code, openai-codex"), "{args:?}");
    }
}

#[test]
fn the_short_report_says_when_a_client_reads_only_the_first_part_of_a_file() {
    let small = tree(&[("AGENTS.md", "x\n")]);
    let large = tree(&[("AGENTS.md", &"x".repeat(200_000))]);
    let row = |dir: &TempDir, args: &[&str]| {
        let args = [&[dir.path().to_str().unwrap()], args].concat();
        out(&run(&args)).lines().find_map(|l| l.strip_prefix("  AGENTS.md ")).unwrap().trim().to_string()
    };
    assert_eq!((row(&small, &[]).as_str(), row(&large, &[]).as_str()), ("5 of 6", "5 of 6 (1 only the first part)"));
    assert_eq!((row(&small, &["--for", "openai-codex"]).as_str(), row(&large, &["--for", "openai-codex"]).as_str()), ("yes", "only the first part"));
    assert_eq!(row(&large, &["--for", "gemini-cli"]), "no", "Gemini CLI reads it only under a setting");
}

#[test]
fn halves_only_leaves_the_parts_out_of_the_json_too() {
    let dir = tree(&DEMO);
    let v: Value = serde_json::from_str(&out(&run(&["--json", "--halves-only", dir.path().to_str().unwrap()]))).unwrap();
    assert!(v.get("parts").is_none() && v.get("combinations").is_none() && v.get("portability").is_none() && v.get("configuration").is_some());
}

#[test]
fn a_file_only_question_002_names_is_found() {
    let dir = tree(&[(".github/prompts/release.prompt.md", "Release.\n")]);
    let folder = dir.path().to_str().unwrap();
    assert!(out(&run(&[folder])).contains("Files: 1. Guidance: 0, controls: 0, not sorted by the study: 1"));
    let text = out(&run(&[folder, "--all"]));
    assert!(text.contains("  .github/prompts/release.prompt.md\n    command: text for the model; by the user"), "{text}");
    assert!(!text.contains("No agent configuration file found."));
}

#[test]
fn with_no_folder_given_it_reads_the_current_folder() {
    let dir = tree(&DEMO);
    let o = Command::new(BIN).env_clear().current_dir(dir.path()).arg("scan").output().unwrap();
    assert!(out(&o).contains("Files: 9. Guidance: 4, controls: 2"), "{}", out(&o));
}

#[test]
fn a_folder_with_no_agent_configuration_says_so() {
    let dir = tree(&[("README.md", "hello\n"), ("src/main.rs", "fn main() {}\n")]);
    let o = run(&[dir.path().to_str().unwrap()]);
    assert!(out(&o).contains("No agent configuration file found."));
    assert!(!out(&o).contains("guidance:"));
}

#[test]
fn bad_use_is_refused_before_anything_is_read() {
    let dir = tree(&DEMO);
    let folder = dir.path().to_str().unwrap();
    for args in [vec!["--nope"], vec![folder, "second-folder"], vec!["--halves"]] {
        let o = run(&args);
        assert_eq!(o.status.code(), Some(2), "{args:?}");
        assert!(err(&o).contains("usage: gal scan"), "{args:?}");
        assert_eq!(out(&o), "");
    }
}

#[test]
fn a_missing_folder_or_a_file_is_an_error_not_an_empty_report() {
    for target in ["/definitely/not/here", "Cargo.toml"] {
        let o = Command::new(BIN).env_clear().current_dir(env!("CARGO_MANIFEST_DIR")).args(["scan", target]).output().unwrap();
        assert_eq!(o.status.code(), Some(1), "{target}");
        assert!(err(&o).starts_with("gal scan: cannot read "), "{target}: {}", err(&o));
        assert_eq!(out(&o), "");
    }
}

#[test]
fn help_and_version_work() {
    assert!(out(&run(&["--help"])).starts_with("usage: gal scan"));
    let version = Command::new(BIN).env_clear().arg("--version").output().unwrap();
    assert_eq!(out(&version), concat!("gal ", env!("CARGO_PKG_VERSION"), "\n"));
}

#[test]
fn it_changes_no_file() {
    let dir = tree(&DEMO);
    let before = snapshot(dir.path());
    run(&[dir.path().to_str().unwrap()]);
    run(&["--json", dir.path().to_str().unwrap()]);
    assert_eq!(before, snapshot(dir.path()));
}

#[test]
fn a_file_name_cannot_write_to_the_terminal() {
    let dir = tree(&[(".cursor/rules/\u{1b}[31mred.mdc", "x\n"), (".cursor/rules/ok.mdc", "x\n")]);
    let folder = dir.path().to_str().unwrap();
    for args in [vec![folder], vec![folder, "--all"]] {
        assert!(!run(&args).stdout.contains(&0x1b), "an escape character in a file name reached the output: {args:?}");
    }
    assert!(out(&run(&[folder, "--all"])).contains("Found, not coded in 001 (no half): 2 files"));
}

#[test]
fn a_folder_with_more_files_than_the_limit_says_the_list_may_be_incomplete() {
    let dir = tempfile::tempdir().unwrap();
    fs::write(dir.path().join("CLAUDE.md"), "x\n").unwrap();
    for i in 0..5001 {
        fs::write(dir.path().join(format!("f{i:05}.txt")), "").unwrap();
    }
    let o = run(&[dir.path().to_str().unwrap()]);
    assert!(out(&o).contains("the scan stopped there, so the list above may be incomplete."));
    let v: Value = serde_json::from_str(&out(&run(&["--json", dir.path().to_str().unwrap()]))).unwrap();
    assert_eq!(v["truncated"], true);
    assert_eq!(v["configuration"]["files"][0]["path"], "CLAUDE.md", "the files found before the limit are still reported");
}
