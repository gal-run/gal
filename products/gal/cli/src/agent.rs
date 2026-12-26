//! What differs between the agents that `gal apply` and `gal follow` know: their names, their files, what they call their tools and how they want an answer.
//! Everything else in gal is the same for all of them, so this is where a new one comes in.

use crate::form::{Decision, Event, FINISH, PROMPT};
use crate::managed;
use serde_json::{json, Map, Value};
use std::path::Path;

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
pub enum Agent {
    Claude,
    Codex,
    Gemini,
    OpenCode,
}

pub const CLAUDE: &str = ".claude/settings.json";
pub const CODEX: &str = ".codex/config.toml";
pub const GEMINI: &str = ".gemini/settings.json";
pub const OPENCODE: &str = ".opencode/opencode.json";
/// OpenCode starts no programs, but it loads what lies here. This part asks `gal follow`.
pub const PLUGIN: &str = ".opencode/plugins/gal.js";
pub const PLUGIN_TEXT: &str = include_str!("opencode.js");

/// Whether an agent asks `gal follow` with this command and does nothing else, also where an administrator wrote down which gal it is.
pub fn is_ours(command: &str) -> bool {
    let Some((program, rest)) = command.split_once(" follow ") else { return false };
    let path = Path::new(program.strip_prefix('\'').and_then(|p| p.strip_suffix('\'')).unwrap_or(program));
    // Another program can have this name too.
    let is_gal = program == "gal" || path.file_stem().is_some_and(|n| n == "gal") && (std::env::current_exe().is_ok_and(|p| p == path) || managed::is_safe(path));
    let ours = |a: &Agent| ["", " company"].map(|whose| a.starts("", whose)).into_iter().chain(a.asks_along().map(|group| group["hooks"][0].clone()));
    is_gal && Agent::ALL.iter().flat_map(ours).any(|one| one["command"].as_str().and_then(|c| c.strip_prefix("gal follow ")) == Some(rest))
}

/// So many seconds an agent waits for gal at the end.
pub const WAITS: u64 = 600;

/// The tools of Gemini CLI, and what Claude Code calls the same.
const GEMINI_TOOLS: [(&str, &str); 13] = [
    ("run_shell_command", "Bash"),
    ("read_file", "Read"),
    ("read_many_files", "Read"),
    ("write_file", "Write"),
    ("replace", "Edit"),
    ("grep_search", "Grep"),
    ("search_file_content", "Grep"),
    ("glob", "Glob"),
    ("list_directory", "LS"),
    ("web_fetch", "WebFetch"),
    ("google_web_search", "WebSearch"),
    ("activate_skill", "Skill"),
    ("invoke_agent", "Agent"),
];

/// The same for OpenCode, and what it calls the parts of an action.
const OPENCODE_TOOLS: [(&str, &str); 11] = [
    ("bash", "Bash"),
    ("read", "Read"),
    ("write", "Write"),
    ("edit", "Edit"),
    ("grep", "Grep"),
    ("glob", "Glob"),
    ("list", "LS"),
    ("webfetch", "WebFetch"),
    ("websearch", "WebSearch"),
    ("skill", "Skill"),
    ("task", "Agent"),
];
const OPENCODE_PARTS: [(&str, &str); 3] = [("filePath", "file_path"), ("newString", "new_string"), ("patchText", "command")];

/// Those of them that this tool has. In another tool such a name is that tool's own, and `command` may be what it really runs.
fn opencode_parts(tool: &str) -> impl Iterator<Item = (&'static str, &'static str)> + '_ {
    OPENCODE_PARTS.into_iter().filter(move |(_, ours)| match *ours {
        "file_path" => ["Read", "Write", "Edit"].contains(&tool),
        "new_string" => tool == "Edit",
        _ => tool == "apply_patch",
    })
}

/// What `gal follow` answers at one moment, before it is put into the words of an agent.
#[derive(Default)]
pub struct Reply {
    /// Refused or asked about, and why.
    pub decision: Option<(Decision, String)>,
    /// What the action gets instead of what the model wrote.
    pub input: Option<Value>,
    /// What the model gets to read.
    pub text: Option<String>,
    /// The work ends here.
    pub stop: Option<String>,
    /// The part of the action that the decision is about, if one is known.
    pub about: Option<Event>,
}

impl Agent {
    pub const ALL: [Agent; 4] = [Agent::Claude, Agent::Codex, Agent::Gemini, Agent::OpenCode];

    pub fn read(word: &str) -> Option<Self> {
        Self::ALL.into_iter().find(|a| word == a.word() || word == a.id())
    }

