//! `gal lock`'s two settings files: what is added, what stays and what is refused.

use gal_enforcement::lock::{claude, codex, copy_in_git, locked_in_claude, locked_in_codex, open_claude, parse, refused, sandboxed};
use serde_json::json;
use std::fs;
use std::process::Command;

fn paths(list: &[&str]) -> Vec<String> {
    list.iter().map(|p| p.to_string()).collect()
}

#[test]
fn claude_codes_settings_keep_what_was_there_and_lock_the_path_for_tools_and_commands() {
    let theirs = json!({"model": "opus", "permissions": {"allow": ["Bash(make *)"], "deny": ["WebFetch"]}});
    let out = claude(&theirs, &paths(&["private"])).unwrap();
    assert_eq!(out["model"], "opus");
    assert_eq!(out["permissions"]["allow"], json!(["Bash(make *)"]));
    let deny = out["permissions"]["deny"].as_array().unwrap();
    for wanted in ["WebFetch", "Read(/private)", "Read(/private/**)", "Edit(/private/**)", "Edit(/.claude/settings.json)", "Edit(/.codex/config.toml)"] {
        assert!(deny.contains(&json!(wanted)), "{wanted}");
    }
    assert!(sandboxed(&out));
    assert_eq!(locked_in_claude(&out), ["private"]);
    assert_eq!(claude(&out, &paths(&["private"])).unwrap(), out, "a second lock changes nothing");
}

#[test]
fn a_rule_without_the_sandbox_is_a_lock_in_name_only() {
    let maker = json!({"permissions": {"deny": ["Read(./.env)", "Read(~/.ssh/**)", "Read(//etc/passwd)", "Read(**/*.pem)"]}});
    assert_eq!(locked_in_claude(&maker), [".env"], "only what is a path in the project");
    assert!(!sandboxed(&maker));
    for weak in [json!({"enabled": false}), json!({"enabled": true}), json!({"enabled": true, "failIfUnavailable": true, "allowUnsandboxedCommands": true})] {
        assert!(!sandboxed(&json!({"sandbox": weak})), "{weak}");
    }
}

#[test]
fn opening_takes_out_one_path_and_nothing_else() {
    let two = claude(&json!({"permissions": {"deny": ["WebFetch"]}}), &paths(&["private", ".env"])).unwrap();
    let one = open_claude(&two, "private").unwrap();
    assert_eq!(locked_in_claude(&one), [".env"]);
    assert!(one["permissions"]["deny"].as_array().unwrap().contains(&json!("WebFetch")));
    assert!(sandboxed(&one));
}

#[test]
fn a_way_around_the_sandbox_is_refused() {
    let open = json!({"sandbox": {"excludedCommands": ["docker *"]}});
    assert!(claude(&open, &paths(&["private"])).unwrap_err().contains("excludedCommands"));
}

#[test]
fn codexs_settings_keep_every_line_and_go_back_to_what_they_were() {
    let theirs = "# ours\nmodel = \"x\"\n\n[mcp_servers.a]\ncommand = \"b\"\n";
    let locked = codex(theirs, &paths(&["private", "a \"b\".txt"]), &[".claude/settings.json"]).unwrap();
    assert!(locked.contains(theirs), "{locked}");
    let mut found = locked_in_codex(&locked).unwrap();
    found.sort();
    assert_eq!(found, ["a \"b\".txt", "private"]);
    // The key stands before the first table: under one it would be another key.
    assert!(locked.find("default_permissions").unwrap() < locked.find("[mcp_servers").unwrap());
    let again = codex(&locked, &paths(&["private"]), &[]).unwrap();
    assert_eq!(locked_in_codex(&again).unwrap(), ["private"]);
    assert_eq!(codex(&again, &[], &[]).unwrap(), theirs);
}

#[test]
fn codexs_own_permissions_are_not_overwritten() {
    for theirs in ["default_permissions = \"mine\"\n", "[permissions.gal]\nextends = \":read-only\"\n"] {
        assert!(codex(theirs, &paths(&["private"]), &[]).unwrap_err().contains("permissions of its own"), "{theirs}");
    }
    assert!(codex("model = ", &paths(&["private"]), &[]).unwrap_err().contains("isn't TOML"));
}

#[test]
fn what_a_sandbox_cannot_cover_is_said() {
    let dir = tempfile::tempdir().unwrap();
    let root = dir.path();
    assert!(refused(root, "private").unwrap().starts_with("private doesn't exist yet"));
    fs::create_dir(root.join("private")).unwrap();
    fs::write(root.join("private/a.txt"), "text").unwrap();
    assert_eq!(refused(root, "private"), None);
    assert_eq!(copy_in_git(root, "private"), None);
    #[cfg(unix)]
    {
        std::os::unix::fs::symlink("private", root.join("way")).unwrap();
        assert!(refused(root, "way").unwrap().contains("reached through a link"));
    }
    let git = |args: &[&str]| assert!(Command::new("git").args(args).current_dir(root).output().unwrap().status.success());
    git(&["init", "-q"]);
    assert_eq!(copy_in_git(root, "private"), None);
    git(&["add", "private"]);
    assert!(copy_in_git(root, "private").unwrap().starts_with("git has a copy of private"));
}

#[test]
fn settings_that_cannot_be_read_say_where() {
    assert_eq!(parse("").unwrap(), json!({}));
    assert_eq!(parse("{\n  \"a\": 1,\n}").unwrap_err(), "line 3 isn't valid JSON");
    assert!(parse("[]").is_err());
}

#[test]
fn a_file_that_codex_cannot_use_is_an_error_and_one_that_it_can_is_not() {
    assert!(locked_in_codex("[permissions.gal]\nextends = \":workspace\"\n").unwrap_err().contains("default_permissions"));
    assert!(locked_in_codex("model = [\n").unwrap_err().contains("isn't TOML"));
    // TOML 1.1, which Codex 0.179 reads too.
    assert_eq!(locked_in_codex("command = \"docs-\\erver\"\n"), Ok(vec![]));
}
