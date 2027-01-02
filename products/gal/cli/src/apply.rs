//! `gal apply`: gives each agent what the project says once, in `.agents/rules.gal` (questions 024 to 026).
//!
//! Every item goes into the agent's own settings where they can say it: that holds without this program, and the agent knows its own files best. The rest is
//! carried by `gal follow`. What neither can do is named, so that nobody believes it works. Nothing that a person wrote is changed: what is ours is in the
//! record, and only that is replaced or taken out.

use crate::raptor;
use crate::agent::{ANTIGRAVITY_SERVERS, Agent, CLAUDE, CODEX, PLUGIN, PLUGIN_TEXT};
use crate::cursor;
use crate::follow::{is_a_name, real, PROGRAMS};
use crate::form::{self, names_a_program, place, Decision, Item, FINISH, PROMPT};
use crate::managed;
use crate::memory;
use crate::record::{Record, Wrote, RECORD};
use crate::report::{self, Answer, Cell, Row};
use crate::scan::project;
use crate::servers::{self, Servers};
use crate::table;
use crate::walk::{walk, Limits, Walked};
use serde::Serialize;
use serde_json::ser::PrettyFormatter;
use serde_json::{json, Map, Value};
use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::io::Write;
use std::path::{Path, PathBuf};
use toml_edit::{DocumentMut, Item as Toml};

pub(crate) const USAGE: &str = "usage: gal apply [FOLDER] [--for AGENT] [--dry-run] [--import | --remove]
       gal apply [FOLDER] --for cursor [--plan FILE --provider own|hosted --send]

Gives Claude Code, Codex, Gemini CLI, Antigravity CLI and OpenCode what
.agents/rules.gal says, each in its own files. Run it again after every change. What you wrote in those files yourself stays.

  --for AGENT   claude, codex, gemini, agy or opencode. Default: those set up here or installed
  --for cursor  look at the work when Cursor's agent has finished, and tell it once what is
                wrong. With a plan, GAL Review looks at it too, and asks the service you choose
  --dry-run     show what would arrive and which files would change, and write nothing
  --import      start the file with what .claude/settings.json refuses or asks about already
  --remove      take everything out again that gal wrote here. .agents/rules.gal stays";

/// Our own folder for texts: Claude Code reads every file in `.claude/rules`.
const TEXTS: &str = ".claude/rules/gal/";
const COMMANDS: &str = ".codex/rules/gal.rules";
const SKILLS: &str = ".agents/skills";
/// Gemini CLI reads the texts that its settings name here, and only GEMINI.md when they name none.
const GEMINI_TEXT: &str = ".gemini/gal.md";
const NAMES: &str = "context.fileName";
/// Antigravity CLI reads a file there with each request, when its first lines say so.
const ANTIGRAVITY_TEXT: &str = ".agents/rules/gal.md";
/// Claude Code looks for them here, so this becomes a link to the folder above.
const LINK: &str = ".claude/skills";
/// Without this, Codex tells its model the names of the skills and not what they are for (question 024).
const DESCRIPTIONS: &str = "features.omit_skill_descriptions";
/// The agent may change its own controls only when a person says yes. That it can't do so by itself is what question 019 asks for.
pub const OWN: [&str; 23] = [
    form::FILE, ".agents/programs/**", RECORD, CLAUDE, ".claude/settings.local.json", ".codex/**", ".gemini/**", ".opencode/**", ANTIGRAVITY_SERVERS, ANTIGRAVITY_TEXT,
    // Antigravity CLI starts programs from these, and each of them can switch ours off (seen with 1.6.4). A `*` here would also cover folders below.
    ".agents/hooks.json", ".agents/plugins.json", ".agents/plugins/**", ".agent/hooks.json", ".agent/plugins.json", ".agent/plugins/**",
    "_agents/hooks.json", "_agents/plugins.json", "_agents/plugins/**", "_agent/hooks.json", "_agent/plugins.json", "_agent/plugins/**",
    cursor::FILE,
];

