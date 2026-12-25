//! The scan beside the agents of this computer. It needs Claude Code and Codex, but no account: no model is asked.
//!
//!     cargo test --locked --test live -- --ignored
//!
//! It fails when a new version of an agent reads other files than `gal scan` says.

use gal_cli::{agent::Agent, standin};
use serde_json::Value;
use std::collections::HashMap;
use std::fs;
use std::io::{Read, Write};
use std::net::{TcpListener, TcpStream};
use std::path::{Path, PathBuf};
use std::process::{Command, Output, Stdio};
use std::sync::{Arc, Mutex};
use std::time::Duration;

/// What Claude Code sent, by the first part of the address: each project has its own.
type Sent = Arc<Mutex<HashMap<String, String>>>;

/// Keeps one request and answers that it can't be done, which ends the agent's turn.
fn answer(mut stream: TcpStream, sent: &Sent) -> std::io::Result<()> {
    let (mut all, mut part) = (Vec::new(), [0; 65536]);
    let (head, body) = loop {
        let n = stream.read(&mut part)?;
        all.extend(&part[..n]);
        let end = all.windows(4).position(|w| w == b"\r\n\r\n");
        let head = String::from_utf8_lossy(&all[..end.unwrap_or(0)]).to_lowercase();
        let length = head.lines().find_map(|l| l.strip_prefix("content-length:")?.trim().parse::<usize>().ok()).unwrap_or(0);
        match end {
            Some(end) if n == 0 || all.len() >= end + 4 + length => break (head, String::from_utf8_lossy(&all[end + 4..]).into_owned()),
            None if n == 0 => return Ok(()),
            _ => {}
        }
    };
    let project = head.split('/').nth(1).unwrap_or_default().to_string();
    *sent.lock().unwrap().entry(project).or_default() += &body;
    let said = r#"{"type":"error","error":{"type":"invalid_request_error","message":"no model here"}}"#;
    write!(stream, "HTTP/1.1 400 Bad Request\r\nContent-Type: application/json\r\nContent-Length: {}\r\nConnection: close\r\n\r\n{said}", said.len())
}

/// Starts a program in the project, with a home folder of its own.
fn start(root: &Path, program: &str, args: &[&str], more: &[(&str, &str)]) -> Output {
    let home = root.join("../../home");
    let path = std::env::var_os("PATH").unwrap_or_default();
    Command::new(program).env_clear().env("PATH", path).env("HOME", &home).env("CODEX_HOME", home.join(".codex")).envs(more.iter().copied()).current_dir(root).stdin(Stdio::null()).args(args).output().unwrap()
}

/// A project in a folder of its own. `../name` lies above it.
fn project(files: &[(&str, String)]) -> (tempfile::TempDir, PathBuf) {
    let dir = tempfile::tempdir().unwrap();
    let root = dir.path().canonicalize().unwrap().join("work/shop");
    for folder in [".git/objects", ".git/refs", "../../home/.codex"] {
        fs::create_dir_all(root.join(".git")).unwrap();
        fs::create_dir_all(root.join(folder)).unwrap();
    }
    fs::write(root.join(".git/HEAD"), "ref: refs/heads/main\n").unwrap();
    for (name, text) in files {
        let path = root.join(name);
        fs::create_dir_all(path.parent().unwrap()).unwrap();
        fs::write(path, text).unwrap();
    }
    (dir, root)
}

/// The text with a word before it and one after it, to see how much of it was sent.
fn marked(at: usize, name: &str, text: &str) -> String {
    if name.ends_with("SKILL.md") {
        // The first word is the name and the last one the description: Claude Code sends both, and Codex the name only.
        return format!("---\nname: first{at}word\ndescription: last{at}word\n---\nSteps.\n");
    }
    if name.ends_with(".toml") {
        return text.to_string();
    }
    let (mark, text) = text.strip_prefix('\u{feff}').map_or(("", text), |rest| ("\u{feff}", rest));
    format!("{mark}first{at}word\n{text}\nlast{at}word\n")
}

