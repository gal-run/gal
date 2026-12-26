//! What in a project's own files is a risk by itself: a setting that lets an agent work without asking, and a key that is written into a file.
//! `gal scan` says where it is and what to do, and never prints the key.
//!
//! What each setting does is what the makers' documentation says, read on 26 December 2026. A setting that an agent ignores in a project's file, such as
//! `bypassPermissions` for Claude Code, isn't named.

use crate::{agent, report, servers};
use regex::Regex;
use serde_json::Value;
use std::collections::BTreeSet;
use std::sync::LazyLock;

const LOCAL: &str = ".claude/settings.local.json";

/// Keys that say what they are, and private keys that have their body.
static KEY: LazyLock<Regex> = LazyLock::new(|| {
    Regex::new(
        r"(?x)
        \b(?: sk-(?:ant|proj|svcacct)-[A-Za-z0-9_-]{20,} | sk-[A-Za-z0-9]{32,} | (?:sk|rk)_live_[A-Za-z0-9]{20,}
          | gh[pousr]_[A-Za-z0-9]{30,} | github_pat_[A-Za-z0-9_]{40,} | glpat-[A-Za-z0-9_-]{20,} | xox[abposr]-[A-Za-z0-9-]{20,}
          | AKIA[0-9A-Z]{16} | AIza[A-Za-z0-9_-]{35} | npm_[A-Za-z0-9]{30,} | hf_[A-Za-z0-9]{30,} )
        | -----BEGIN\ [A-Z\ ]*PRIVATE\ KEY(?:\ BLOCK)?----- (?: \\n | \s )+ [A-Za-z0-9+/=]{40,}",
    )
    .unwrap()
});

/// A thing to fix: what it is, and what to do about it.
type Risk = (String, &'static str);

/// The risks in the files of a project. `paths` are the files that its agents read.
pub(crate) fn found<'a>(paths: impl Iterator<Item = &'a str>, text: impl Fn(&str) -> Option<String>) -> Vec<Risk> {
    let mut out = settings(&text);
    let paths: BTreeSet<&str> = paths.chain([agent::CLAUDE, LOCAL, agent::CODEX, agent::GEMINI, servers::FILE]).collect();
    for path in paths {
        let Some(text) = text(path) else { continue };
        let written = KEY.find_iter(&text).find(|key| !made_up(key.as_str())).map(|key| format!("on line {}", text[..key.start()].matches('\n').count() + 1));
        if let Some(at) = written.or_else(|| named(path, &text).map(|name| format!("in {name}"))) {
            out.push((format!("{path} holds a key, {at}."), "Take it out and get a new one: git keeps what you committed."));
        }
    }
    out
}

/// A settings file as its agent reads it.
fn parsed(path: &str, text: &str) -> Option<Value> {
    // Gemini CLI allows comments in its JSON.
    static COMMENT: LazyLock<Regex> = LazyLock::new(|| Regex::new(r#"("(?:\\.|[^"\\])*")|//[^\n]*|/\*(?s:.)*?\*/"#).unwrap());
    match path {
        agent::CODEX => report::codex(text),
        agent::GEMINI => report::json(&COMMENT.replace_all(text, "$1")),
        _ => report::json(text),
    }
    .ok()
}

/// The settings that let an agent work without asking.
fn settings(text: &impl Fn(&str) -> Option<String>) -> Vec<Risk> {
    let read = |path: &str| text(path).and_then(|t| parsed(path, &t)).unwrap_or_default();
    let has = |list: &Value, of: &[&str]| list.as_array().into_iter().flatten().filter_map(Value::as_str).any(|one| of.contains(&one));
    let mut out = Vec::new();
    for path in [agent::CLAUDE, LOCAL] {
        let claude = read(path);
        if has(&claude["permissions"]["allow"], &["Bash", "Bash(*)"]) {
            out.push((format!("{path} lets every command run without asking."), "Allow only the commands that are needed, such as Bash(npm test)."));
        }
        if claude["disableAllHooks"] == true {
            out.push((format!("{path} switches all hooks off."), "Take disableAllHooks out: a rule that needs a hook doesn't hold."));
        }
    }
    // Only what everyone gets with the project can grant this to the others.
    if read(agent::CLAUDE)["enableAllProjectMcpServers"] == true {
        out.push((format!("{} approves every server in {} without asking.", agent::CLAUDE, servers::FILE), "Take enableAllProjectMcpServers out, so that each person approves them."));
    }
    let codex = read(agent::CODEX);
    if codex["approval_policy"] == "never" {
        out.push((format!("{} stops Codex from asking before it runs a command.", agent::CODEX), "Take approval_policy = \"never\" out."));
    }
    if codex["sandbox_mode"] == "danger-full-access" || codex["default_permissions"] == ":danger-full-access" {
        out.push((format!("{} switches Codex's sandbox off.", agent::CODEX), "Take that line out: without it Codex works in its sandbox."));
    }
    // The others say it themselves when their settings can't be read. Nothing else does for Gemini CLI.
    if text(agent::GEMINI).is_some_and(|t| parsed(agent::GEMINI, &t).is_none()) {
        out.push((format!("{} can't be read, so its settings weren't checked.", agent::GEMINI), "Mend its JSON."));
    }
    if has(&read(agent::GEMINI)["tools"]["allowed"], &["run_shell_command"]) {
        out.push((format!("{} lets Gemini CLI run every command without asking.", agent::GEMINI), "Name the commands that may run, such as run_shell_command(git)."));
    }
    out
}

/// A key that stands under a name in the settings or in a tool server, where no variable stands for it.
fn named(path: &str, text: &str) -> Option<String> {
    let read = parsed(path, text)?;
    let servers = if path == agent::CODEX { &read["mcp_servers"] } else { &read["mcpServers"] };
    let of_servers = servers.as_object().into_iter().flatten().flat_map(|(_, server)| [&server["env"], &server["headers"], &server["http_headers"]]);
    let env = (path != agent::CODEX).then_some(&read["env"]);
    let mut values = env.into_iter().chain(of_servers).filter_map(Value::as_object).flatten();
    values.find_map(|(name, value)| {
        let value = value.as_str()?;
        let value = value.strip_prefix("Bearer ").unwrap_or(value);
        let literal = value.len() >= 16 && !value.contains(['$', ' ', '<', '{']) && !value.starts_with(['/', '~', '.']) && value.bytes().any(|b| b.is_ascii_digit());
        (literal && !made_up(value) && servers::no_key(name, value).is_err()).then(|| name.clone())
    })
}

/// An example, or a placeholder that only looks like a key.
fn made_up(key: &str) -> bool {
    let lower = key.to_ascii_lowercase();
    ["xxxx", "example", "placeholder", "your-", "your_", "000000", "123456789"].iter().any(|sign| lower.contains(sign))
        || (!key.starts_with("-----") && !key.bytes().any(|b| b.is_ascii_digit()))
}