/// How an item reaches an agent.
#[derive(Debug, Clone, PartialEq)]
enum Way {
    /// Claude Code and Gemini CLI: a text for every session. In Claude Code also one that comes with some files.
    Text { paths: Vec<String>, text: String },
    /// Claude Code: permission rules. The last part says whether `gal follow` has to carry the item too, because they don't cover all of it.
    Rules(Decision, Vec<String>, bool),
    /// A setting of the agent.
    Setting(&'static str, Value),
    /// Codex: a file, a folder or a pattern of files that its sandbox closes, to reading or to changes.
    Closed(String, &'static str),
    /// Codex: a rule for commands that start with these words.
    Command(Vec<String>, Decision),
    /// `gal follow` carries it.
    Follow,
    /// A person's own rule says it already.
    Theirs,
}

/// Who can change these files can change every rule, and one command takes them all out. Codex's sandbox guards the files. Claude Code's own rules do it for its file
/// tools, and `gal follow` for the rest.
pub fn guards(more: Vec<String>) -> impl Iterator<Item = Item> {
    let map = |v: Value| v.as_object().cloned().unwrap_or_default();
    // `more` are places beside `OWN`, and `follow` asks about them in small letters.
    let more = more.into_iter().flat_map(|place| [place.to_lowercase(), place]);
    let files = OWN.iter().map(|path| path.replace("/**", "/*")).chain(more).map(|path| json!({ "effect": "write", "target": path }));
    files.chain([json!({ "effect": "run", "target": "*gal apply*--remove*" })]).map(move |on| Item { when: Map::new(), on: Some(map(on)), then: map(json!({ "decide": "ask" })), owner: None, from: None, until: None, r#ref: None })
}

/// The way for one item, with what is only half true about it, or why there is none.
type Found = Result<(Way, Option<String>), String>;

/// What a person set in the agent's own files, which we don't touch.
#[derive(Default)]
struct Theirs {
    names: Vec<String>,
    /// What we closed the last time in Codex. Not everybody has every folder, and the files of a project should be the same for all.
    closed: Vec<String>,
    /// Their rules in the words of the format, each with its decision.
    rules: Vec<(Decision, Place)>,
}

impl Theirs {
    fn has(&self, name: &str) -> bool {
        self.names.iter().any(|n| n == name || n.starts_with(&format!("{name}.")))
    }
}

/// A control that can't be followed as it is written isn't dropped: `gal follow` refuses what it may be about, so that nothing gets looser (question 026).
fn way(root: &Path, item: &Item, agent: Agent, theirs: &Theirs) -> Found {
    let refuses = |why: String| if item.is_control() && !item.then.contains_key("perform") { Ok((Way::Follow, Some(format!("it refuses, because {why}")))) } else { Err(why) };
    if let Some(why) = item.unknown() {
        return refuses(why);
    }
    let (word, value) = item.word().ok_or("it has no word")?;
    if let Some(address) = form::remembered(value).filter(|a| !memory::is_address(a)) {
        return refuses(format!("{address} isn't the address of a repository that begins with https://, ssh:// or git@, without a password"));
    }
    let named = item.when.get("program").or(if word == "perform" { Some(value) } else { value.get("program").filter(|_| names_a_program(value)) });
    if let Some(name) = named.and_then(Value::as_str).filter(|n| !(*n == "memory" && word == "say") && !starts(root, n)) {
        return refuses(format!("there is no program {name} in {PROGRAMS} that can be started"));
    }
    for (part, pattern) in item.patterns() {
        let text = |key: &str| pattern.get(key).and_then(Value::as_str);
        if part == "on" && text("effect") == Some(PROMPT) {
            return Err("a request is no action that a rule can stop: use it in after or just".into());
        }
        match text("by") {
            Some("harness") if part != "on" => continue,
            Some("person") if text("effect") == Some(PROMPT) => {}
            Some("sub") if !agent.tells_helpers() => return Err(format!("{} doesn't say when a helper acts", agent.name())),
            None | Some("model" | "sub") => {}
            Some(who) => return Err(format!("gal doesn't see what {who} does")),
        }
        if let Some(effect) = text("effect").filter(|e| !agent.does(e)) {
            if effect == FINISH {
                return Err(format!("{} lets no program refuse the end of the work", agent.name()));
            }
            if effect == PROMPT {
                return Err(format!("{} lets no program add to a request", agent.name()));
            }
            return Err(format!("no action of {} is called {effect}", agent.name()));
        }
        if let Some(key) = ["result", "text"].into_iter().find(|k| text(k).is_some_and(|r| regex::Regex::new(r).is_err())) {
            return refuses(format!("its {key} isn't a search pattern that can be read"));
        }
    }
    let on = |key: &str| item.on.as_ref().and_then(|on| on.get(key)).and_then(Value::as_str);
    if on("effect") == Some(FINISH) {
        return match (word, value.as_str().and_then(Decision::read)) {
            ("decide", Some(Decision::Ask)) => Ok((Way::Follow, Some("it refuses, because at the end nobody is asked".into()))),
            ("decide", Some(Decision::Allow)) => Err("the end is allowed unless a rule refuses it".into()),
            ("decide", _) if item.is_judged().is_some() => Ok((Way::Follow, Some(MISSES.into()))),
            ("decide" | "say", _) => Ok((Way::Follow, None)),
            _ => Err(format!("at the end nothing can follow {word}")),
        };
    }
    if item.patterns().any(|(_, p)| p.get("effect").is_some_and(|e| e == FINISH)) {
        return refuses(format!("only `on` can have {FINISH}"));
    }
    let (always, reads) = (item.when.is_empty(), on("effect").is_none_or(|e| e == "read"));
    let plain = value.as_str().filter(|_| !names_a_program(value));
    let settings = agent.files().0;
    match word {
        "say" if item.on.is_none() && always && matches!(agent, Agent::Claude | Agent::Antigravity) => Ok((plain.map_or(Way::Follow, |t| Way::Text { paths: Vec::new(), text: t.into() }), None)),
        "say" if item.on.is_none() && always && agent == Agent::Gemini && !theirs.has(NAMES) => Ok((plain.map_or(Way::Follow, |t| Way::Text { paths: Vec::new(), text: t.into() }), None)),
        "say" if item.on.is_none() && always && agent == Agent::Codex && !theirs.has(DEVELOPER) => Ok((plain.map_or(Way::Follow, |t| Way::Setting(DEVELOPER, json!(t))), None)),
        "say" if item.on.is_none() && agent == Agent::Claude => {
            let after = item.when.get("after").filter(|_| item.when.len() == 1).and_then(Value::as_object);
            let path = after.filter(|a| a.len() == 2 && a.get("effect") == Some(&json!("read"))).and_then(|a| paths(a.get("target")?.as_str()?));
            Ok((plain.zip(path).map_or(Way::Follow, |(t, path)| Way::Text { paths: vec![path], text: t.into() }), None))
        }
        "say" => Ok((Way::Follow, None)),
        "set" if item.on.is_some() || !always => Err("a setting can't change during the work".into()),
        "set" => {
            let (name, value) = value.as_object().and_then(|v| v.iter().next().filter(|_| v.len() == 1)).ok_or("write one setting in each item")?;
            let theirs_too = |key: &'static str| if theirs.has(key) { Err(format!("{settings} sets {key} already")) } else { Ok((Way::Setting(key, value.clone()), None)) };
            let fits = value.as_str().is_some_and(|v| agent.has_model(v));
            match (name.as_str(), agent) {
                ("effort", Agent::Claude) => theirs_too("effortLevel"),
                ("effort", Agent::Codex) => theirs_too("model_reasoning_effort"),
                ("effort", _) => Err(format!("{} has no single setting for it", agent.name())),
                ("model", _) if !fits => Err(format!("{} has no model with this name", agent.name())),
                ("model", Agent::Gemini) => theirs_too("model.name"),
                ("model", Agent::Antigravity) => Err(format!("{} takes a model only from your own settings", agent.name())),
                ("model", _) => theirs_too("model"),
                _ => Err(format!("gal doesn't know the setting {name}")),
            }
        }
        "replace" if item.on.is_none() => Err("what the model gets can be added to, and not changed".into()),
        "replace" if on("effect").is_some_and(|e| e != "write" && e != "run") => Err("only what is written or run has a text to change".into()),
        "replace" => Ok((Way::Follow, None)),
        "perform" if item.on.is_some() => Err("a program can't take the place of an action".into()),
        "perform" => Ok((Way::Follow, None)),
        _ => {
            let decision = plain.and_then(Decision::read);
            let there = |d: Decision| always && on("by").is_none() && on("text").is_none() && theirs.rules.iter().any(|(theirs, (effect, target))| *theirs == d && on("effect") == Some(effect) && on("target") == target.as_deref());
            if decision.is_some_and(there) {
                return Ok((Way::Theirs, None));
            }
            // Nothing is let through without somebody who gave the permission and a day when it ends (Theorem 10 of the paper on governance).
            if decision == Some(Decision::Allow) && (item.owner.is_none() || item.until.is_none()) {
                return Err("a permission needs an owner and a date when it ends: add owner = \"a name\" and until = \"2027-03-01\"".into());
            }
            let own = decision.filter(|_| always && on("text").is_none() && matches!(on("by"), None | Some("model"))).and_then(|d| match agent {
                Agent::Claude => claude_rules(d, on("effect"), on("target")),
                Agent::Codex => codex_rule(root, d, on("effect"), on("target"), theirs),
                _ => None,
            });
            match (own, decision) {
                // The agent's settings know no dates, so the program carries a permission too: after its date it asks, also before anybody ran gal apply again.
                (Some(Way::Rules(Decision::Allow, rules, _)), _) => Ok((Way::Rules(Decision::Allow, rules, true), None)),
                (Some(own), _) => Ok((own, None)),
                (None, None) if item.is_judged().is_some() => Ok((Way::Follow, Some(MISSES.into()))),
                (None, Some(Decision::Allow)) => Err(format!("{} decides by itself what it allows, and its settings can't say this", agent.name())),
                (None, Some(Decision::Ask)) if !agent.asks() => Ok((Way::Follow, Some(format!("it refuses, because {} can't ask a person here", agent.name())))),
                (None, Some(Decision::Deny)) if agent == Agent::Codex && on("effect") == Some("read") && on("target").is_some_and(|t| has_many(root, t)) => {
                    Ok((Way::Follow, Some(format!("it is slow when it closes more than {MANY} files, so it sees one only when a command names it"))))
                }
                (None, _) if agent == Agent::Codex && item.on.is_some() && reads => Ok((Way::Follow, Some("it sees a file only when a command names it".into()))),
                (None, _) if agent == Agent::Codex && on("effect") == Some("connect") => Ok((Way::Follow, Some("it sees an address only when a command names it".into()))),
                (None, _) if agent == Agent::Codex && on("effect") == Some("write") => Ok((Way::Follow, Some("it sees a change only in a patch, or when a command names the file".into()))),
                (None, Some(Decision::Deny | Decision::Ask)) if on("effect") == Some("run") && on("target").is_some_and(|t| t.starts_with('*') && t != "*") => {
                    Ok((Way::Follow, Some("it also stops each command with a part that nobody knows before it runs, as in `ls $A`: begin with the name of the command, or use text".into())))
                }
                (None, _) => Ok((Way::Follow, None)),
            }
        }
    }
}

/// The agent's own settings know no dates. So gal carries an item whose first day hasn't come, and says nothing until then.
fn later(item: &Item, (way, note): (Way, Option<String>)) -> Found {
    let Some(day) = item.from.as_ref().filter(|_| item.waits()) else { return Ok((way, note)) };
    match way {
        Way::Setting(name, _) if name != DEVELOPER => Err(format!("it counts from {day} on, and gal can't change a setting by itself: run gal apply then")),
        _ => Ok((Way::Follow, Some(format!("it counts from {day} on{}", if item.then.contains_key("decide") { ", and gal try --past shows what it would stop" } else { "" })))),
    }
}

/// Can a command do what this rule refuses, or asks about?
fn in_a_command(item: &Item) -> bool {
    let effect = item.on.as_ref().and_then(|on| on.get("effect")).and_then(Value::as_str);
    matches!(effect, Some("read" | "write" | "run")) && item.word().and_then(|(_, value)| Decision::read(value.as_str()?)).is_some_and(|d| d > Decision::Allow)
}

/// What is said about each rule that another agent decides (Theorem 17: whoever judges by chance is passed in the end).
const MISSES: &str = "another agent looks at it, and it can miss something";
const DEVELOPER: &str = "developer_instructions";
/// So many refusals in a row Claude Code takes at the end, and then it ends anyway. With 0 it never does.
const GIVES_WAY: &str = "env.CLAUDE_CODE_STOP_HOOK_BLOCK_CAP";

/// Can this program of the project be started?
fn starts(root: &Path, name: &str) -> bool {
    let file = root.join(PROGRAMS).join(name);
    #[cfg(unix)]
    let may = file.metadata().is_ok_and(|m| std::os::unix::fs::PermissionsExt::mode(&m.permissions()) & 0o111 != 0);
    #[cfg(not(unix))]
    let may = true;
    is_a_name(name) && file.is_file() && may
}

fn plain(text: &str) -> bool {
    !text.is_empty() && text.chars().all(|c| c.is_alphanumeric() || "_.-".contains(c))
}

/// A pattern of the format as Claude Code writes one, or none if it can't: there `*` ends at a folder, and here it doesn't.
fn paths(target: &str) -> Option<String> {
    let target = place(target);
    let (folder, last) = target.rsplit_once('/').map_or(("", target.as_str()), |(f, l)| (f, l));
    let before = if folder.is_empty() { String::new() } else { format!("{folder}/") };
    if !folder.split('/').all(|f| folder.is_empty() || plain(f)) {
        return None;
    }
    match last.strip_prefix('*') {
        Some("") => Some(format!("{before}**")),
        Some(end) if plain(end) => Some(format!("{before}**/*{end}")),
        None if plain(last) => Some(target),
        _ => None,
    }
}

fn claude_rules(decision: Decision, effect: Option<&str>, target: Option<&str>) -> Option<Way> {
    let rules = match (effect, target) {
        // The slash at the start means the project's folder. Without it, Claude Code closes every place with this name, however deep.
        (Some("read"), Some(t)) => vec![format!("Read(/{})", paths(t)?)],
        (Some("write"), Some(t)) => vec![format!("Edit(/{})", paths(t)?)],
        (None, Some(t)) if decision != Decision::Allow => vec![format!("Read(/{})", paths(t)?), format!("Edit(/{})", paths(t)?)],
        (Some("run"), None) => vec!["Bash".into()],
        (Some("run"), Some(t)) if !t.trim().is_empty() && !t.contains(['(', ')', '[', '?', ':', '\\', '/']) => vec![format!("Bash({t})")],
        (Some("connect"), None) => vec!["WebFetch".into()],
        (Some("connect"), Some(t)) if plain(t) => vec![format!("WebFetch(domain:{t})")],
        (Some("load"), Some(t)) if plain(t) => vec![format!("Skill({t})")],
        (Some(tool), None) if tool.starts_with("mcp__") => vec![tool.into()],
        _ => return None,
    };
    // Without an effect the item is about every action, and not only about the files that these two rules guard. A command can open an address too.
    // And what Claude Code refuses for a file it also refuses for a command that names the file, but it doesn't ask there.
    let file = matches!(effect, Some("read" | "write"));
    Some(Way::Rules(decision, rules, effect.is_none_or(|e| e == "connect") || file && decision == Decision::Ask))
}

fn codex_rule(root: &Path, decision: Decision, effect: Option<&str>, target: Option<&str>, theirs: &Theirs) -> Option<Way> {
    let target = target?;
    match effect? {
        "read" | "write" if decision == Decision::Deny && !SANDBOX.iter().any(|s| theirs.has(s)) => {
            let path = place(target.strip_suffix("/*").unwrap_or(target));
            // A folder is closed with everything in it. A path that isn't there would show up as an empty file in its sandbox.
            let there = theirs.closed.contains(&path) || root.join(&path).metadata().is_ok_and(|m| m.is_dir() == target.ends_with("/*"));
            let exact = there && !path.is_empty() && path.split('/').all(plain);
            match effect {
                Some("read") if exact && target.ends_with("/*") => Some(Way::Closed(path, "deny")),
                Some("read") => codex_glob(&place(target)).filter(|_| !has_many(root, target)).map(|glob| Way::Closed(glob, "deny")),
                _ => exact.then_some(Way::Closed(path, "read")),
            }
        }
        "run" if decision != Decision::Allow => {
            // `git push *` is every command that starts with the two words. In `git push*` the star belongs to a word, which its rules can't say.
            let words: Vec<String> = target.strip_suffix(" *").unwrap_or(target).split(' ').map(String::from).collect();
            words.iter().all(|w| plain(w)).then_some(Way::Command(words, decision))
        }
        _ => None,
    }
}

/// A pattern of the format as Codex's sandbox writes one: there `*` ends at a folder, and `**/` is any number of folders. One name is a pattern too, `.en[v]` for
/// `.env`: it closes the file as soon as it is there, and shows nothing before.
fn codex_glob(target: &str) -> Option<String> {
    let parts: Vec<String> = target.split('/').map(|part| match part.strip_prefix('*') {
        Some(rest) if rest.is_empty() || plain(rest) => Some(format!("**/{part}")),
        None if plain(part) => Some(part.into()),
        _ => None,
    }).collect::<Option<_>>()?;
    let glob = parts.join("/");
    let (last, before) = (glob.chars().last()?, &glob[..glob.len() - 1]);
    Some(if target.contains('*') || !last.is_ascii_alphanumeric() { glob.clone() } else { format!("{before}[{last}]") })
}

/// Codex starts a sandbox for each command, and that takes 2.5 ms for each file that a pattern closes. With 4,000 it can't start any command (question 026).
const MANY: usize = 100;

fn has_many(root: &Path, target: &str) -> bool {
    let (mut open, mut found) = (vec![(root.to_path_buf(), String::new())], 0);
    while let Some((folder, name)) = open.pop() {
        for one in fs::read_dir(folder).into_iter().flatten().flatten() {
            let path = format!("{name}{}", one.file_name().to_string_lossy());
            match one.file_type() {
                Ok(kind) if kind.is_dir() => open.push((one.path(), path + "/")),
                _ => found += usize::from(form::fits(target, &path)),
            }
        }
        if found > MANY {
            return true;
        }
    }
    false
}

/// Settings with which a person already chose what Codex may do.
const SANDBOX: [&str; 4] = ["default_permissions", "permissions", "sandbox_mode", "sandbox_workspace_write"];

/// Everything that one agent should have, and what a person would want to know about it.
pub struct Plan {
    pub agent: Agent,
    ways: Vec<Found>,
    /// Each item without its words, in the order of `ways`: a report names those that don't arrive.
    names: Vec<String>,
    wrote: Wrote,
    changes: Vec<Change>,
    /// The tool servers of the project, and why this agent can't have one.
    servers: Servers,
    /// Does the record say what it should say? `gal follow` relies on it.
    recorded: bool,
    /// Does the agent ask `gal` on this computer?
    asked: bool,
}

#[derive(Debug, PartialEq)]
pub(crate) enum Change {
    Write(&'static str, String),
    /// A file of our own, with its new text.
    Ours(String, String),
    Remove(String),
    /// `.claude/skills`, as a link to the folder that all agents share.
    Link,
}

impl Change {
    fn path(&self) -> &str {
        match self {
            Change::Write(path, _) => path,
            Change::Ours(path, _) | Change::Remove(path) => path,
            Change::Link => LINK,
        }
    }
}

pub(crate) fn text_of(root: &Path, path: &str) -> Result<Option<String>, String> {
    match fs::read_to_string(root.join(path)) {
        Ok(text) => Ok(Some(text)),
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => Ok(None),
        Err(e) => Err(format!("{path} can't be read: {}", e.kind())),
    }
}

const ON_THIS_COMPUTER: &str = "the settings on this computer switch off";

impl Plan {
    /// Does the agent ask gal at every step, to carry one of these items?
    pub fn hooked(&self) -> bool {
        !self.wrote.follows.is_empty()
    }

    /// The items that the agent's own settings hold, and gal only where it is sure.
    pub fn helps(&self) -> &BTreeSet<usize> {
        &self.wrote.helps
    }

    /// What `items` ask for, against what is in the project now. Nothing is written.
    pub fn new(root: &Path, items: &[Item], agent: Agent, record: &Record) -> Result<Plan, String> {
        Plan::of(root, items, servers::of(root, agent)?, root.join(form::FILE).is_file(), agent, record)
    }

    /// With no items and no tool servers, and as if the project had no `.agents/rules.gal`, all that we wrote goes.
    fn of(root: &Path, items: &[Item], servers: Servers, says: bool, agent: Agent, record: &Record) -> Result<Plan, String> {
        let before = record.wrote(agent);
        let (settings, programs) = agent.files();
        let mut parts = Parts::open(root, agent, &before)?;
        let mut theirs = parts.theirs(root);
        let was = before.settings.get("permissions.gal").and_then(|p| p["filesystem"][":workspace_roots"].as_object());
        theirs.closed = was.into_iter().flat_map(Map::keys).cloned().collect();
        let mut ways: Vec<Found> = items.iter().map(|item| way(root, item, agent, &theirs).and_then(|found| later(item, found))).collect();
        for (item, found) in items.iter().zip(&mut ways).filter(|(i, f)| f.is_ok() && i.is_at_the_end() && i.then.contains_key("say")) {
            if !items.iter().any(|i| i.on == item.on && i.when == item.when && i.then.contains_key("decide")) {
                *found = Err("at the end a text is only heard together with decide".into());
            }
        }
        let mut wrote = Wrote::default();
        let mut files: BTreeMap<String, String> = BTreeMap::new();
        let (mut texts, mut closed, mut commands): (Vec<String>, Vec<(String, &str)>, Vec<String>) = Default::default();
        for (n, found) in ways.iter().enumerate() {
            match found {
                Ok((Way::Text { paths, text }, _)) if paths.is_empty() => texts.push(text.clone()),
                Ok((Way::Text { paths, text }, _)) => drop(files.insert(format!("{TEXTS}{}.md", n + 1), format!("---\npaths:\n{}---\n\n{}\n", paths.iter().map(|p| format!("  - {}\n", json!(p))).collect::<String>(), text.trim()))),
                Ok((Way::Rules(decision, rules, more), _)) => {
                    rules.iter().for_each(|r| wrote.rule(*decision, r.clone()));
                    if *more { &mut wrote.follows } else { &mut wrote.helps }.insert(n);
                }
                Ok((Way::Setting(DEVELOPER, text), _)) => texts.extend(text.as_str().map(String::from)),
                Ok((Way::Setting(name, value), _)) => drop(wrote.settings.insert(name.to_string(), value.clone())),
                Ok((Way::Closed(path, word), _)) => closed.push((path.clone(), word)),
                Ok((Way::Command(words, decision), _)) => {
                    commands.push(format!("prefix_rule(pattern = {}, decision = {:?})\n", json!(words), if *decision == Decision::Deny { "forbidden" } else { "prompt" }));
                    // gal can't ask there.
                    wrote.helps.extend((*decision == Decision::Deny).then_some(n));
                }
                Ok((Way::Follow, _)) => drop(wrote.follows.insert(n)),
                Ok((Way::Theirs, _)) => drop(wrote.helps.insert(n)),
                Err(_) => {}
            }
        }
        wrote.helps.retain(|n| in_a_command(&items[*n]));
        wrote.ends = wrote.follows.iter().any(|n| items[*n].is_at_the_end());
        wrote.requests = wrote.follows.iter().map(|n| &items[*n]).filter(|item| item.looks_at_requests()).map(Item::is_control).max();
        // A text that only says why the agent's own settings refuse something isn't needed for the refusal. OpenCode's plugin can't go on without gal.
        let explains = |said: &Item| {
            let holds = |(n, item): (usize, &Item)| item.on == said.on && item.when == said.when && item.then.contains_key("decide") && ways[n].is_ok() && !wrote.follows.contains(&n);
            said.word().is_some_and(|(word, _)| word == "say") && items.iter().enumerate().any(holds)
        };
        wrote.tells = agent != Agent::OpenCode && !wrote.follows.is_empty() && wrote.follows.iter().all(|n| explains(&items[*n]));
        let texts = texts.iter().map(|t| t.trim()).collect::<Vec<_>>().join("\n\n");
        let skills = says && root.join(SKILLS).is_dir();
        let tools = agent.servers_key();
        for (name, server) in &servers {
            let key = format!("{tools}.{name}");
            if let Some(server) = server.as_ref().ok().filter(|_| !tools.is_empty() && !theirs.has(&key)) {
                wrote.settings.insert(key, server.clone());
            }
        }
        match agent {
            Agent::Claude => {
                // Otherwise it hands over what was refused eight times in a row.
                if wrote.ends {
                    if theirs.has(GIVES_WAY) {
                        for found in items.iter().zip(&mut ways).filter(|(i, _)| i.is_at_the_end()).filter_map(|(_, f)| f.as_mut().ok()) {
                            found.1 = Some(format!("your setting {GIVES_WAY} says after how many refusals it ends anyway"));
                        }
                    } else {
                        wrote.settings.insert(GIVES_WAY.into(), json!("0"));
                    }
                }
                if !texts.is_empty() {
                    files.insert(format!("{TEXTS}always.md"), texts + "\n");
                }
                // Who can change a program that gal starts can do what it can do.
                if items.iter().any(Item::is_control) || !wrote.follows.is_empty() {
                    OWN.iter().for_each(|path| wrote.rule(Decision::Ask, format!("Edit(/{path})")));
                    // The settings in the home folder can switch gal off here too, and a file tool doesn't always ask `gal follow`.
                    // Those in an agent's own folder there. Antigravity CLI's others are read only in a project.
                    let home = Agent::ALL.into_iter().flat_map(|agent| managed::switches(agent).iter()).filter(|path| [".claude/", ".codex/", ".gemini/"].iter().any(|own| path.starts_with(own)));
                    home.for_each(|path| wrote.rule(Decision::Ask, format!("Edit(~/{path})")));
                }
            }
            Agent::Codex => {
                if !texts.is_empty() {
                    wrote.settings.insert(DEVELOPER.into(), json!(texts));
                }
                if !closed.is_empty() {
                    // The strictest word for a path counts.
                    closed.sort_by_key(|(_, word)| *word != "read");
                    let roots: Map<String, Value> = [(".".to_string(), json!("write"))].into_iter().chain(closed.into_iter().map(|(path, word)| (path, json!(word)))).collect();
                    wrote.settings.insert("default_permissions".into(), json!("gal"));
                    wrote.settings.insert("permissions.gal".into(), json!({ "extends": ":workspace", "filesystem": { ":workspace_roots": roots } }));
                }
                if skills && !theirs.has(DESCRIPTIONS) {
                    wrote.settings.insert(DESCRIPTIONS.into(), json!(false));
                }
                if !commands.is_empty() {
                    files.insert(COMMANDS.into(), commands.concat());
                }
            }
            Agent::Gemini => {
                let shared = says && root.join("AGENTS.md").is_file();
                if !theirs.has(NAMES) && (shared || !texts.is_empty()) {
                    // A person can have a GEMINI.md of their own for all projects, so that name stays.
                    let names = [shared.then_some("AGENTS.md"), Some("GEMINI.md"), (!texts.is_empty()).then_some(GEMINI_TEXT)];
                    wrote.settings.insert(NAMES.into(), names.into_iter().flatten().collect());
                }
                if !texts.is_empty() {
                    files.insert(GEMINI_TEXT.into(), texts + "\n");
                }
            }
            Agent::Antigravity => {
                // No setting of it changes this.
                for found in items.iter().zip(&mut ways).filter(|(i, _)| i.is_at_the_end()).filter_map(|(_, f)| f.as_mut().ok()) {
                    found.1 = Some("it ends anyway after ten refusals of one request".into());
                }
                if !texts.is_empty() {
                    files.insert(ANTIGRAVITY_TEXT.into(), format!("---\ntrigger: always_on\n---\n{texts}\n"));
                }
            }
            Agent::OpenCode => {
                if !wrote.follows.is_empty() {
                    files.insert(PLUGIN.into(), PLUGIN_TEXT.into());
                }
            }
        }
        let mut changes = Vec::new();
        // A rule that a person wrote too stays theirs.
        for (word, rules) in &mut wrote.rules {
            rules.retain(|r| !parts.json.get("permissions").and_then(|p| p[word.as_str()].as_array()).is_some_and(|l| l.iter().any(|theirs| theirs == r)));
        }
        wrote.rules.retain(|_, rules| !rules.is_empty());
        parts.put(&wrote)?;
        let mut write = |path: &'static str, was: &Option<String>, now: Option<String>| match now {
            Some(now) if was.as_ref() != Some(&now) => changes.push(Change::Write(path, now)),
            None if was.is_some() => changes.push(Change::Remove(path.into())),
            _ => {}
        };
        write(settings, &parts.was.0, parts.settings());
        if programs != settings {
            write(programs, &parts.was.1, parts.programs());
        }
        wrote.files = files.keys().cloned().collect();
        for (path, text) in files {
            if text_of(root, &path)?.as_ref() != Some(&text) {
                changes.push(Change::Ours(path, text));
            }
        }
        if cfg!(unix) && agent == Agent::Claude && skills {
            let there = root.join(LINK).symlink_metadata().is_ok();
            if !there {
                changes.push(Change::Link);
            }
            if !there || before.files.contains(LINK) {
                wrote.files.insert(LINK.into());
            }
        }
        // Only files with our names, whatever a record says.
        let ours = |path: &&String| match path.as_str() {
            LINK => root.join(LINK).is_symlink(),
            path => (path.starts_with(TEXTS) && !path.contains("..") || [COMMANDS, GEMINI_TEXT, ANTIGRAVITY_TEXT, PLUGIN].contains(&path)) && root.join(path).is_file(),
        };
        changes.extend(before.files.iter().filter(ours).filter(|p| !wrote.files.contains(*p)).map(|p| Change::Remove(p.clone())));
        let recorded = before == wrote;
        // What somebody switched off on this computer doesn't arrive here. The files stay the same, because the others in the project get them too.
        let ignores = managed::ignores(agent, root);
        let carried = !wrote.follows.is_empty() && !ignores.hooks;
        for (n, way) in ways.iter_mut().enumerate() {
            match way {
                Ok((Way::Rules(..) | Way::Theirs, _)) if ignores.rules && !carried => *way = Err(format!("{ON_THIS_COMPUTER} a project's permission rules")),
                // gal carries it there, but its hook for a rule that it only explains lets the action go on when gal gives no answer.
                Ok((Way::Rules(..) | Way::Theirs, why @ None)) if ignores.rules && wrote.tells => *why = Some(format!("only a working gal refuses it here, because {ON_THIS_COMPUTER} a project's permission rules")),
                // The agent's own rules carry it, and not what gal adds to them.
                Ok((Way::Rules(decision, _, true), why)) if ignores.hooks => {
                    let half = if *decision == Decision::Allow { "it doesn't end on its date" } else { "it holds only for the agent's own tools" };
                    *why = Some(format!("{half}, because {ON_THIS_COMPUTER} the programs that a project starts"));
                }
                Ok((Way::Follow, _)) if ignores.hooks => *way = Err(format!("{ON_THIS_COMPUTER} the programs that a project starts")),
                Ok((_, why @ None)) if ignores.hooks && wrote.helps.contains(&n) => *why = Some(format!("some ways to write a command get past it, because {ON_THIS_COMPUTER} the programs that a project starts")),
                _ => {}
            }
        }
        let asked = !ignores.hooks && !(wrote.helps.is_empty() && wrote.follows.is_empty());
        let names = items.iter().map(named).collect();
        Ok(Plan { agent, ways, names, wrote, changes, servers, recorded, asked })
    }

    /// What is ours in the files of this agent when only these changes were made.
    fn half_done(&self, record: &Record, done: &[&Change]) -> Wrote {
        let (was, settings) = (record.wrote(self.agent), self.agent.files().0);
        let files = &was.files | &self.wrote.files;
        let new = done.iter().any(|c| c.path() == settings) || !self.changes.iter().any(|c| c.path() == settings);
        Wrote { files, ..if new { self.wrote.clone() } else { was } }
    }

    /// Does the agent have everything that can reach it?
    pub fn is_done(&self) -> bool {
        self.changes.is_empty() && self.recorded
    }

    /// The answer for all items together.
    pub fn cell(&self) -> Cell {
        let missing: Vec<&str> = self.ways.iter().zip(&self.names).filter(|(way, _)| !matches!(way, Ok((_, None)))).map(|(_, name)| name.as_str()).collect();
        if missing.is_empty() {
            return Cell { answer: Answer::Yes, why: None };
        }
        if self.ways.iter().all(Result::is_err) {
            return Cell { answer: Answer::No, why: Some("nothing in it can be told to this agent".into()) };
        }
        // Three by name: the services take no line that is longer than 500 bytes.
        let more = missing.len().checked_sub(3).filter(|n| *n > 0).map_or(String::new(), |n| format!(" and {n} more"));
        let named = missing.iter().take(3).copied().collect::<Vec<_>>().join(", ");
        Cell { answer: Answer::Partly, why: Some(format!("{} of {} items don't arrive, or not fully: {named}{more} (gal apply --dry-run says why)", missing.len(), self.ways.len())) }
    }
}

/// The two files of an agent with our own part taken out, ready to take the new one. For Codex and Antigravity CLI they are two, and for the others one, in JSON.
struct Parts {
    agent: Agent,
    /// Behind the name of the agent in each of our commands: nothing for the project's rules, ` company` for those of a company.
    whose: &'static str,
    was: (Option<String>, Option<String>),
    json: Map<String, Value>,
    toml: DocumentMut,
    /// The file of Antigravity CLI with the programs, which names each entry: ours is `gal`, or `gal company`.
    named: Map<String, Value>,
}

impl Parts {
    fn open(root: &Path, agent: Agent, before: &Wrote) -> Result<Parts, String> {
        Parts::of(root, agent, before, "", agent.files())
    }

    fn of(root: &Path, agent: Agent, before: &Wrote, whose: &'static str, (settings, programs): (&str, &str)) -> Result<Parts, String> {
        let was = (text_of(root, settings)?, if programs == settings { None } else { text_of(root, programs)? });
        let (json, toml) = if agent == Agent::Codex { (&was.1, was.0.as_ref()) } else { (&was.0, None) };
        let object = |text: &Option<String>, name: &str| -> Result<Map<String, Value>, String> {
            let all: Value = text.as_ref().filter(|t| !t.trim().is_empty()).map_or(Ok(json!({})), |t| serde_json::from_str(t).map_err(|e| format!("{name} can't be read: line {} isn't valid JSON", e.line())))?;
            match all {
                Value::Object(all) => Ok(all),
                _ => Err(format!("{name} can't be read: it isn't a JSON object")),
            }
        };
        let json = object(json, if agent == Agent::Codex { programs } else { settings })?;
        let named = if agent == Agent::Antigravity { object(&was.1, programs)? } else { Map::new() };
        let toml: DocumentMut = toml.map_or(Ok(DocumentMut::new()), |t| t.parse()).map_err(|e: toml_edit::TomlError| format!("{CODEX} isn't TOML: {}", e.message()))?;
        let mut parts = Parts { agent, whose, was, json, toml, named };
        parts.take(before);
        Ok(parts)
    }

    /// Our entry in the file of Antigravity CLI.
    fn entry(&self) -> String {
        format!("gal{}", self.whose)
    }

    fn take(&mut self, before: &Wrote) {
        let ours = format!("gal follow {}{} |", self.agent.word(), self.whose);
        let entry = self.entry();
        if self.named.get(&entry).is_some_and(|one| one.to_string().contains(&ours)) {
            self.named.shift_remove(&entry);
        }
        if let Some(Value::Object(hooks)) = self.json.get_mut("hooks") {
            for groups in hooks.values_mut().filter_map(Value::as_array_mut) {
                groups.retain_mut(|group| {
                    let Some(programs) = group.get_mut("hooks").and_then(Value::as_array_mut) else { return true };
                    let all = programs.len();
                    programs.retain(|p| !p["command"].as_str().is_some_and(|c| c.starts_with(&ours)));
                    // A person can have put a program of their own beside it.
                    programs.len() == all || !programs.is_empty()
                });
            }
            hooks.retain(|_, groups| groups.as_array().is_none_or(|g| !g.is_empty()));
        }
        if let Some(Value::Object(permissions)) = self.json.get_mut("permissions") {
            for (word, rules) in &before.rules {
                if let Some(list) = permissions.get_mut(word).and_then(Value::as_array_mut) {
                    list.retain(|r| !r.as_str().is_some_and(|r| rules.iter().any(|ours| ours == r)));
                }
            }
            permissions.retain(|word, list| !before.rules.contains_key(word) || list.as_array().is_none_or(|l| !l.is_empty()));
        }
        for name in ["hooks", "permissions"] {
            if self.json.get(name).and_then(Value::as_object).is_some_and(Map::is_empty) {
                self.json.shift_remove(name);
            }
        }
        for (name, value) in &before.settings {
            if self.agent == Agent::Codex {
                take(&mut self.toml, name, value);
                continue;
            }
            match name.split_once('.') {
                Some((part, key)) => {
                    let Some(inside) = self.json.get_mut(part).and_then(Value::as_object_mut) else { continue };
                    if inside.get(key) == Some(value) {
                        inside.shift_remove(key);
                    }
                    if inside.is_empty() {
                        self.json.shift_remove(part);
                    }
                }
                None if self.json.get(name) == Some(value) => drop(self.json.shift_remove(name)),
                None => {}
            }
        }
    }

    fn theirs(&self, root: &Path) -> Theirs {
        let mut names = Vec::new();
        for (key, value) in self.json.iter().filter(|_| self.agent != Agent::Codex) {
            names.push(key.clone());
            names.extend(value.as_object().into_iter().flatten().map(|(k, _)| format!("{key}.{k}")));
        }
        for (key, item) in self.toml.iter() {
            names.push(key.into());
            names.extend(item.as_table_like().into_iter().flat_map(|t| t.iter()).map(|(k, _)| format!("{key}.{k}")));
        }
        let rules = if self.agent == Agent::Claude { rules_of(root, &Value::Object(self.json.clone())) } else { Vec::new() };
        Theirs { names, closed: Vec::new(), rules: rules.into_iter().filter_map(|(word, _, places)| Some((Decision::read(word)?, places))).flat_map(|(d, places)| places.into_iter().map(move |p| (d, p))).collect() }
    }

    fn put(&mut self, wrote: &Wrote) -> Result<(), String> {
        let wrong = |name: &str| format!("{} has {name} in a shape that isn't expected", self.agent.files().1);
        if !wrote.rules.is_empty() {
            let permissions = self.json.entry("permissions").or_insert(json!({})).as_object_mut().ok_or(wrong("permissions"))?;
            for (word, rules) in &wrote.rules {
                let list = permissions.entry(word).or_insert(json!([])).as_array_mut().ok_or(wrong(word))?;
                list.extend(rules.iter().map(|r| json!(r)));
            }
        }
        if !wrote.follows.is_empty() && !self.agent.moments().is_empty() {
            let asked = self.agent.asked().filter(|_| wrote.requests.is_some());
            let mut moments: Vec<&str> = self.agent.moments().iter().copied().chain(self.agent.end().filter(|_| wrote.ends)).collect();
            moments.extend(asked.filter(|a| !moments.contains(a)));
            let all = moments.into_iter().map(|moment| {
                // Where only a text hangs on a request, or none does, asking the model never waits for gal.
                let tells = wrote.tells || self.agent.asked() == Some(moment) && wrote.requests != Some(true);
                (moment, if tells { self.agent.tells() } else { self.agent.starts(moment, self.whose) })
            });
            if self.agent == Agent::Antigravity {
                // Only what is about a tool says which one.
                let events: Map<String, Value> = all.map(|(moment, one)| (moment.to_string(), if moment.ends_with("ToolUse") { json!([{ "matcher": "", "hooks": [one] }]) } else { json!([one]) })).collect();
                self.named.insert(self.entry(), events.into());
            } else {
                let hooks = self.json.entry("hooks").or_insert(json!({})).as_object_mut().ok_or(wrong("hooks"))?;
                for (moment, one) in all {
                    let ours = json!({ "hooks": [one] });
                    hooks.entry(moment).or_insert(json!([])).as_array_mut().ok_or(wrong(moment))?.push(ours);
                }
            }
        } else if let Some(ours) = self.agent.asks_along().filter(|_| !wrote.helps.is_empty()) {
            let hooks = self.json.entry("hooks").or_insert(json!({})).as_object_mut().ok_or(wrong("hooks"))?;
            hooks.entry("PreToolUse").or_insert(json!([])).as_array_mut().ok_or(wrong("PreToolUse"))?.push(ours);
        }
        for (name, value) in &wrote.settings {
            match name.split_once('.') {
                _ if self.agent == Agent::Codex => put(&mut self.toml, name, value)?,
                Some((part, key)) => drop(self.json.entry(part).or_insert(json!({})).as_object_mut().ok_or(wrong(part))?.insert(key.into(), value.clone())),
                None => drop(self.json.insert(name.clone(), value.clone())),
            }
        }
        Ok(())
    }

    /// The text of a JSON file: as it was when nothing in it changed, and none when nothing is left in it.
    fn json(all: &Map<String, Value>, was: &Option<String>) -> Option<String> {
        let same = was.as_ref().filter(|t| serde_json::from_str::<Value>(t).is_ok_and(|v| v.as_object() == Some(all)));
        let new = || {
            // With the spaces that this person uses.
            let space = was.iter().flat_map(|t| t.lines()).map(|l| &l[..l.len() - l.trim_start().len()]).find(|s| !s.is_empty()).unwrap_or("  ");
            let mut out = Vec::new();
            all.serialize(&mut serde_json::Serializer::with_formatter(&mut out, PrettyFormatter::with_indent(space.as_bytes()))).ok()?;
            String::from_utf8(out).ok().map(|t| t + "\n")
        };
        if all.is_empty() { None } else { same.cloned().or_else(new) }
    }

    fn settings(&self) -> Option<String> {
        match self.agent {
            Agent::Codex => Some(self.toml.to_string()).filter(|t| !t.trim().is_empty()).map(|t| if self.was.0.is_none() { t.trim_start().into() } else { t }),
            _ => Parts::json(&self.json, &self.was.0),
        }
    }

    fn programs(&self) -> Option<String> {
        Parts::json(if self.agent == Agent::Antigravity { &self.named } else { &self.json }, &self.was.1)
    }
}

/// A value of JSON in the settings of Codex.
fn toml(value: &Value) -> Option<Toml> {
    let text = toml::to_string(&json!({ "is": value })).ok()?;
    text.parse::<DocumentMut>().ok()?.remove("is")
}

/// Takes a setting out, if it still has the value that we gave it.
fn take(doc: &mut DocumentMut, name: &str, value: &Value) {
    let is_ours = |item: &Toml| same(item, value);
    match name.split_once('.') {
        None => {
            if doc.get(name).is_some_and(is_ours) {
                doc.remove(name);
            }
        }
        Some((table, key)) => {
            let Some(inside) = doc.get_mut(table).and_then(Toml::as_table_like_mut) else { return };
            if inside.get(key).is_some_and(is_ours) {
                inside.remove(key);
            }
            if inside.is_empty() {
                doc.remove(table);
            }
        }
    }
}

fn same(item: &Toml, value: &Value) -> bool {
    let mut doc = DocumentMut::new();
    doc.insert("is", item.clone());
    doc.to_string().parse::<toml::Table>().ok().and_then(|t| serde_json::to_value(t).ok()).is_some_and(|v| &v["is"] == value)
}

fn put(doc: &mut DocumentMut, name: &str, value: &Value) -> Result<(), String> {
    let mut item = toml(value).ok_or(format!("{name} can't be written"))?;
    if let Some(table) = item.as_table_mut() {
        table.decor_mut().set_prefix("\n");
    }
    match name.split_once('.') {
        None => drop(doc.insert(name, item)),
        Some((table, key)) => {
            let mut new = toml_edit::Table::new();
            new.set_implicit(true);
            new.decor_mut().set_prefix("\n");
            let inside = doc.entry(table).or_insert(Toml::Table(new)).as_table_like_mut().ok_or(format!("{CODEX} has {table} in a shape that isn't expected"))?;
            inside.insert(key, item);
        }
    }
    Ok(())
}

/// The settings that an agent takes from the home folder, with the programs in them that ask for a company's rules, or without them. None if they are so already.
pub fn at_home(home: &Path, agent: Agent, on: bool) -> Result<Option<(String, Option<String>)>, String> {
    let files = agent.files_at_home();
    let mut parts = Parts::of(home, agent, &Wrote::default(), " company", files).map_err(|why| format!("~/{why}"))?;
    if on {
        // Which of the rules are in a set can change at any time, so it is asked at every moment.
        parts.put(&Wrote { follows: BTreeSet::from([0]), ends: true, requests: Some(true), ..Wrote::default() })?;
    }
    let path = files.1;
    let (was, new) = if files.0 == files.1 { (&parts.was.0, parts.settings()) } else { (&parts.was.1, parts.programs()) };
    Ok(if *was == new { None } else { Some((path.into(), new)) })
}

/// What the project says once, or none when it says nothing. `Err` says what is wrong with the file.
pub fn items(root: &Path) -> Option<Result<(String, Vec<Item>), String>> {
    let text = text_of(root, form::FILE).transpose()?;
    Some(text.and_then(|text| form::read(&text).map(|items| (text, form::in_force(items)))))
}

/// The files of the project without those that hold nothing but what we wrote.
pub fn without_ours(root: &Path, files: &[Walked]) -> Vec<Walked> {
    let record = Record::read(root).unwrap_or_default();
    let empty = |agent: Agent, path: &str| {
        let ours = |p: Parts| if agent.files().0 == path { p.settings() } else { p.programs() };
        record.has(agent) && Parts::open(root, agent, &record.wrote(agent)).is_ok_and(|p| ours(p).is_none())
    };
    let ours = |path: &str| path.starts_with(TEXTS) || [COMMANDS, GEMINI_TEXT, ANTIGRAVITY_TEXT, PLUGIN].contains(&path) || Agent::ALL.into_iter().any(|a| (a.files().0 == path || a.files().1 == path) && empty(a, path));
    files.iter().filter(|f| !ours(&f.path)).cloned().collect()
}


/// What each item is called where others see it.
pub(crate) fn names(items: &[Item]) -> Vec<String> {
    unique(items.iter().map(label))
}

/// Names that are short enough to send, and no two alike.
pub(crate) fn unique(names: impl Iterator<Item = String>) -> Vec<String> {
    let mut seen: BTreeMap<String, usize> = BTreeMap::new();
    let one = |mut name: String| {
        // The services take no line that is longer than 500 bytes.
        while name.len() > 300 {
            name.pop();
        }
        let n = seen.entry(name.clone()).or_default();
        *n += 1;
        if *n > 1 { format!("{name} ({n})") } else { name }
    };
    names.map(one).collect()
}

/// An item without its words, which stay on this computer: what it does, and on what.
fn named(item: &Item) -> String {
    let does = item.then.get("decide").and_then(Value::as_str).or_else(|| item.word().map(|(word, _)| word)).unwrap_or("?");
    let on = item.on.iter().flat_map(|on| ["by", "effect", "target"].iter().filter_map(|k| on.get(*k).and_then(Value::as_str)));
    let name = [does].into_iter().chain(on).collect::<Vec<_>>().join(" ");
    // The service counts bytes. Keep a valid UTF-8 prefix even for long non-ASCII targets.
    let mut end = name.len().min(80);
    while !name.is_char_boundary(end) {
        end -= 1;
    }
    name[..end].to_owned()
}

#[test]
fn report_labels_fit_the_service_and_never_split_utf8() {
    let mut items = form::read("[[control]]\non = { effect = \"read\", target = \"folder\" }\ndecide = \"deny\"\n\n[end]\n").unwrap();
    let item = &mut items[0];
    for (target, expected) in [("a".repeat(70), "a".repeat(70)), ("a".repeat(71), "a".repeat(70)), ("界".repeat(80), "界".repeat(23))] {
        item.on.as_mut().unwrap().insert("target".into(), Value::String(target));
        assert_eq!(named(item), format!("deny read {expected}"));
    }
}

/// An item in a few words.
pub(crate) fn label(item: &Item) -> String {
    let one = |p: &Map<String, Value>| ["by", "effect", "target", "text"].iter().filter_map(|k| p.get(*k).and_then(Value::as_str)).collect::<Vec<_>>().join(" ");
    let first = item.word().map_or("?".into(), |(word, value)| match (word, value) {
        ("decide", v) => v.as_str().unwrap_or(if form::judged(v).is_some() { "judge" } else { "decide" }).into(),
        ("say", Value::String(text)) => format!("say {:?}", text.split_whitespace().collect::<Vec<_>>().join(" ")),
        ("say", v) if form::remembered(v).is_some() => format!("say what {} remembers", form::remembered(v).map_or("?", memory::called)),
        ("set", Value::Object(v)) => format!("set {}", v.iter().map(|(k, v)| format!("{k} {}", v.as_str().unwrap_or("?"))).collect::<Vec<_>>().join(", ")),
        ("replace", Value::Array(v)) => format!("replace {}", v[0]),
        (word, Value::String(v)) => format!("{word} {v}"),
        (word, v) => format!("{word} {}", v["program"].as_str().unwrap_or("?")),
    });
    let on = item.on.as_ref().map(|on| format!(" {}", one(on))).unwrap_or_default();
    let when = item.when.iter().map(|(k, v)| match (k.as_str(), v) {
        ("events", n) => format!(", after {n} steps"),
        ("program", name) => format!(", when {} says so", name.as_str().unwrap_or("?")),
        (k, v) => format!(", {k} {}", v.as_object().map(one).unwrap_or_default()),
    });
    format!("{first}{on}{}", when.collect::<String>())
}

/// The agents to write for: those asked for, or those that are here, and always those that were written for before.
fn agents(files: &[Walked], asked: &[Agent], record: &Record) -> Vec<Agent> {
    let path = std::env::var_os("PATH");
    let here = if asked.is_empty() { report::yours(files, path.as_deref(), &[]) } else { asked.iter().map(|a| a.id().to_string()).collect() };
    let some: Vec<Agent> = Agent::ALL.into_iter().filter(|a| here.contains(a.id()) || record.has(*a)).collect();
    if some.is_empty() { vec![Agent::Claude, Agent::Codex] } else { some }
}

pub fn run(args: Vec<String>) -> i32 {
    if args.windows(2).any(|two| two == ["--for", "cursor"]) {
        return cursor::apply(args);
    }
    let (mut folder, mut asked, mut dry, mut import, mut remove) = (None, Vec::new(), false, false, false);
    let mut args = args.into_iter();
    while let Some(arg) = args.next() {
        match arg.as_str() {
            "-h" | "--help" => {
                println!("{USAGE}");
                return 0;
            }
            "--dry-run" => dry = true,
            "--import" => import = true,
            "--remove" => remove = true,
            "--for" => match args.next().as_deref().and_then(Agent::read) {
                Some(agent) => asked.push(agent),
                None => {
                    eprintln!("gal apply: --for needs claude, codex, gemini, agy, opencode or cursor");
                    return 2;
                }
            },
            other if other.starts_with('-') || folder.is_some() => {
                eprintln!("gal apply: {other} isn't expected here\n{USAGE}");
                return 2;
            }
            _ => folder = Some(PathBuf::from(arg)),
        }
    }
    if remove && (import || !asked.is_empty()) {
        eprintln!("gal apply: --remove takes out everything, so it goes without --import and --for");
        return 2;
    }
    let folder = folder.unwrap_or_else(|| ".".into());
    let started = if import { take_over(&folder, dry) } else { Ok(String::new()) };
    match started.map_err(Wrong::from).and_then(|first| if import && dry { Ok(first) } else { Ok(first + &apply(&folder, &asked, dry, remove)?) }) {
        Ok(text) => {
            print!("{text}");
            0
        }
        Err(Wrong { why, half }) => {
            eprintln!("gal apply: {why}.\n{}", if half { "Some files are changed already. Mend this, and run the same command again." } else { "Nothing was changed." });
            1
        }
    }
}

/// Why it didn't work, and whether a part of it is written.
struct Wrong {
    why: String,
    half: bool,
}

impl From<String> for Wrong {
    fn from(why: String) -> Self {
        Wrong { why, half: false }
    }
}

fn apply(folder: &Path, asked: &[Agent], dry: bool, remove: bool) -> Result<String, Wrong> {
    let root = folder.canonicalize().map_err(|e| format!("can't read {}: {}", folder.display(), e.kind()))?;
    let files = walk(&root, Limits::default()).map_err(|e| format!("can't read {}: {}", folder.display(), e.kind()))?.files;
    let record = Record::read(&root)?;
    let (text, items) = match items(&root) {
        _ if remove => Default::default(),
        Some(found) => found.map_err(|why| format!("{}: {why}", form::FILE))?,
        // The tool servers can go to the other agents without it.
        None if record == Record::default() && servers::of(&root, Agent::Codex)?.is_empty() => return Err(format!("there is no {} here. This is how one looks:\n\n{EXAMPLE}\nAll that it can say: https://github.com/gal-run/gal/blob/main/products/gal/docs/format.md", form::FILE).into()),
        // The file was taken away, so what we wrote goes too.
        None => Default::default(),
    };
    let plans = if remove {
        Agent::ALL.into_iter().filter(|a| record.has(*a)).map(|a| Plan::of(&root, &[], Servers::default(), false, a, &record)).collect::<Result<Vec<_>, _>>()?
    } else {
        agents(&files, asked, &record).into_iter().map(|a| Plan::new(&root, &items, a, &record)).collect::<Result<Vec<_>, _>>()?
    };
    // Cursor gets its hook only when somebody asks for it, but it goes with everything else.
    let hook = if remove { cursor::change(&root, None)? } else { None };
    let changed: Vec<&Change> = plans.iter().flat_map(|p| &p.changes).chain(&hook).collect();
    if !dry {
        let new = Record::new(&text, plans.iter().map(|p| (p.agent.id().to_string(), p.wrote.clone())).collect());
        // Everything is checked before the first file is written.
        let all: Vec<PathBuf> = changed.iter().map(|c| c.path()).chain([RECORD]).map(|p| inside(&root, p)).collect::<Result<_, _>>()?;
        let half = !changed.is_empty();
        for (n, (change, path)) in changed.iter().zip(&all).enumerate() {
            if let Err(e) = carry_out(change, path) {
                if n > 0 {
                    // What is written by now has to be known as ours. Without the sum of the file, `gal follow` counts every item.
                    let new = Record::new("", plans.iter().map(|p| (p.agent.id().to_string(), p.half_done(&record, &changed[..n]))).collect());
                    let _ = serde_json::to_string_pretty(&new).map(|text| write(&all[all.len() - 1], &(text + "\n")));
                }
                return Err(Wrong { why: format!("{} can't be written: {}", change.path(), e.kind()), half: n > 0 });
            }
        }
        if plans.iter().all(|p| p.wrote == Wrote::default()) && text.is_empty() {
            let _ = fs::remove_file(root.join(RECORD));
        } else if new == record {
            // Its time says since when the agents have the rules (`watch`).
            let _ = fs::File::options().append(true).open(root.join(RECORD)).and_then(|f| f.set_modified(std::time::SystemTime::now()));
        } else {
            write(&all[all.len() - 1], &(serde_json::to_string_pretty(&new).map_err(|e| e.to_string())? + "\n")).map_err(|e| Wrong { why: format!("{RECORD} can't be written: {}", e.kind()), half })?;
        }
    }
    if remove {
        return Ok(gone(&root, &changed, dry));
    }
    let mut out = told(&project(&root), &items, &plans, &changed, dry, &files);
    let waits = (!dry).then(|| raptor::waits(&root, std::env::var_os("PATH").as_deref(), std::env::var_os("HOME").as_deref())).flatten();
    if let Some(what) = waits {
        out += &format!("\n{what} Look at them and say yes in a terminal of your own: {}\n", raptor::TRUST);
    }
    Ok(out)
}

/// After `--remove`.
fn gone(root: &Path, changed: &[&Change], dry: bool) -> String {
    if changed.is_empty() {
        return "There is nothing here that gal apply wrote.\n".into();
    }
    let mut out = format!("{}\n{}", if dry { "Would take out" } else { "Taken out" }, listed(changed));
    if !dry {
        out += "\nFrom their next start on, your agents know nothing of it here.";
        out += if root.join(form::FILE).is_file() { " .agents/rules.gal is still there, and gal apply brings everything back.\n" } else { "\n" };
    }
    out
}

fn listed(changed: &[&Change]) -> String {
    changed.iter().map(|c| format!("  {}{}\n", c.path(), if matches!(c, Change::Remove(_)) { "  (taken away)" } else { "" })).collect()
}

/// An effect and a target.
type Place = (String, Option<String>);

/// The patterns that mean the same places as a path in one of Claude Code's rules that refuse or ask. None when no plain pattern says it.
///
/// There `secrets/**` and `key` count in every folder, `/secrets/**` and `src/lib/**` only in their place, `*` ends at a folder, and the name of a folder means
/// all that is in it. `tests/agents.rs` asks Claude Code itself.
fn places(root: &Path, path: &str) -> Option<Vec<String>> {
    if path.starts_with("//") || path.starts_with(['~', '!']) || path.contains(['\\', '[', '?']) || path.split('/').any(|p| p == "..") {
        return None;
    }
    let path = path.strip_prefix("./").unwrap_or(path);
    let (deep, path) = path.strip_prefix("/**/").or(path.strip_prefix("**/")).map_or((false, path), |p| (true, p));
    let (top, path) = path.strip_prefix('/').map_or((false, path), |p| (true, p));
    let (only_here, path) = path.strip_suffix("/*").map_or((false, path), |p| (true, p));
    let (folder, path) = path.strip_suffix("/**").or(path.strip_suffix('/')).map_or((only_here, path), |p| (true, p));
    let (above, last) = path.rsplit_once('/').unwrap_or(("", path));
    // `src/**/*.ts` is every such file in the folder. `src/*.ts` isn't, and no pattern says that.
    let (above, all) = above.strip_suffix("/**").map_or((above, false), |a| (a, true));
    let everywhere = deep || (!top && !only_here && above.is_empty());
    let star = last.contains('*');
    if last.is_empty() || above.contains('*') || last.contains("**") || if all { !last.starts_with('*') } else { star && !(everywhere && above.is_empty()) } {
        return None;
    }
    let path = if above.is_empty() { last.to_string() } else { format!("{above}/{last}") };
    let one = if folder || root.join(&path).is_dir() { format!("{path}/*") } else { path };
    // A pattern that starts with a star is about every folder already.
    Some(if everywhere && !one.starts_with('*') { vec![one.clone(), format!("*/{one}")] } else { vec![one] })
}

const EXAMPLE: &str = r#"  [[guidance]]
  say = "Use pnpm, not npm."

  [[control]]
  on = { effect = "read", target = "secrets/*" }
  decide = "deny"

  [end]
"#;

/// `1 rule`, `2 rules`.
pub fn count(n: usize, what: &str) -> String {
    format!("{n} {what}{}", if n == 1 { "" } else { "s" })
}

/// One of Claude Code's rules in the words of the format. None when it says something that the format has no plain pattern for.
fn from_claude(root: &Path, rule: &str) -> Vec<Place> {
    let Some((tool, about)) = rule.strip_suffix(')').and_then(|r| r.split_once('(')) else {
        let effect = match rule {
            "Bash" => "run",
            "WebFetch" => "connect",
            // `mcp__a` and `mcp__a__*` both mean every tool of the server `a`.
            tool if tool.strip_suffix("__*").unwrap_or(tool).strip_prefix("mcp__").is_some_and(|t| !t.contains('*')) => tool.strip_suffix("__*").unwrap_or(tool),
            _ => return Vec::new(),
        };
        return vec![(effect.into(), None)];
    };
    let (effect, targets) = match tool {
        "Read" => ("read", places(root, about)),
        // A rule on `Write` with a path is about nothing, says the documentation.
        "Edit" => ("write", places(root, about)),
        // `npm run test:*` is every command that starts like this.
        "Bash" => ("run", Some(vec![about.strip_suffix(":*").map_or(about.to_string(), |start| format!("{start} *"))])),
        "WebFetch" => ("connect", about.strip_prefix("domain:").filter(|h| plain(h)).map(|h| vec![h.to_string()])),
        "Skill" => ("load", plain(about).then(|| vec![about.to_string()])),
        _ => return Vec::new(),
    };
    targets.unwrap_or_default().into_iter().map(|t| (effect.to_string(), Some(t))).collect()
}

/// A rule of Claude Code: its decision, its own words, and the same in the words of the format, if there are any.
type Rule = (&'static str, String, Vec<Place>);

/// The rules in `.claude/settings.json` that refuse or ask.
pub fn rules_of_claude(root: &Path) -> Vec<Rule> {
    rules_of(root, &text_of(root, CLAUDE).ok().flatten().and_then(|t| serde_json::from_str(&t).ok()).unwrap_or_default())
}

fn rules_of(root: &Path, settings: &Value) -> Vec<Rule> {
    all_rules_of(root, settings).into_iter().filter(|(word, ..)| *word != "allow").collect()
}

/// The same, with the rules that allow something.
pub(crate) fn all_rules_of(root: &Path, settings: &Value) -> Vec<Rule> {
    let rules = |word: &'static str| settings["permissions"][word].as_array().into_iter().flatten().filter_map(Value::as_str).map(move |r| (word, r.to_string(), from_claude(root, r))).collect::<Vec<Rule>>();
    [rules("deny"), rules("ask"), rules("allow")].concat()
}

/// Writes the first file, so that nobody has to type again what they have. The rules stay in the settings of Claude Code as well.
fn take_over(folder: &Path, dry: bool) -> Result<String, String> {
    let root = folder.canonicalize().map_err(|e| format!("can't read {}: {}", folder.display(), e.kind()))?;
    if root.join(form::FILE).symlink_metadata().is_ok() {
        return Err(format!("{} is there already", form::FILE));
    }
    let rules = rules_of_claude(&root);
    let (mut out, mut left) = (String::from("# What every agent on this project gets. After a change: gal apply\n"), Vec::new());
    for (word, rule, found) in &rules {
        if found.is_empty() {
            left.push(format!("  {word} {}\n", table::clean(rule)));
        }
        for (effect, target) in found {
            let target = target.as_ref().map(|t| format!(", target = {}", json!(t))).unwrap_or_default();
            out += &format!("\n[[control]]\non = {{ effect = {}{target} }}\ndecide = \"{word}\"\n", json!(effect));
        }
    }
    if left.len() == rules.len() {
        return Err(format!("{CLAUDE} refuses nothing and asks about nothing that could be taken over"));
    }
    out += "\n[end]\n";
    form::read(&out).map_err(|why| format!("a rule in {CLAUDE} can't be taken over: {why}"))?;
    let said = if left.is_empty() { String::new() } else { format!("These stay with Claude Code only\n{}\n", left.concat()) };
    if dry {
        return Ok(format!("{said}Would write {}\n\n{out}", form::FILE));
    }
    write(&inside(&root, form::FILE)?, &out).map_err(|e| format!("{} can't be written: {}", form::FILE, e.kind()))?;
    Ok(format!("{said}Wrote {} with {} from {CLAUDE}.\n\n", form::FILE, count(rules.len() - left.len(), "rule")))
}

/// Where a file really lies. A link that leads out of the project isn't followed.
pub(crate) fn inside(root: &Path, path: &str) -> Result<PathBuf, String> {
    let link = path == LINK;
    let found = if link { real(&root.join(".claude")).join("skills") } else { real(&root.join(path)) };
    if found.starts_with(root) { Ok(found) } else { Err(format!("{path} is a link that leads out of the project")) }
}

pub(crate) fn write(path: &Path, text: &str) -> std::io::Result<()> {
    write_bytes(path, text.as_bytes())
}

pub(crate) fn write_bytes(path: &Path, bytes: &[u8]) -> std::io::Result<()> {
    fs::create_dir_all(path.parent().unwrap_or(path))?;
    // First beside it: a file that is half written would be a broken configuration.
    let beside = path.with_extension("gal-new");
    // What is there already was left over, or it is a trap: a link that leads the text to another place.
    let _ = fs::remove_file(&beside);
    let done = fs::File::create_new(&beside).and_then(|mut file| file.write_all(bytes)).and_then(|()| path.metadata().map_or(Ok(()), |was| fs::set_permissions(&beside, was.permissions()))).and_then(|()| fs::rename(&beside, path));
    if done.is_err() {
        let _ = fs::remove_file(&beside);
    }
    done
}

pub(crate) fn carry_out(change: &Change, path: &Path) -> std::io::Result<()> {
    match change {
        Change::Write(_, text) | Change::Ours(_, text) => write(path, text),
        Change::Remove(_) => {
            fs::remove_file(path)?;
            // A folder that we made and that is empty now. One that holds something stays.
            let _ = path.parent().map(fs::remove_dir);
            Ok(())
        }
        Change::Link => {
            fs::create_dir_all(path.parent().unwrap_or(path))?;
            #[cfg(unix)]
            return std::os::unix::fs::symlink("../.agents/skills", path);
            #[cfg(not(unix))]
            Ok(())
        }
    }
}

/// The items that name a place or a file that isn't there. A file can be right and guard the wrong place, and only the project shows it (question 027).
fn names_nothing(items: &[Item], files: &[Walked]) -> Vec<String> {
    let mut out = Vec::new();
    for item in items {
        for (_, pattern) in item.patterns() {
            let text = |key: &str| pattern.get(key).and_then(Value::as_str);
            let Some(target) = text("target").filter(|_| matches!(text("effect"), None | Some("read" | "write"))) else { continue };
            // Elsewhere `**/.env` often means the top folder's `.env` too.
            let top = target.strip_prefix("**/").and_then(|rest| Some((rest, files.iter().find(|f| form::fits(rest, &f.path) && !form::fits(target, &f.path))?)));
            if let Some((rest, file)) = top {
                out.push(format!("{}: this leaves out {}. Write an item for {rest} too", label(item), file.path));
            } else if !files.iter().any(|f| form::fits(target, &f.path)) {
                out.push(format!("{}: nothing here is called {target}", label(item)));
            }
        }
    }
    out
}

fn told(name: &str, items: &[Item], plans: &[Plan], changed: &[&Change], dry: bool, files: &[Walked]) -> String {
    let colour = table::colour();
    let mut out = format!("{}\n\n", table::paint(&table::clean(name), "1", colour));
    let cell = |found: &Found| match found {
        Ok((_, None)) => Cell { answer: Answer::Yes, why: None },
        Ok((_, Some(half))) => Cell { answer: Answer::Partly, why: Some(half.to_string()) },
        Err(why) => Cell { answer: Answer::No, why: Some(why.clone()) },
    };
    // Guidance first, as in the form.
    let (controls, guidance): (Vec<_>, Vec<_>) = items.iter().enumerate().partition(|(_, item)| item.is_control());
    let rows: Vec<Row> = guidance.into_iter().chain(controls).map(|(n, item)| Row { name: label(item), files: 1, agents: plans.iter().map(|p| (p.agent.id().to_string(), cell(&p.ways[n]))).collect() }).collect();
    let server = |n: usize, p: &Plan| match &p.servers[n].1 {
        Ok(_) => Cell { answer: Answer::Yes, why: None },
        Err(why) => Cell { answer: Answer::No, why: Some(why.clone()) },
    };
    let names = plans.first().into_iter().flat_map(|p| &p.servers).enumerate();
    let servers = names.map(|(n, (name, _))| Row { name: format!("tool server {name}"), files: 1, agents: plans.iter().map(|p| (p.agent.id().to_string(), server(n, p))).collect() });
    let rows: Vec<Row> = rows.into_iter().chain(servers).collect();
    let agents: Vec<report::Agent> = plans.iter().map(|p| report::Agent { id: p.agent.id().into(), name: p.agent.name().into() }).collect();
    if !rows.is_empty() {
        out += &(table::table("Written once", &rows, &agents, usize::MAX, colour) + "\n");
    }
    let whys: Vec<String> = rows.iter().flat_map(|row| agents.iter().filter_map(|a| Some(format!("  {}, {}: {}\n", a.name, table::clean(&row.name), table::clean(row.agents[&a.id].why.as_ref()?))))).collect();
    if !whys.is_empty() {
        out += &format!("What doesn't arrive, or not fully\n{}\n", whys.concat());
    }
    let nothing = names_nothing(items, files);
    if !nothing.is_empty() {
        out += &format!("Is the name right?\n{}\n", nothing.iter().map(|n| format!("  {}\n", table::clean(n))).collect::<String>());
    }
    out += &match (changed.is_empty(), dry) {
        (true, _) => "Your agents have it. Nothing to change.\n".to_string(),
        (false, true) => format!("Would change\n{}", listed(changed)),
        (false, false) => format!("Changed\n{}", listed(changed)),
    };
    let needs = |p: &Plan| !p.wrote.follows.is_empty() && !p.wrote.tells;
    if plans.iter().any(needs) {
        out += "\nPart of this is carried by gal itself, so everyone on the project needs it installed.\nWithout it their agents refuse to act.\n";
    }
    if !plans.iter().any(needs) && plans.iter().any(|p| p.asked) {
        out += "\ngal also reads each command before it runs, because your agent's own settings miss some ways to write one.\nWhere gal isn't installed, those settings count alone.\n";
    }
    // The rest of the page is about whether a rule arrives, and this about whether it is a good one.
    if !changed.is_empty() && plans.iter().any(|p| p.asked && [Agent::Claude, Agent::Codex].contains(&p.agent)) {
        out += "\nWhat would these rules have stopped in your last 7 days? gal try --past shows it.\n";
    }
    if plans.iter().any(|p| p.agent == Agent::Codex && p.asked) {
        out += "Codex waits until you trust it: type /hooks in Codex. Once is enough, also after a change here.\n";
    }
    if plans.iter().any(|p| p.agent == Agent::Gemini && p.wrote != Wrote::default()) {
        out += "Gemini CLI uses a project's settings only in a folder that you trust: type /permissions there.\n";
    }
    out
}
