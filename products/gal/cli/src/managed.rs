//! What a company switched off on this computer. Then the agent leaves out a project's rules or programs, and says nothing about it (question 026).

use crate::apply::Agent;
use serde_json::Value;
use std::fs;
use std::path::PathBuf;

/// What an agent leaves out of a project's own settings.
#[derive(Debug, Default, Clone, Copy, PartialEq, Eq)]
pub struct Ignores {
    pub rules: bool,
    pub hooks: bool,
}

/// Where the makers say that a company's settings lie. Some companies send them in other ways, which a program can't look up.
fn folder(agent: Agent) -> PathBuf {
    // The tests must not depend on the computer that they run on, and a released program must not be told to look elsewhere.
    #[cfg(debug_assertions)]
    if let Some(folder) = std::env::var_os("GAL_TEST_MANAGED") {
        return folder.into();
    }
    PathBuf::from(match agent {
        Agent::Codex => "/etc/codex",
        Agent::Claude if cfg!(target_os = "macos") => "/Library/Application Support/ClaudeCode",
        Agent::Claude if cfg!(windows) => r"C:\Program Files\ClaudeCode",
        Agent::Claude => "/etc/claude-code",
    })
}

pub fn ignores(agent: Agent) -> Ignores {
    let folder = folder(agent);
    if agent == Agent::Codex {
        let on = fs::read_to_string(folder.join("requirements.toml")).ok().and_then(|t| t.parse::<toml_edit::DocumentMut>().ok());
        return Ignores { rules: false, hooks: on.is_some_and(|t| t.get("allow_managed_hooks_only").and_then(|v| v.as_bool()) == Some(true)) };
    }
    let more = fs::read_dir(folder.join("managed-settings.d")).into_iter().flatten().flatten().map(|f| f.path());
    let all: Vec<Value> = more.chain([folder.join("managed-settings.json")]).filter_map(|f| serde_json::from_str(&fs::read_to_string(f).ok()?).ok()).collect();
    let on = |key: &str| all.iter().any(|v| v[key] == true);
    Ignores { rules: on("allowManagedPermissionRulesOnly"), hooks: on("allowManagedHooksOnly") || on("disableAllHooks") }
}