    pub fn id(self) -> &'static str {
        match self {
            Agent::Claude => "claude-code",
            Agent::Codex => "openai-codex",
            Agent::Gemini => "gemini-cli",
            Agent::OpenCode => "opencode",
        }
    }

    pub fn word(self) -> &'static str {
        match self {
            Agent::Claude => "claude",
            Agent::Codex => "codex",
            Agent::Gemini => "gemini",
            Agent::OpenCode => "opencode",
        }
    }

    pub fn name(self) -> &'static str {
        match self {
            Agent::Claude => "Claude Code",
            Agent::Codex => "Codex",
            Agent::Gemini => "Gemini CLI",
            Agent::OpenCode => "OpenCode",
        }
    }

    /// The file with its settings, and the one with the programs that it starts.
    pub fn files(self) -> (&'static str, &'static str) {
        match self {
            Agent::Claude => (CLAUDE, CLAUDE),
            Agent::Codex => (CODEX, ".codex/hooks.json"),
            Agent::Gemini => (GEMINI, GEMINI),
            Agent::OpenCode => (OPENCODE, OPENCODE),
        }
    }

    /// The actions of the agent that can be seen, in the words of the format. Tools of a server are called by their own name.
    pub fn does(self, effect: &str) -> bool {
        if effect == FINISH {
            return self.end().is_some();
        }
        if effect == PROMPT {
            return self.asked().is_some();
        }
        let own: &[&str] = if self == Agent::Codex { &["read", "write", "run", "connect"] } else { &["read", "write", "run", "search", "connect", "load", "websearch", "agent"] };
        own.contains(&effect) || effect.starts_with("mcp__")
    }

    /// Can a program that it starts make it ask a person? Gemini CLI can, but in `gemini -p` nobody is there, and then it waits for ever. It doesn't say which of
    /// the two it is, so it isn't asked.
    pub fn asks(self) -> bool {
        self == Agent::Claude
    }

    /// Can a program that it starts give it another command for the one that it wanted to run? Codex can, but then nobody is asked about it any more.
    pub fn takes_another(self) -> bool {
        self != Agent::Codex
    }

    /// Can a program that it starts end the work?
    pub fn stops(self) -> bool {
        matches!(self, Agent::Claude | Agent::Gemini)
    }

    /// Does it say when a helper acts, and not the agent itself?
    pub fn tells_helpers(self) -> bool {
        self != Agent::Gemini
    }

    /// Can this be one of its models?
    pub fn has_model(self, name: &str) -> bool {
        let starts = |makers: &[&str]| makers.iter().any(|m| name.starts_with(m));
        let (claude, gemini) = (starts(&["claude", "opus", "sonnet", "haiku", "fable"]), starts(&["gemini", "gemma"]));
        match self {
            Agent::Claude => claude,
            Agent::Codex => !claude && !gemini,
            Agent::Gemini => gemini,
            // The maker comes first there: `anthropic/claude-opus-5-6`.
            Agent::OpenCode => name.contains('/'),
        }
    }

    /// The moments at which it starts `gal follow`: at the start, before an action, after it, and after one that failed, if that has a word of its own.
    pub fn moments(self) -> &'static [&'static str] {
        match self {
            Agent::Claude => &["SessionStart", "PreToolUse", "PostToolUse", "PostToolUseFailure"],
            Agent::Codex => &["SessionStart", "PreToolUse", "PostToolUse"],
            Agent::Gemini => &["SessionStart", "BeforeTool", "AfterTool"],
            Agent::OpenCode => &[],
        }
    }

    /// The moment at which a person's request goes to the model, where a program can add to it.
    pub fn asked(self) -> Option<&'static str> {
        match self {
            Agent::Claude | Agent::Codex => Some("UserPromptSubmit"),
            Agent::Gemini => Some("BeforeAgent"),
            Agent::OpenCode => None,
        }
    }

    /// The moment at which it says that it is done, and lets a program refuse that.
    pub fn end(self) -> Option<&'static str> {
        match self {
            Agent::Claude | Agent::Codex => Some("Stop"),
            Agent::Gemini => Some("AfterAgent"),
            Agent::OpenCode => None,
        }
    }

    /// How it starts `gal follow` where gal only says why: without gal the agent's own settings count alone, and nobody is stopped.
    pub fn tells(self) -> Value {
        json!({ "type": "command", "command": format!("gal follow {} || true", self.word()) })
    }

    /// How it starts `gal follow` at such a moment, for the rules of the project or those of a company. Exit code 2 refuses the action, also when gal isn't installed.
    pub fn starts(self, moment: &str, whose: &str) -> Value {
        let mut one = json!({ "type": "command", "command": format!("gal follow {}{whose} || exit 2", self.word()) });
        match self {
            // This also refuses when no answer comes in time.
            Agent::Claude if moment == "PreToolUse" => one["onFailure"] = json!("block"),
            // At a request it waits only 30 seconds by itself, which is less than gal takes before it gives up.
            Agent::Claude if self.asked() == Some(moment) => {
                one["onFailure"] = json!("block");
                one["timeout"] = json!(120);
            }
            // Here the code counts only with a text, and who comes too late isn't asked. gal gives up before that, and refuses.
            Agent::Gemini => {
                one["command"] = json!(format!("gal follow gemini{whose} || {{ echo 'gal gave no answer, so this is refused.' >&2; exit 2; }}"));
                one["timeout"] = json!(120_000);
            }
            _ => {}
        }
        // At the end, all of them go on when the answer comes too late. So they wait longer than gal does.
        if self.end() == Some(moment) {
            one["timeout"] = json!(if self == Agent::Gemini { 1000 } else { 1 } * WAITS);
        }
        one
    }

    /// How it asks before each command, if its own settings hold all the rules and only miss some ways to write one. If gal isn't installed, or can't answer, those settings
    /// count alone.
    pub fn asks_along(self) -> Option<Value> {
        let tools = match self {
            Agent::Claude => "Bash|Monitor|PowerShell",
            Agent::Codex => "Bash",
            _ => return None,
        };
        Some(json!({ "matcher": tools, "hooks": [{ "type": "command", "command": format!("gal follow {} || true", self.word()) }] }))
    }

    /// What it tells at a moment, in the words of Claude Code, with which `gal follow` works.
    pub fn heard(self, mut call: Value) -> Value {
        match self {
            Agent::Claude | Agent::Codex => {
                if matches!(call["tool_name"].as_str(), Some("Grep" | "Glob" | "LS")) {
                    only(&mut call["tool_input"], &[("path", "path"), ("glob", "glob")]);
                }
                call
            }
            Agent::Gemini => gemini(call),
            Agent::OpenCode => opencode(call),
        }
    }

    /// Is this tool of a server what the format calls `effect`? The name of a server alone means each of its tools. Agents differ in the signs and capitals that they
    /// keep, and OpenCode joins the two names with one line, so that only the items know where the first one ends.
    pub fn means(self, tool: &str, effect: &str) -> bool {
        let plain = |name: &str| name.chars().map(|c| if c.is_ascii_alphanumeric() { c.to_ascii_lowercase() } else { '_' }).collect::<String>();
        let Some(name) = effect.strip_prefix("mcp__") else { return false };
        let (begin, between) = match self {
            Agent::OpenCode => (name.replacen("__", "_", 1), if name.contains("__") { None } else { Some("_") }),
            _ => (effect.into(), Some("__")),
        };
        plain(tool).strip_prefix(&plain(&begin)).is_some_and(|more| more.is_empty() || between.is_some_and(|b| more.starts_with(b)))
    }

    /// The answer in its own words. `moment` is what it called this moment, and `tool` is ours for what it does.
    pub fn told(self, moment: &str, tool: &str, reply: Reply) -> Value {
        let mut out = Map::from_iter([("hookEventName".to_string(), json!(moment))]);
        let mut whole = Map::new();
        if self.end() == Some(moment) {
            let word = if self == Agent::Gemini { "deny" } else { "block" };
            return reply.decision.map_or(json!({}), |(_, why)| json!({ "decision": word, "reason": why }));
        }
        if self == Agent::OpenCode {
            let mut input = reply.input;
            for (theirs, ours) in opencode_parts(tool) {
                let part = input.as_mut().and_then(|i| i.as_object_mut()?.shift_remove(ours));
                input.iter_mut().zip(part).for_each(|(i, part)| i[theirs] = part);
            }
            return json!({ "refuse": reply.decision.map(|(_, why)| why), "input": input, "text": reply.text });
        }
        out.extend(reply.text.map(|t| ("additionalContext".to_string(), json!(t))));
        if self == Agent::Gemini {
            whole.extend(reply.decision.into_iter().flat_map(|(_, why)| [("decision".to_string(), json!("deny")), ("reason".to_string(), json!(why))]));
            out.extend(reply.input.map(|input| ("tool_input".to_string(), input)));
        } else {
            if let Some((decision, why)) = reply.decision {
                let word = if decision == Decision::Ask { "ask" } else { "deny" };
                out.extend([("permissionDecision".to_string(), json!(word)), ("permissionDecisionReason".to_string(), json!(why))]);
            } else if self == Agent::Codex && reply.input.is_some() {
                out.insert("permissionDecision".into(), json!("allow"));
            }
            out.extend(reply.input.map(|input| ("updatedInput".to_string(), input)));
        }
        if let Some(why) = reply.stop {
            whole.extend([("continue".to_string(), json!(false)), ("stopReason".to_string(), json!(why))]);
        }
        whole.insert("hookSpecificOutput".into(), out.into());
        whole.into()
    }
}

