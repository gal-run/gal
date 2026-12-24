//! What a company, a person or the project itself switched off for an agent on this computer. Then the agent leaves out a project's rules or programs, and says nothing about it (question 026).

use crate::agent::{Agent, CLAUDE, GEMINI};
use serde_json::Value;
use std::fs;
use std::path::{Path, PathBuf};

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
        Agent::Gemini if cfg!(target_os = "macos") => "/Library/Application Support/GeminiCli",
        Agent::Gemini if cfg!(windows) => r"C:\ProgramData\gemini-cli",
        Agent::Gemini => "/etc/gemini-cli",
        Agent::OpenCode if cfg!(target_os = "macos") => "/Library/Application Support/opencode",
        Agent::OpenCode if cfg!(windows) => r"C:\ProgramData\opencode",
        Agent::OpenCode => "/etc/opencode",
    })
}

/// The files with a company's settings for Claude Code, which may not be there.
pub fn files() -> Vec<PathBuf> {
    let folder = folder(Agent::Claude);
    let more = fs::read_dir(folder.join("managed-settings.d")).into_iter().flatten().flatten().map(|f| f.path());
    more.chain([folder.join("managed-settings.json")]).collect()
}

/// Does a company say to which model the agent speaks? Then a try, which puts a script in the model's place, could ask the real one.
pub fn sends_elsewhere(agent: Agent) -> bool {
    let (all, words): (Vec<PathBuf>, &[&str]) = match agent {
        Agent::Claude => (files(), &["ANTHROPIC_", "CLAUDE_CODE_USE_", "apiKeyHelper", "forceLogin"]),
        Agent::Codex => (vec![folder(agent).join("managed_config.toml"), folder(agent).join("requirements.toml")], &["model_provider", "base_url", "forced_login"]),
        Agent::Gemini => (vec![folder(agent).join("settings.json")], &["\"auth\"", "BASE_URL"]),
        Agent::OpenCode => {
            // On a Mac a company can also send them as a profile of the device. We can't read one, so it counts.
            let profiles = PathBuf::from("/Library/Managed Preferences");
            let own = profiles.join(std::env::var_os("USER").unwrap_or_default());
            if [profiles, own].iter().any(|f| f.join("ai.opencode.managed.plist").exists()) {
                return true;
            }
            (vec![folder(agent).join("opencode.json"), folder(agent).join("opencode.jsonc")], &["\"model\"", "\"small_model\"", "\"provider\"", "\"enabled_providers\"", "\"disabled_providers\"", "baseURL"])
        }
    };
    all.iter().filter_map(|f| fs::read_to_string(f).ok()).any(|text| words.iter().any(|w| text.contains(w)))
}

/// Where an agent reads whether its programs are switched off, in the home folder and in a project. Whoever writes one of these takes away what `gal follow` does.
pub fn switches(agent: Agent) -> &'static [&'static str] {
    match agent {
        Agent::Claude => &[CLAUDE, ".claude/settings.local.json"],
        Agent::Codex => &[".codex/config.toml"],
        Agent::Gemini => &[GEMINI],
        Agent::OpenCode => &[],
    }
}

/// What the agent leaves out when it starts in this folder.
pub fn ignores(agent: Agent, root: &Path) -> Ignores {
    let folder = folder(agent);
    let theirs = std::env::var_os("HOME").map(PathBuf::from).into_iter().chain([root.into()]).flat_map(|f| switches(agent).iter().map(move |s| f.join(s)));
    let json = |all: Vec<PathBuf>| -> Vec<Value> { all.into_iter().filter_map(|f| fs::read_to_string(f).ok()).map(|text| serde_json::from_str(&text).unwrap_or(Value::String(text))).collect() };
    // Gemini CLI also reads a file with comments, and we don't. Then the word alone counts.
    let speaks = |v: &Value, word: &str| v.as_str().is_some_and(|text| text.contains(word));
    let toml = |f: PathBuf| fs::read_to_string(f).ok()?.parse::<toml::Table>().ok();
    match agent {
        Agent::OpenCode => Ignores::default(),
        Agent::Codex => {
            let only_theirs = toml(folder.join("requirements.toml")).is_some_and(|t| t.get("allow_managed_hooks_only").and_then(|v| v.as_bool()) == Some(true));
            let off = |t: toml::Table| t.get("features").and_then(|f| f.get("hooks")).and_then(|v| v.as_bool()) == Some(false);
            Ignores { rules: false, hooks: only_theirs || theirs.filter_map(toml).any(off) }
        }
        Agent::Gemini => {
            let off = |v: &Value| v["hooksConfig"]["enabled"] == false || v["hooksConfig"]["disabled"].to_string().contains("gal follow") || speaks(v, "hooksConfig");
            Ignores { rules: false, hooks: json(theirs.chain([folder.join("settings.json")]).collect()).iter().any(off) }
        }
        Agent::Claude => {
            let (company, theirs) = (json(files()), json(theirs.collect()));
            let on = |key: &str| company.iter().any(|v| v[key] == true);
            Ignores { rules: on("allowManagedPermissionRulesOnly"), hooks: on("allowManagedHooksOnly") || company.iter().chain(&theirs).any(|v| v["disableAllHooks"] == true || speaks(v, "disableAllHooks")) }
        }
    }
}
