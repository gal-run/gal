//! What a company, a person or the project itself switched off for an agent on this computer. Then the agent leaves out a project's rules or programs, and says nothing about it (question 026).
//!
//! And the entries with which `gal join --everyone` puts a company's rules into the same place, for each agent in the words of its maker (question 014).

use crate::agent::{Agent, CLAUDE, GEMINI, PLUGIN_TEXT};
use crate::form;
use serde_json::{json, Map, Value};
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

/// Where the rules themselves lie then, with the key that has to have signed them.
pub fn ours() -> PathBuf {
    #[cfg(debug_assertions)]
    if let Some(folder) = std::env::var_os("GAL_TEST_MANAGED") {
        return folder.into();
    }
    PathBuf::from(if cfg!(target_os = "macos") { "/Library/Application Support/GAL" } else if cfg!(windows) { r"C:\Program Files\GAL" } else { "/etc/gal" })
}

/// What makes one agent ask `gal follow` for the company's rules, on the whole computer.
pub struct Entry {
    pub agent: Agent,
    pub path: PathBuf,
    pub text: String,
    /// Each command in it, with the moment at which it runs. OpenCode has a plugin instead, without a moment.
    commands: Vec<(String, String)>,
}

impl Entry {
    /// Did an administrator put all of it into a file of their own, each part at its moment?
    pub fn stands_in(&self, text: &str) -> bool {
        let holds = |part: &str, command: &str| part.contains(&*json!(command).to_string()) || part.contains(command);
        !self.commands.is_empty() && self.commands.iter().all(|(moment, command)| holds(&if moment.is_empty() { text.into() } else { at_moment(text, moment) }, command))
    }
}

/// What a file of settings runs at one moment. Codex has its settings in TOML, the others in JSON.
fn at_moment(text: &str, moment: &str) -> String {
    let all: Option<Value> = serde_json::from_str(text).ok().or_else(|| toml::from_str(text).ok());
    all.map_or_else(String::new, |all| all["hooks"][moment].to_string())
}

/// Of OpenCode's folder for administrators, version 1.19 reads only `opencode.json`. So the part for it lies beside the rules, and that file names it.
pub fn for_opencode() -> PathBuf {
    ours().join("company.js")
}

/// What shows that a file makes this agent ask for a company's rules, whichever gal it starts.
pub fn mark(agent: Agent) -> String {
    if agent == Agent::OpenCode { "/company.js".into() } else { format!(" follow {} company", agent.word()) }
}

/// The part for OpenCode, which starts this gal and names this file.
pub fn plugin(program: &str, file: &str) -> String {
    let text = PLUGIN_TEXT.replace("spawn(\"gal\", [\"follow\", \"opencode\"]", &format!("spawn({}, [\"follow\", \"opencode\", \"company\"]", json!(program)));
    text.replace("Written by gal apply", "Written by gal join").replace(form::FILE, file)
}

/// The entry of each agent, which starts this program.
pub fn entries(program: &str) -> Vec<Entry> {
    let called = if program.contains(' ') { format!("'{program}'") } else { program.into() };
    let one = |agent: Agent| {
        let moments = agent.moments().iter().copied().chain(agent.end()).chain(agent.asked());
        let hooks: Map<String, Value> = moments.map(|moment| {
            let mut one = agent.starts(moment, " company");
            one["command"] = json!(one["command"].as_str().unwrap_or_default().replacen("gal follow", &format!("{called} follow"), 1));
            (moment.to_string(), json!([{ "hooks": [one] }]))
        }).collect();
        let mut commands: Vec<(String, String)> = hooks.iter().filter_map(|(moment, h)| Some((moment.clone(), h[0]["hooks"][0]["command"].as_str()?.to_string()))).collect();
        let pretty = |v: Value| serde_json::to_string_pretty(&v).unwrap_or_default() + "\n";
        let (file, text) = match agent {
            Agent::Claude => ("managed-settings.d/50-gal.json", pretty(json!({ "hooks": hooks }))),
            Agent::Gemini => ("settings.json", pretty(json!({ "hooksConfig": { "enabled": true }, "hooks": hooks }))),
            Agent::Codex => {
                let folder = Path::new(program).parent().unwrap_or(Path::new("/"));
                let all: Map<String, Value> = [("managed_dir".to_string(), json!(folder))].into_iter().chain(hooks).collect();
                ("requirements.toml", toml::to_string(&json!({ "features": { "hooks": true }, "hooks": all })).unwrap_or_default())
            }
            Agent::OpenCode => {
                let file = for_opencode().to_string_lossy().replace('\\', "/").replace(' ', "%20");
                let plugin = format!("file://{}{file}", if file.starts_with('/') { "" } else { "/" });
                commands.push((String::new(), plugin.clone()));
                ("opencode.json", pretty(json!({ "plugin": [plugin] })))
            }
        };
        Entry { agent, path: folder(agent).join(file), text, commands }
    };
    Agent::ALL.into_iter().map(one).collect()
}

/// The gal that everyone's agents would start: this one, if only an administrator can change it.
pub fn program() -> Result<String, String> {
    let path = std::env::current_exe().and_then(|p| p.canonicalize()).map_err(|e| format!("gal doesn't find itself: {}", e.kind()))?;
    #[cfg(debug_assertions)]
    if std::env::var_os("GAL_TEST_MANAGED").is_some() {
        return Ok(path.to_string_lossy().into());
    }
    if is_safe(&path) { Ok(path.to_string_lossy().into()) } else { Err(format!("everyone's agents would start {}, and somebody who isn't an administrator can change it. Put gal where only an administrator can write, such as /usr/local/bin, and start it from there", path.display())) }
}

/// Can only an administrator change this file, or put another one in its place?
pub fn is_safe(path: &Path) -> bool {
    #[cfg(unix)]
    {
        use std::os::unix::fs::MetadataExt;
        path.ancestors().all(|p| p.symlink_metadata().is_ok_and(|m| m.uid() == 0 && m.mode() & 0o022 == 0))
    }
    #[cfg(not(unix))]
    path.starts_with(r"C:\Program Files")
}

/// Does this agent ask for the company's rules because an administrator said so? What a person or a project switches off doesn't count here, except in Gemini CLI.
pub fn asks(agent: Agent, root: &Path) -> bool {
    let text = |path: &Path| fs::read_to_string(path).unwrap_or_default();
    let mark = mark(agent);
    // It has to ask at every moment at which it can. What happens at a moment that no file names goes by.
    let asks = |texts: &[String]| {
        let mut moments = agent.moments().iter().copied().chain(agent.end()).chain(agent.asked());
        moments.all(|moment| texts.iter().any(|t| at_moment(t, moment).contains(&mark)))
    };
    match agent {
        Agent::Claude => {
            let texts: Vec<String> = files().iter().map(|f| text(f)).collect();
            asks(&texts) && !texts.iter().any(|t| t.contains("disableAllHooks"))
        }
        Agent::Codex => asks(&[text(&folder(agent).join("requirements.toml"))]),
        Agent::Gemini => asks(&[text(&folder(agent).join("settings.json"))]) && !ignores(agent, root).hooks,
        Agent::OpenCode => text(&folder(agent).join("opencode.json")).contains(&mark),
    }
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