fn gemini(mut call: Value) -> Value {
    let moment = match call["hook_event_name"].as_str() {
        Some("BeforeTool") => "PreToolUse",
        Some("AfterTool") => "PostToolUse",
        Some("AfterAgent") => "Stop",
        other => other.unwrap_or_default(),
    }
    .to_string();
    call["hook_event_name"] = json!(moment);
    if moment == "Stop" {
        call["last_assistant_message"] = call["prompt_response"].clone();
    }
    let server = call["mcp_context"].clone();
    let tool = match (server["server_name"].as_str(), server["tool_name"].as_str(), call["tool_name"].as_str()) {
        (Some(server), Some(tool), _) => format!("mcp__{server}__{tool}"),
        (.., Some(tool)) => GEMINI_TOOLS.iter().find(|(theirs, _)| *theirs == tool).map_or(tool, |(_, ours)| ours).into(),
        _ => return call,
    };
    let input = call["tool_input"].clone();
    let text = |key: &str| input[key].as_str().filter(|t| !t.is_empty());
    match tool.as_str() {
        // It starts each command in the project's folder, or in the one that is named here.
        "Bash" => {
            let cwd = call["cwd"].as_str().map(|c| Path::new(c).join(text("dir_path").unwrap_or_default()));
            call["project"] = call["cwd"].clone();
            call["cwd"] = json!(cwd);
        }
        "Grep" | "Glob" | "LS" => only(&mut call["tool_input"], &[("dir_path", "path"), ("include_pattern", "include_pattern")]),
        // This one is asked for names and patterns, not for one place.
        "Read" if call["tool_name"] == "read_many_files" => only(&mut call["tool_input"], &[]),
        // The addresses are words of the task that the model writes for this tool.
        "WebFetch" => call["tool_input"]["urls"] = json!(text("prompt").or(text("url")).map(|t| t.split_whitespace().filter(|w| w.contains("://")).collect::<Vec<_>>())),
        "Skill" => call["tool_input"]["skill"] = json!(text("name")),
        _ => {}
    }
    call["tool_name"] = json!(tool);
    call
}

