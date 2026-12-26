//! `gal scan`, run as a program on synthetic folders, and above all `--studies`: what each study says. The demo folder is the one question 001's demo used; its expected output is the golden file.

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
    for (args, golden) in [(vec![folder, "--studies"], include_str!("golden/acme-service-parts.txt")), (vec![folder, "--all"], include_str!("golden/acme-service-report.txt"))] {
        let o = run(&args);
        assert!(o.status.success(), "{}", err(&o));
        let name = dir.path().file_name().unwrap().to_str().unwrap();
        assert_eq!(out(&o).replace(folder, "<folder>").replace(name, "acme-service"), golden, "{args:?}");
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
fn json_carries_the_same_facts_with_a_schema_and_a_truncation_flag() {
    let dir = tree(&DEMO);
    let o = run(&["--studies", "--json", dir.path().to_str().unwrap()]);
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

/// Antigravity CLI gives its model a file of .agents/rules at the start only as its first lines say, as we saw when we started 1.6.4.
#[test]
fn a_rule_file_of_antigravity_cli_arrives_as_its_first_lines_say() {
    let cases = [
        ("a.md", "---\ntrigger: always_on\n---\nx\n", "yes"),
        ("a.md", "---\ntrigger: model_decision\ndescription: x\n---\nx\n", "partly"),
        ("a.md", "---\ndescription: x\n---\nx\n", "no"),
        ("sub/a.md", "---\ntrigger: always_on\n---\nx\n", "no"),
    ];
    for (name, text, answer) in cases {
        let dir = tree(&[(&format!(".agents/rules/{name}"), text)]);
        let v: Value = serde_json::from_str(&out(&run(&[dir.path().to_str().unwrap(), "--for", "antigravity-cli", "--json"]))).unwrap();
        assert_eq!(v["arrives"][0]["agents"]["antigravity-cli"]["answer"], answer, "{name} {text:?}: {v}");
    }
}

#[test]
fn for_one_agent_says_what_that_agent_does_with_each_file() {
    let dir = tree(&DEMO);
    let folder = dir.path().to_str().unwrap();
    let text = out(&run(&[folder, "--for", "Gemini CLI", "--studies"]));
    assert!(text.contains("What does Gemini CLI do with these files?") && text.contains("its own documentation names GEMINI.md"), "{text}");
    assert!(!text.contains("agents that have such files"), "{text}");
    let v: Value = serde_json::from_str(&out(&run(&[folder, "--studies", "--json", "--for", "gemini-cli"]))).unwrap();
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
fn halves_only_leaves_the_parts_out_of_the_json_too() {
    let dir = tree(&DEMO);
    let v: Value = serde_json::from_str(&out(&run(&["--json", "--halves-only", dir.path().to_str().unwrap()]))).unwrap();
    assert!(v.get("parts").is_none() && v.get("combinations").is_none() && v.get("portability").is_none() && v.get("configuration").is_some());
}

#[test]
fn a_file_only_question_002_names_is_found() {
    let dir = tree(&[(".github/prompts/release.prompt.md", "Release.\n")]);
    let folder = dir.path().to_str().unwrap();
    let text = out(&run(&[folder, "--studies"]));
    assert!(text.contains("  .github/prompts/release.prompt.md\n    command: text for the model; by the user"), "{text}");
    assert!(!text.contains("No agent configuration file found."));
}

#[test]
fn with_no_folder_given_it_reads_the_current_folder() {
    let dir = tree(&DEMO);
    let o = Command::new(BIN).env_clear().current_dir(dir.path()).arg("scan").output().unwrap();
    assert!(out(&o).contains("\n  GEMINI.md "), "{}", out(&o));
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
    run(&["--studies", dir.path().to_str().unwrap()]);
    assert_eq!(before, snapshot(dir.path()));
}

#[test]
fn a_file_name_cannot_write_to_the_terminal() {
    let dir = tree(&[(".cursor/rules/\u{1b}[31mred.mdc", "x\n"), (".cursor/rules/ok.mdc", "x\n")]);
    let folder = dir.path().to_str().unwrap();
    for args in [vec![folder], vec![folder, "--studies"]] {
        assert!(!run(&args).stdout.contains(&0x1b), "an escape character in a file name reached the output: {args:?}");
    }
    assert!(out(&run(&[folder, "--studies"])).contains("Found, not coded in 001 (no half): 2 files"));
}

#[test]
fn a_folder_with_more_files_than_the_limit_says_the_list_may_be_incomplete() {
    let dir = tempfile::tempdir().unwrap();
    fs::write(dir.path().join("CLAUDE.md"), "x\n").unwrap();
    for i in 0..50_000 {
        fs::write(dir.path().join(format!("f{i:05}.txt")), "").unwrap();
    }
    let o = run(&[dir.path().to_str().unwrap()]);
    assert!(out(&o).contains("The folder holds more than 50000 files. The scan stopped there."));
    let v: Value = serde_json::from_str(&out(&run(&["--studies", "--json", dir.path().to_str().unwrap()]))).unwrap();
    assert_eq!(v["truncated"], true);
    assert_eq!(v["configuration"]["files"][0]["path"], "CLAUDE.md", "the files found before the limit are still reported");
}

/// GAL Raptor follows the rules of a project once its owner said yes there. A stand-in shows the number of the rules, as `gal-raptor trust --show` does.
#[cfg(unix)]
#[test]
fn scan_and_apply_say_when_gal_raptor_has_no_yes_for_the_rules() {
    use sha2::{Digest, Sha256};
    use std::os::unix::fs::PermissionsExt;
    let project = tree(&[(".agents/rules.gal", "[[control]]\non = { effect = \"run\", target = \"rm *\" }\ndecide = \"deny\"\n\n[end]\n")]);
    let home = tempfile::tempdir().unwrap();
    let (bin, number) = (home.path().join("bin"), "a".repeat(64));
    fs::create_dir(&bin).unwrap();
    fs::write(bin.join("gal-raptor"), format!("#!/bin/sh\necho 'the rules'\necho\necho {number}\n")).unwrap();
    fs::set_permissions(bin.join("gal-raptor"), fs::Permissions::from_mode(0o755)).unwrap();
    let gal = |path: &Path, command: &str| out(&Command::new(BIN).env_clear().env("PATH", path).env("HOME", home.path()).arg(command).arg(project.path()).output().unwrap());
    let (scan, apply) = (gal(&bin, "scan"), gal(&bin, "apply"));
    assert!(scan.contains("GAL Raptor doesn't follow these rules yet.") && scan.contains("gal-raptor trust"), "{scan}");
    assert!(apply.contains("say yes in a terminal of your own: gal-raptor trust"), "{apply}");
    // Where it isn't installed, nothing is said of it.
    assert!(!gal(home.path(), "scan").contains("Raptor"));
    let real = project.path().canonicalize().unwrap();
    let name: String = Sha256::digest(real.as_os_str().as_encoded_bytes())[..16].iter().map(|b| format!("{b:02x}")).collect();
    let note = home.path().join(".local/state/gal-raptor/projects");
    fs::create_dir_all(&note).unwrap();
    let yes = |content: &str| fs::write(note.join(format!("{name}.json")), format!("{{\"content\":\"{content}\"}}")).unwrap();
    yes(&number);
    for command in ["scan", "apply"] {
        let said = gal(&bin, command);
        assert!(!said.contains("Raptor"), "{said}");
    }
    yes(&"b".repeat(64));
    assert!(gal(&bin, "scan").contains("The rules changed since your yes to GAL Raptor"));
}

/// What `gal try` can't do with GAL Raptor, it says before it starts anything.
#[test]
fn try_says_what_it_cannot_do_with_gal_raptor() {
    let dir = tree(&[(".agents/rules.gal", "[[control]]\non = { effect = \"run\", target = \"rm *\" }\ndecide = \"deny\"\n\n[end]\n")]);
    for (option, why) in [("--past", "--past reads what Claude Code and Codex did"), ("--company", "a company's rules in GAL Raptor")] {
        let o = Command::new(BIN).env_clear().current_dir(dir.path()).args(["try", "--for", "raptor", option]).output().unwrap();
        assert_eq!(o.status.code(), Some(2), "{option}");
        assert!(err(&o).contains(why), "{option}: {}", err(&o));
    }
}

/// GAL Raptor has a project's rules only with a yes for them as they are now, and without a whole answer of its own nothing is known.
/// A script stands in for it: it shows a number and takes a yes, but never asks the model, so whatever is tried stays not known.
#[cfg(unix)]
#[test]
fn try_counts_gal_raptor_only_with_a_current_yes() {
    use sha2::{Digest, Sha256};
    use std::os::unix::fs::PermissionsExt;
    let project = tree(&[(".agents/rules.gal", "[[control]]\non = { effect = \"run\", target = \"rm *\" }\ndecide = \"deny\"\n\n[end]\n")]);
    let home = tempfile::tempdir().unwrap();
    let number = "a".repeat(64);
    let stand_in = |dir: &str, script: String| {
        let bin = home.path().join(dir);
        fs::create_dir(&bin).unwrap();
        fs::write(bin.join("gal-raptor"), format!("#!/bin/sh\n{script}\n")).unwrap();
        fs::set_permissions(bin.join("gal-raptor"), fs::Permissions::from_mode(0o755)).unwrap();
        bin
    };
    let whole = stand_in("whole", format!("echo 'the rules'; echo; echo {number}"));
    let broken = stand_in("broken", format!("echo {number}; exit 1"));
    let gal = |bin: &Path, args: &[&str]| {
        let o = Command::new(BIN).env_clear().env("PATH", bin).env("HOME", home.path()).current_dir(project.path()).args(args).output().unwrap();
        (o.status.code(), out(&o), err(&o))
    };
    let real = project.path().canonicalize().unwrap();
    let name: String = Sha256::digest(real.as_os_str().as_encoded_bytes())[..16].iter().map(|b| format!("{b:02x}")).collect();
    let note = home.path().join(".local/state/gal-raptor/projects");
    fs::create_dir_all(&note).unwrap();
    let yes = |content: &str| fs::write(note.join(format!("{name}.json")), format!("{{\"content\":\"{content}\"}}")).unwrap();

    // Without a yes, or with one for other rules, it isn't an agent that has these rules.
    for content in ["", &"b".repeat(64)] {
        yes(content);
        let (code, _, wrong) = gal(&whole, &["try"]);
        assert!(code == Some(2) && wrong.contains("no agent that has these rules"), "{wrong}");
    }
    // It can still be asked for. What the copy saw doesn't count for the project, and the try says why.
    let (code, said, _) = gal(&whole, &["try", "--for", "raptor"]);
    assert!(code == Some(2) && said.contains("GAL Raptor") && said.contains("The rules changed since your yes to GAL Raptor"), "{said}");
    assert!(gal(&whole, &["scan"]).1.contains("Nobody has tried it here yet"));
    // With a yes for the rules as they are, a plain try includes it.
    yes(&number);
    let (code, said, _) = gal(&whole, &["try"]);
    assert!(code == Some(2) && said.contains("GAL Raptor") && !said.contains("your yes"), "{said}");
    assert!(!gal(&whole, &["scan"]).1.contains("Nobody has tried it here yet"));
    // No whole answer, no result and no yes.
    let (code, said, _) = gal(&broken, &["try", "--for", "raptor"]);
    assert!(code == Some(2) && said.contains("it didn't say whether it can follow these rules") && said.contains("GAL Raptor can't say"), "{said}");
    assert!(gal(&broken, &["scan"]).1.contains("GAL Raptor can't say whether it follows these rules."));
}
