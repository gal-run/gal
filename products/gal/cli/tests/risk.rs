//! What `gal scan` says about settings that let an agent work without asking, and about keys in files. The keys are made up, and none may be printed.

use serde_json::{json, Value};
use std::fs;
use std::path::Path;
use std::process::Command;
use tempfile::TempDir;

const BIN: &str = env!("CARGO_BIN_EXE_gal");
/// Made-up keys, built here so that the file itself holds none.
const DIGITS: &str = "a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8";

fn project(files: &[(&str, String)]) -> TempDir {
    let dir = tempfile::tempdir().unwrap();
    for (path, text) in files {
        let path = dir.path().join(path);
        fs::create_dir_all(path.parent().unwrap()).unwrap();
        fs::write(path, text).unwrap();
    }
    dir
}

/// Each thing to fix, as `gal scan --json` says it, and everything that was printed.
fn fixes(dir: &Path) -> (Vec<String>, String) {
    let home = tempfile::tempdir().unwrap();
    let out = Command::new(BIN).args(["scan", "--json"]).env_clear().env("HOME", home.path()).current_dir(dir).output().unwrap();
    let said = String::from_utf8(out.stdout).unwrap() + &String::from_utf8(out.stderr).unwrap();
    let report: Value = serde_json::from_str(&said).unwrap_or_else(|why| panic!("{why}: {said}"));
    (report["fixes"].as_array().unwrap().iter().map(|fix| fix["what"].as_str().unwrap().to_string()).collect(), said)
}

#[test]
fn what_lets_an_agent_work_without_asking_is_named() {
    let token = format!("ghp_{DIGITS}");
    // The words are put together here, so that this file holds nothing that looks like a key.
    let kind = ["PRIVATE", "KEY"].join(" ");
    let private = format!("-----BEGIN {kind}-----\n{}\n-----END {kind}-----\n", "MIIEvQIBADANBgkqhkiG9w0BAQEFAASCBKcwggSjAgEAAoIB");
    let dir = project(&[
        (".claude/settings.json", json!({"permissions": {"allow": ["Read", "Bash"]}, "enableAllProjectMcpServers": true}).to_string()),
        (".claude/settings.local.json", json!({"disableAllHooks": true, "env": {"API_TOKEN": DIGITS}}).to_string()),
        (".codex/config.toml", "approval_policy = \"never\"\nsandbox_mode = \"danger-full-access\"\n".into()),
        // Gemini CLI allows comments in its settings.
        (".gemini/settings.json", "{\n  // Our team's choice\n  \"url\": \"https://shop.example\", /* kept */\n  \"tools\": {\"allowed\": [\"run_shell_command\"]}\n}\n".into()),
        (".mcp.json", json!({"mcpServers": {"tracker": {"command": "tracker", "env": {"TRACKER_PASSWORD": DIGITS}}}}).to_string()),
        (".agents/mcp_config.json", json!({"mcpServers": {"shop": {"serverUrl": "https://shop.example/mcp", "headers": {"X-Api-Token": DIGITS}}}}).to_string()),
        ("CLAUDE.md", format!("# Shop\n\nThe token is {token}.\n")),
        ("AGENTS.md", private),
    ]);
    let (said, all) = fixes(dir.path());
    for what in [
        ".claude/settings.json lets every command run without asking.",
        ".claude/settings.json approves every server in .mcp.json without asking.",
        ".claude/settings.local.json switches all hooks off.",
        ".claude/settings.local.json holds a key, in API_TOKEN.",
        ".codex/config.toml stops Codex from asking before it runs a command.",
        ".codex/config.toml switches Codex's sandbox off.",
        ".gemini/settings.json lets Gemini CLI run every command without asking.",
        ".mcp.json holds a key, in TRACKER_PASSWORD.",
        ".agents/mcp_config.json holds a key, in X-Api-Token.",
        "CLAUDE.md holds a key, on line 3.",
        "AGENTS.md holds a key, on line 1.",
    ] {
        assert!(said.iter().any(|one| one == what), "{what:?} isn't in {said:#?}");
    }
    assert!(!all.contains(DIGITS) && !all.contains("MIIEvQ"), "a key was printed:\n{all}");
    // None of it goes to the team: gal send --show prints all that it would send.
    let home = tempfile::tempdir().unwrap();
    let out = Command::new(BIN).args(["send", "--show"]).env_clear().env("HOME", home.path()).current_dir(dir.path()).output().unwrap();
    let sent = String::from_utf8(out.stdout).unwrap();
    assert!(sent.contains("/v1/projects/"), "nothing to send: {sent}");
    // The older advice for a tool server that gal won't copy names its variable, so TRACKER_PASSWORD isn't looked for.
    for sign in ["holds a key", "without asking", "hooks off", "sandbox", "from asking", "API_TOKEN"] {
        assert!(!sent.contains(sign), "{sign:?} would be sent:\n{sent}");
    }
}

#[test]
fn what_only_looks_like_a_risk_is_left_alone() {
    // The maker's own example key and a header, put together here so that this file holds nothing that looks like a key.
    let (aws, header) = (["AKIA", "IOSFODNN7EXAMPLE"].concat(), ["-----BEGIN", "PRIVATE", "KEY-----"].join(" "));
    let dir = project(&[
        (".claude/settings.json", json!({"permissions": {"allow": ["Bash(npm test)", "Bash(git status)"], "defaultMode": "bypassPermissions"}, "env": {"KEY_FILE": "/etc/shop/key1234567890", "API_TOKEN": "${API_TOKEN}"}}).to_string()),
        (".codex/config.toml", "approval_policy = \"on-request\"\nsandbox_mode = \"workspace-write\"\n".into()),
        (".gemini/settings.json", json!({"tools": {"allowed": ["run_shell_command(git)"]}}).to_string()),
        (".mcp.json", json!({"mcpServers": {"tracker": {"command": "tracker", "env": {"TRACKER_TOKEN": "${TRACKER_TOKEN}", "AUTH_MODE": "oauth"}}}}).to_string()),
        ("CLAUDE.md", format!("Set the key as sk-{} or {aws}.\nNever commit a {header} block.\nRead sk-and-then-a-very-long-name-of-a-branch.\n", "x".repeat(40))),
    ]);
    let (said, _) = fixes(dir.path());
    let risks: Vec<&String> = said.iter().filter(|one| ["holds a key", "without asking", "sandbox", "hooks", "from asking"].iter().any(|sign| one.contains(sign))).collect();
    assert!(risks.is_empty(), "{risks:#?}");
}