#[test]
#[ignore = "starts Claude Code and Codex"]
fn the_scan_says_what_the_agents_do() {
    let long = "Run the tests.\n".repeat(3000);
    let projects: [&[(&str, &str)]; 17] = [
        &[("AGENTS.md", "")],
        &[("CLAUDE.md", "")],
        &[("AGENTS.md", ""), ("CLAUDE.md", "")],
        &[("AGENTS.md", ""), ("CLAUDE.md", "@AGENTS.md")],
        &[("AGENTS.md", ""), ("../CLAUDE.md", "")],
        &[("AGENTS.md", ""), ("CLAUDE.local.md", "")],
        &[("AGENTS.md", &long)],
        &[("AGENTS.md", &long), (".codex/config.toml", "project_doc_max_bytes = 65536")],
        &[("AGENTS.md", ""), ("AGENTS.override.md", "")],
        &[(".claude/CLAUDE.md", "")],
        &[("AGENTS.md", ""), (".claude/CLAUDE.md", "@../AGENTS.md")],
        &[("AGENTS.md", ""), ("CLAUDE.md", "\u{feff}@AGENTS.md")],
        &[("AGENTS.md", ""), ("docs/rules.md", "@../AGENTS.md"), ("CLAUDE.md", "@docs/rules.md")],
        &[("CLAUDE.local.md", ""), ("AGENTS.override.md", "")],
        &[(".claude/skills/deploy/SKILL.md", ""), (".codex/skills/ship/SKILL.md", "")],
        &[("AGENTS.md", ""), (".agents/skills/ship/SKILL.md", "")],
        &[("AGENTS.md", ""), (".agents/skills/ship/SKILL.md", ""), (".codex/config.toml", "[features]\nomit_skill_descriptions = false\n")],
    ];
    let server = TcpListener::bind("127.0.0.1:0").unwrap();
    let address = format!("http://{}", server.local_addr().unwrap());
    let sent = Sent::default();
    let kept = sent.clone();
    std::thread::spawn(move || {
        for stream in server.incoming().flatten() {
            let kept = kept.clone();
            std::thread::spawn(move || answer(stream, &kept));
        }
    });
    std::thread::scope(|scope| {
        for (n, files) in projects.into_iter().enumerate() {
            let (address, sent) = (&address, &sent);
            scope.spawn(move || {
                let files: Vec<(&str, String)> = files.iter().enumerate().map(|(at, (name, text))| (*name, marked(at, name, text))).collect();
                let (_kept, root) = project(&files);
                let report = start(&root, env!("CARGO_BIN_EXE_gal"), &["scan", "--json", "--for", "claude", "--for", "codex"], &[]);
                let report: Value = serde_json::from_slice(&report.stdout).unwrap();

                let to = format!("{address}/p{n}");
                let alone = [("ANTHROPIC_BASE_URL", to.as_str()), ("ANTHROPIC_AUTH_TOKEN", "none"), ("CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC", "1"), ("DISABLE_AUTOUPDATER", "1")];
                start(&root, "claude", &["-p", "hello", "--setting-sources", "project,local", "--strict-mcp-config", "--no-session-persistence"], &alone);
                let claude = sent.lock().unwrap().remove(&format!("p{n}")).unwrap_or_default();
                let trust = format!("projects={{\"{}\"={{trust_level=\"trusted\"}}}}", root.display());
                let codex = start(&root, "codex", &["-c", &trust, "debug", "prompt-input", "hello"], &[]);
                let codex = String::from_utf8_lossy(&codex.stdout).into_owned();

                for (id, got) in [("claude-code", claude), ("openai-codex", codex)] {
                    assert!(got.contains("hello"), "{id} sent nothing for {files:?}");
                    for (at, (file, _)) in files.iter().enumerate() {
                        let name = file.split_once("/skills/").map_or(file.to_string(), |(folder, _)| format!("{folder}/skills"));
                        // A file above the project, or one that is only pulled in, has no row of its own.
                        let Some(row) = report["arrives"].as_array().unwrap().iter().find(|r| r["name"] == *name) else { continue };
                        let real = match (got.contains(&format!("first{at}word")), got.contains(&format!("last{at}word"))) {
                            (true, true) => "yes",
                            (false, false) => "no",
                            _ => "partly",
                        };
                        let beside: Vec<&str> = files.iter().map(|(name, _)| *name).collect();
                        assert_eq!(row["agents"][id]["answer"], real, "{file} in {id}, of {beside:?}");
                    }
                }
            });
        }
    });
}