/// Where a search goes through and which files it takes, told only by the parts that the agent's tool has: `keep` names them, each with our word for it. Under
/// another name a part says nothing to the tool, and the search would only seem to take less.
fn only(input: &mut Value, keep: &[(&str, &str)]) {
    let Some(parts) = input.as_object_mut() else { return };
    let own: Vec<_> = keep.iter().filter_map(|(theirs, ours)| Some((ours.to_string(), parts.shift_remove(*theirs)?))).collect();
    for name in ["file_path", "notebook_path", "path", "dir_path", "filePath", "glob", "include", "include_pattern"] {
        parts.shift_remove(name);
    }
    parts.extend(own);
}

/// Our own part in OpenCode names the moments as we do.
fn opencode(mut call: Value) -> Value {
    let Some(tool) = call["tool_name"].as_str().map(|tool| OPENCODE_TOOLS.iter().find(|(theirs, _)| *theirs == tool).map_or(tool, |(_, ours)| ours).to_string()) else { return call };
    if tool == "Bash" {
        let cwd = call["cwd"].as_str().map(|c| Path::new(c).join(call["tool_input"]["workdir"].as_str().unwrap_or_default()));
        call["project"] = call["cwd"].clone();
        call["cwd"] = json!(cwd);
    }
    if matches!(tool.as_str(), "Grep" | "Glob" | "LS") {
        only(&mut call["tool_input"], &[("path", "path"), ("include", "include")]);
    }
    call["tool_name"] = json!(tool);
    if let Some(input) = call["tool_input"].as_object_mut() {
        let named: Vec<_> = opencode_parts(&tool).filter_map(|(theirs, ours)| Some((ours.to_string(), input.shift_remove(theirs)?))).collect();
        let skill = input.get("name").filter(|_| tool == "Skill").cloned().map(|name| ("skill".to_string(), name));
        input.extend(named.into_iter().chain(skill));
    }
    call
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn only_what_gal_writes_itself_counts_as_its_own() {
        let me = std::env::current_exe().unwrap();
        for agent in Agent::ALL {
            for whose in ["", " company"] {
                let command = agent.starts("", whose)["command"].as_str().unwrap().to_string();
                assert!(is_ours(&command), "{command}");
                for other in [format!("check; {command}"), format!("{command}; rest"), command.replacen("gal", "/tmp/gal", 1), command.replacen("gal", "'/tmp/x y/gal'", 1), command.replacen("follow", "send", 1)] {
                    assert!(!is_ours(&other), "{other}");
                }
            }
        }
        // The name of this test isn't gal, so even its own path doesn't count.
        assert!(!is_ours(&format!("{} follow claude || exit 2", me.display())));
    }
}