/// What arrives when the agent opens a file in a subfolder. A script takes the place of the model.
#[test]
#[ignore = "starts Claude Code and Codex"]
fn the_scan_says_what_the_agents_do_in_a_subfolder() {
    let projects: [(&str, &[(&str, &str)]); 21] = [
        ("web", &[("web/AGENTS.md", "")]),
        ("web", &[("AGENTS.md", ""), ("web/AGENTS.md", "")]),
        ("web", &[("CLAUDE.md", ""), ("web/AGENTS.md", "")]),
        ("web", &[("CLAUDE.md", "@AGENTS.md"), ("AGENTS.md", ""), ("web/AGENTS.md", "")]),
        ("web", &[("CLAUDE.md", "@AGENTS.md\n@web/AGENTS.md"), ("AGENTS.md", ""), ("web/AGENTS.md", "")]),
        ("web", &[("CLAUDE.md", "@AGENTS.md"), ("AGENTS.md", "@web/AGENTS.md"), ("web/AGENTS.md", "")]),
        ("web", &[("CLAUDE.local.md", ""), ("web/AGENTS.md", "")]),
        ("web", &[(".claude/CLAUDE.md", ""), ("web/AGENTS.md", "")]),
        ("web", &[(".claude/CLAUDE.md", "@../web/AGENTS.md"), ("web/AGENTS.md", "")]),
        ("web", &[("../CLAUDE.md", ""), ("web/AGENTS.md", "")]),
        ("web", &[("../../home/.claude/CLAUDE.md", ""), ("web/AGENTS.md", "")]),
        ("web", &[("web/CLAUDE.md", ""), ("web/AGENTS.md", "")]),
        ("web", &[("web/CLAUDE.local.md", ""), ("web/AGENTS.md", "")]),
        ("web", &[("web/.claude/CLAUDE.md", ""), ("web/AGENTS.md", "")]),
        ("web/api", &[("web/CLAUDE.md", ""), ("web/api/AGENTS.md", "")]),
        ("web/api", &[("CLAUDE.md", ""), ("web/CLAUDE.md", ""), ("web/api/AGENTS.md", "")]),
        // What the scan tells a person to write.
        ("web", &[("CLAUDE.md", ""), ("web/CLAUDE.md", "@AGENTS.md"), ("web/AGENTS.md", "")]),
        ("web", &[("../CLAUDE.md", ""), ("web/CLAUDE.md", "@AGENTS.md"), ("web/AGENTS.md", "")]),
        ("web", &[("CLAUDE.md", ""), ("web/CLAUDE.md", "Mine.\n\n@AGENTS.md"), ("web/AGENTS.md", "")]),
        ("web", &[("CLAUDE.md", ""), ("web/CLAUDE.local.md", ""), ("web/CLAUDE.md", "@AGENTS.md"), ("web/AGENTS.md", "")]),
        ("web", &[("CLAUDE.md", ""), ("web/.claude/CLAUDE.md", ""), ("web/CLAUDE.md", "@AGENTS.md"), ("web/AGENTS.md", "")]),
    ];
    std::thread::scope(|scope| {
        for (agent, folder, files) in [Agent::Claude, Agent::Codex].into_iter().flat_map(|a| projects.map(|(folder, files)| (a, folder, files))) {
            scope.spawn(move || {
                let id = agent.id();
                let files: Vec<(&str, String)> = files.iter().enumerate().map(|(at, (name, text))| (*name, marked(at, name, text))).collect();
                let (_kept, root) = project(&files);
                fs::write(root.join(folder).join("a.txt"), "a file\n").unwrap();
                let report = start(&root, env!("CARGO_BIN_EXE_gal"), &["scan", "--json", "--for", "claude", "--for", "codex"], &[]);
                let report: Value = serde_json::from_slice(&report.stdout).unwrap();
                let sent = |from: &Path, open: String| {
                    let home = root.join("../../home");
                    let command = |program: &str| {
                        let mut command = Command::new(program);
                        command.env_clear().env("PATH", std::env::var_os("PATH").unwrap_or_default()).env("HOME", &home).env("CODEX_HOME", home.join(".codex")).current_dir(from);
                        command.env("CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC", "1").env("DISABLE_AUTOUPDATER", "1");
                        command
                    };
                    let (seen, said) = standin::work(agent, from, &[standin::Step::Open(open)], command, Duration::from_secs(120)).unwrap();
                    let last = seen.last().unwrap_or_else(|| panic!("{id} sent nothing: {said}")).to_string();
                    assert!(last.contains("a file"), "{id} didn't open the file: {last}");
                    last
                };
                let got = sent(&root, format!("{folder}/a.txt"));
                let there = if agent == Agent::Codex { sent(&root.join(folder), "a.txt".into()) } else { String::new() };
                // They share one row, which says "partly" when they differ, or when it depends on where the agent starts.
                let beside: Vec<&str> = files.iter().map(|(name, _)| *name).collect();
                let all: Vec<usize> = (0..beside.len()).filter(|at| beside[*at].ends_with("AGENTS.md")).collect();
                let arrived = |text: &str, at: usize| ["first", "last"].iter().all(|end| text.contains(&format!("{end}{at}word")));
                let real = match (all.iter().all(|at| arrived(&got, *at)), all.iter().any(|at| arrived(&got, *at) || arrived(&there, *at))) {
                    (true, _) => "yes",
                    (false, true) => "partly",
                    (false, false) => "no",
                };
                let row = report["arrives"].as_array().unwrap().iter().find(|r| r["name"].as_str().unwrap().ends_with("AGENTS.md")).unwrap();
                assert_eq!(row["agents"][id]["answer"], real, "{id}, of {beside:?}");
            });
        }
    });
}
